from ndi.verified_text_overlay_ui import build_verified_text_display


SHA = "a" * 64
PAGE_SHA = "b" * 64


def canonical_payload():
    return {
        "document_id": "doc-test",
        "source_name": "scan.pdf",
        "source_sha256": SHA,
        "page_count": 1,
        "nodes": [
            {
                "node_id": "page-1",
                "node_type": "page",
                "anchor": {"page": 1},
                "attributes": {"page_image_sha256": PAGE_SHA},
            },
            {
                "node_id": "ocr-1",
                "node_type": "paragraph",
                "text": "OCR raw: ΔP = ???",
                "anchor": {
                    "page": 1,
                    "bbox": {"left": 0.1, "top": 0.2, "right": 0.8, "bottom": 0.3},
                },
                "observations": [{
                    "parser": "tesseract",
                    "parser_version": "5.5.0",
                    "observation_id": "obs-1",
                    "node_type": "paragraph",
                    "text": "OCR raw: ΔP = ???",
                    "confidence": 42.0,
                }],
            },
        ],
    }


def formula_overlay():
    return {
        "layer_type": "VERIFIED_OCR_OVERLAY",
        "raw_ocr_preservation": "IMMUTABLE",
        "source_sha256": SHA,
        "authority": "content/formulas.json",
        "records": [{
            "formula_record_id": "F-1",
            "designation": "(1)",
            "pdf_page": 1,
            "verified_text": "ΔP = verified",
            "ocr_node_ids": ["ocr-1"],
            "ocr_node_anchors": [{
                "node_id": "ocr-1",
                "page": 1,
                "page_image_sha256": PAGE_SHA,
                "bbox_normalized": {"left": 0.1, "top": 0.2, "right": 0.8, "bottom": 0.3},
                "anchor_scope": "FORMULA_OCR_LINE",
                "confidence": 42.0,
            }],
        }],
    }


def test_display_keeps_verified_text_and_raw_ocr_separate():
    result = build_verified_text_display(canonical_payload(), [formula_overlay()])
    item = result["items"][0]
    assert item["verified_text"] == "ΔP = verified"
    assert item["raw_ocr"][0]["text"] == "OCR raw: ΔP = ???"
    assert item["raw_ocr"][0]["observations"][0]["confidence"] == 42.0
    assert item["anchors"][0]["anchor_scope"] == "FORMULA_OCR_LINE"


def test_display_fails_closed_on_wrong_source_hash():
    overlay = formula_overlay()
    overlay["source_sha256"] = "c" * 64
    try:
        build_verified_text_display(canonical_payload(), [overlay])
    except ValueError as exc:
        assert "source_sha256" in str(exc)
    else:
        raise AssertionError("Expected mismatched source hash to fail closed.")


def test_display_does_not_invent_page_only_anchors():
    overlay = formula_overlay()
    record = overlay["records"][0]
    record["ocr_node_ids"] = []
    record["ocr_node_anchors"] = []
    result = build_verified_text_display(canonical_payload(), [overlay])
    assert result["items"][0]["anchors"] == []
    assert result["items"][0]["raw_ocr"] == []
