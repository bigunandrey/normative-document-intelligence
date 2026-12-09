from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

import pytest

from ndi.phase11_runner import run_phase11


def _make_pdf(path: Path) -> None:
    fitz = pytest.importorskip("fitz")
    document = fitz.open()
    page = document.new_page(width=612, height=792)
    page.insert_text((72, 90), "SPZ 017 TEST DOCUMENT", fontsize=24)
    page.insert_text((72, 130), "Source-bound OCR validation", fontsize=16)
    document.save(path)
    document.close()


def test_phase11_runner_rejects_source_sha256_mismatch_before_processing(tmp_path: Path) -> None:
    pdf = tmp_path / "source.pdf"
    _make_pdf(pdf)
    with pytest.raises(ValueError, match="SHA-256"):
        run_phase11(
            pdf,
            tmp_path / "runs",
            expected_sha256="0" * 64,
            expected_size_bytes=pdf.stat().st_size,
            expected_page_count=1,
            language="eng",
            dpi=120,
        )


def test_phase11_runner_rejects_source_size_mismatch_before_processing(tmp_path: Path) -> None:
    pdf = tmp_path / "source.pdf"
    _make_pdf(pdf)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="byte size"):
        run_phase11(
            pdf,
            tmp_path / "runs",
            expected_sha256=digest,
            expected_size_bytes=pdf.stat().st_size + 1,
            expected_page_count=1,
            language="eng",
            dpi=120,
        )


@pytest.mark.skipif(
    shutil.which("tesseract") is None or importlib.util.find_spec("pytesseract") is None,
    reason="Tesseract OCR runtime is not installed",
)
def test_phase11_runner_renders_ocr_and_creates_review_only_handoff(tmp_path: Path) -> None:
    pdf = tmp_path / "source.pdf"
    _make_pdf(pdf)
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()

    result = run_phase11(
        pdf,
        tmp_path / "runs",
        expected_sha256=digest,
        expected_size_bytes=pdf.stat().st_size,
        expected_page_count=1,
        language="eng",
        dpi=120,
    )

    assert result.status == "REVIEW_REQUIRED"
    assert result.source_sha256 == digest
    assert result.page_count == 1
    assert result.ocr_line_count >= 1
    assert result.canonical_document_id.startswith("doc-")
    assert result.blockers
    run_dir = result.run_dir
    manifest = json.loads((run_dir / "run-manifest.json").read_text(encoding="utf-8"))
    handoff = json.loads((run_dir / "handoff.json").read_text(encoding="utf-8"))
    canonical = json.loads((run_dir / "canonical/document-structure.json").read_text(encoding="utf-8"))
    page_index = json.loads((run_dir / "source-page-index.json").read_text(encoding="utf-8"))

    assert manifest["source"]["identity_verified"] is True
    assert manifest["execution"]["status"] == "REVIEW_REQUIRED"
    assert manifest["accepted"] is False
    assert handoff["accepted"] is False
    assert handoff["status"] == "REVIEW_REQUIRED"
    assert canonical["source_sha256"] == digest
    assert canonical["page_count"] == 1
    assert page_index["pages"][0]["page_image_sha256"]
    assert (run_dir / page_index["pages"][0]["page_image_path"]).is_file()
    assert any(node["anchor"] and node["anchor"]["bbox"] for node in canonical["nodes"])
    assert "DIGITAL_ACCEPTED" not in json.dumps(handoff)
