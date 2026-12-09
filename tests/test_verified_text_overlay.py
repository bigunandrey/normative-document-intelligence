from ndi import (
    BoundingBox,
    CanonicalDocument,
    CanonicalNode,
    NodeType,
    ParserObservation,
    SourceAnchor,
    build_verified_text_overlay_view,
)


SHA = "a" * 64
PAGE_SHA = "b" * 64


def make_document():
    doc = CanonicalDocument("doc-test", "scan.pdf", SHA, 1)
    page = CanonicalNode(
        "page-1", NodeType.PAGE, anchor=SourceAnchor(page=1),
        attributes={"page_image_sha256": PAGE_SHA},
    )
    node = CanonicalNode(
        "node-formula", NodeType.PARAGRAPH, text="OCR: ΔP = ???",
        anchor=SourceAnchor(page=1, bbox=BoundingBox(0.1, 0.2, 0.8, 0.3)),
        observations=[ParserObservation("tesseract", "5.5", "obs-1", NodeType.PARAGRAPH, "OCR: ΔP = ???")],
    )
    title = CanonicalNode(
        "node-table-title", NodeType.PARAGRAPH, text="Таблиця 1",
        anchor=SourceAnchor(page=1, bbox=BoundingBox(0.1, 0.4, 0.8, 0.45)),
    )
    doc.add_node(page)
    doc.add_node(node)
    doc.add_node(title)
    return doc


def base_overlay(records):
    return {
        "layer_type": "VERIFIED_OCR_OVERLAY",
        "raw_ocr_preservation": "IMMUTABLE",
        "source_sha256": SHA,
        "authority": "controlled-register.json",
        "records": records,
    }


def test_formula_overlay_is_read_only_and_validates_geometry():
    doc = make_document()
    original_text = doc.node("node-formula").text
    overlay = base_overlay([{
        "formula_record_id": "F-1",
        "designation": "(1)",
        "pdf_page": 1,
        "verified_text": "ΔP = verified",
        "ocr_node_ids": ["node-formula"],
        "ocr_node_anchors": [{
            "node_id": "node-formula",
            "page": 1,
            "page_image_sha256": PAGE_SHA,
            "bbox_normalized": {"left": 0.1, "top": 0.2, "right": 0.8, "bottom": 0.3},
            "anchor_scope": "FORMULA_OCR_LINE",
        }],
    }])
    view = build_verified_text_overlay_view(doc, [overlay])
    assert view.items[0].verified_text == "ΔP = verified"
    assert view.items[0].anchor_scopes == ("FORMULA_OCR_LINE",)
    assert doc.node("node-formula").text == original_text


def test_table_title_anchor_is_not_promoted_to_table_body_geometry():
    doc = make_document()
    overlay = base_overlay([{
        "table_record_id": "T-1",
        "designation": "Таблиця 1",
        "pdf_pages": [1],
        "verified_text": "| A | B |",
        "ocr_node_ids": ["node-table-title"],
        "title_anchor": {
            "node_id": "node-table-title",
            "page": 1,
            "page_image_sha256": PAGE_SHA,
            "bbox_normalized": {"left": 0.1, "top": 0.4, "right": 0.8, "bottom": 0.45},
            "anchor_scope": "TABLE_TITLE_LINE_ONLY",
        },
        "table_body_region_status": "NOT_CAPTURED",
    }])
    view = build_verified_text_overlay_view(doc, [overlay])
    assert view.items[0].anchor_scopes == ("TABLE_TITLE_LINE_ONLY",)


def test_overlay_rejects_source_hash_mismatch():
    doc = make_document()
    overlay = base_overlay([])
    overlay["source_sha256"] = "c" * 64
    try:
        build_verified_text_overlay_view(doc, [overlay])
    except ValueError as exc:
        assert "source_sha256" in str(exc)
    else:
        raise AssertionError("Expected source hash mismatch to fail closed.")


def test_overlay_rejects_unknown_node():
    doc = make_document()
    overlay = base_overlay([{
        "formula_record_id": "F-2",
        "verified_text": "text",
        "ocr_node_ids": ["missing-node"],
    }])
    try:
        build_verified_text_overlay_view(doc, [overlay])
    except ValueError as exc:
        assert "unknown OCR nodes" in str(exc)
    else:
        raise AssertionError("Expected unknown node reference to fail closed.")


def test_page_only_record_is_preserved_without_invented_node_anchor():
    doc = make_document()
    overlay = base_overlay([{
        "formula_record_id": "F-3",
        "designation": "(3)",
        "pdf_page": 1,
        "verified_text": "verified text",
        "ocr_node_ids": [],
    }])
    view = build_verified_text_overlay_view(doc, [overlay])
    assert view.items[0].ocr_node_ids == ()
    assert view.items[0].anchor_scopes == ()
