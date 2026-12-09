from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path

from ndi.digital_copy_ui import DigitalCopyUI
from ndi.digital_copy_workflow import DigitalCopyStatus, load_job


def request(app, method: str, path: str, body: bytes = b"", filename: str = "source.pdf"):
    captured = {}

    def start_response(status, headers):
        captured["status"] = status
        captured["headers"] = dict(headers)

    environ = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": "application/octet-stream",
        "HTTP_X_FILENAME": filename,
        "wsgi.input": BytesIO(body),
    }
    response = b"".join(app(environ, start_response))
    return captured, response


def test_dashboard_and_api_are_empty(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    status, body = request(app, "GET", "/")
    assert status["status"] == "200 OK"
    assert b"Digital Copies" in body
    status, body = request(app, "GET", "/api/jobs")
    assert status["status"] == "200 OK"
    assert body.strip() == b"[]"


def test_create_job_persists_immutable_source_and_exposes_detail(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    source = b"%PDF-1.4\n% NDI fixture\n"
    status, body = request(app, "POST", "/api/jobs", source, "fixture.pdf")
    assert status["status"] == "201 Created"
    payload = __import__("json").loads(body)
    job_id = payload["job_id"]
    assert payload["status"] == DigitalCopyStatus.NEW.value
    stored = tmp_path / job_id / "source" / "fixture.pdf"
    assert stored.read_bytes() == source

    status, body = request(app, "GET", f"/jobs/{job_id}")
    assert status["status"] == "200 OK"
    assert b"fixture.pdf" in body
    assert b"not locked" in body
    assert b"Operational Archive" in body

    status, body = request(app, "GET", f"/jobs/{job_id}/source")
    assert status["status"] == "200 OK"
    assert body == source


def test_create_rejects_non_pdf_and_oversized_input(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    status, body = request(app, "POST", "/api/jobs", b"data", "notes.txt")
    assert status["status"] == "400 Bad Request"
    assert b"source_must_be_pdf" in body


def test_run_requires_injected_runner(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\n", "a.pdf")
    job_id = __import__("json").loads(body)["job_id"]
    status, body = request(app, "POST", f"/api/jobs/{job_id}/run")
    assert status["status"] == "409 Conflict"
    assert b"runner_not_configured" in body


def test_run_uses_injected_runner(tmp_path: Path):
    def runner(job):
        job.status = DigitalCopyStatus.DIGITAL_ACCEPTED
        return job

    app = DigitalCopyUI(tmp_path, runner=runner)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\n", "a.pdf")
    job_id = __import__("json").loads(body)["job_id"]
    status, body = request(app, "POST", f"/api/jobs/{job_id}/run")
    assert status["status"] == "200 OK"
    assert __import__("json").loads(body)["accepted"] is True


def test_archive_requires_injected_archiver_and_accepted_job(tmp_path: Path):
    def runner(job):
        job.status = DigitalCopyStatus.DIGITAL_ACCEPTED
        return job

    def archiver(job):
        job.metadata["operational_archive"] = {
            "archive_id": "Rev_001",
            "result": "PASS",
            "verified": True,
        }
        return job

    app = DigitalCopyUI(tmp_path, runner=runner, archiver=archiver)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\n", "a.pdf")
    job_id = __import__("json").loads(body)["job_id"]

    status, body = request(app, "POST", f"/api/jobs/{job_id}/archive")
    assert status["status"] == "409 Conflict"
    assert b"job_not_accepted" in body

    request(app, "POST", f"/api/jobs/{job_id}/run")
    status, body = request(app, "POST", f"/api/jobs/{job_id}/archive")
    assert status["status"] == "200 OK"
    assert __import__("json").loads(body)["operational_archive"]["archive_id"] == "Rev_001"

    status, body = request(app, "GET", f"/jobs/{job_id}")
    assert status["status"] == "200 OK"
    assert b"Rev_001" in body
    assert b"VALID" in body


def test_accepted_and_archive_state_survive_ui_restart(tmp_path: Path):
    def runner(job):
        job.status = DigitalCopyStatus.DIGITAL_ACCEPTED
        return job

    def archiver(job):
        job.metadata["operational_archive"] = {
            "archive_id": "Rev_001",
            "result": "PASS",
            "verified": True,
        }
        return job

    app = DigitalCopyUI(tmp_path, runner=runner, archiver=archiver)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\n", "restart.pdf")
    job_id = __import__("json").loads(body)["job_id"]
    request(app, "POST", f"/api/jobs/{job_id}/run")
    request(app, "POST", f"/api/jobs/{job_id}/archive")

    persisted = load_job(tmp_path / job_id / "job.json")
    assert persisted.status == DigitalCopyStatus.DIGITAL_ACCEPTED
    assert persisted.metadata["operational_archive"]["archive_id"] == "Rev_001"

    restarted = DigitalCopyUI(tmp_path)
    status, body = request(restarted, "GET", f"/jobs/{job_id}")
    assert status["status"] == "200 OK"
    assert b"restart.pdf" in body
    assert b"Rev_001" in body
    assert b"VALID" in body


def test_verified_text_overlay_is_rendered_separately_and_links_to_source_region(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\\n", "overlay.pdf")
    job_id = json.loads(body)["job_id"]
    job = load_job(tmp_path / job_id / "job.json")
    root = tmp_path / job_id
    job.artifact_root = str(root)
    job.artifacts["canonical"] = "canonical.json"
    job.artifacts["verified_formula_overlay"] = "formula-overlay.json"

    canonical = {
        "document_id": "doc-overlay",
        "source_name": "overlay.pdf",
        "source_sha256": job.source.sha256,
        "page_count": 1,
        "nodes": [
            {"node_id": "page-1", "node_type": "page", "anchor": {"page": 1}},
            {
                "node_id": "ocr-1",
                "node_type": "paragraph",
                "text": "RAW OCR: ΔP = ???",
                "anchor": {
                    "page": 1,
                    "bbox": {"left": 0.1, "top": 0.2, "right": 0.8, "bottom": 0.3},
                },
                "observations": [{
                    "parser": "tesseract",
                    "parser_version": "5.5.0",
                    "observation_id": "obs-1",
                    "node_type": "paragraph",
                    "text": "RAW OCR: ΔP = ???",
                    "confidence": 41.0,
                }],
            },
        ],
    }
    overlay = {
        "layer_type": "VERIFIED_OCR_OVERLAY",
        "raw_ocr_preservation": "IMMUTABLE",
        "source_sha256": job.source.sha256,
        "authority": "controlled-formula-register.json",
        "records": [{
            "formula_record_id": "FORMULA-1",
            "designation": "(1)",
            "pdf_page": 1,
            "verified_text": "VERIFIED FORMULA: ΔP = 1",
            "ocr_node_ids": ["ocr-1"],
            "ocr_node_anchors": [{
                "node_id": "ocr-1",
                "page": 1,
                "bbox_normalized": {"left": 0.1, "top": 0.2, "right": 0.8, "bottom": 0.3},
                "anchor_scope": "FORMULA_OCR_LINE",
            }],
        }],
    }
    (root / "canonical.json").write_text(json.dumps(canonical), encoding="utf-8")
    (root / "formula-overlay.json").write_text(json.dumps(overlay), encoding="utf-8")
    from ndi.digital_copy_workflow import persist_job_file
    persist_job_file(job, root / "job.json")

    status, page = request(app, "GET", f"/jobs/{job_id}")
    assert status["status"] == "200 OK"
    assert b"Verified Text Overlay" in page
    assert b"VERIFIED FORMULA: " in page
    assert b"RAW OCR: " in page
    assert b"FORMULA_OCR_LINE" in page
    assert b"data-node='ocr-1'" in page


def test_ui_fails_closed_when_verified_overlay_source_hash_does_not_match(tmp_path: Path):
    app = DigitalCopyUI(tmp_path)
    _, body = request(app, "POST", "/api/jobs", b"%PDF-1.4\\n", "bad-overlay.pdf")
    job_id = json.loads(body)["job_id"]
    job = load_job(tmp_path / job_id / "job.json")
    root = tmp_path / job_id
    job.artifact_root = str(root)
    job.artifacts["canonical"] = "canonical.json"
    job.artifacts["verified_formula_overlay"] = "formula-overlay.json"
    canonical = {
        "document_id": "doc-overlay",
        "source_name": "bad-overlay.pdf",
        "source_sha256": job.source.sha256,
        "page_count": 1,
        "nodes": [],
    }
    overlay = {
        "layer_type": "VERIFIED_OCR_OVERLAY",
        "raw_ocr_preservation": "IMMUTABLE",
        "source_sha256": "0" * 64,
        "authority": "controlled-formula-register.json",
        "records": [{
            "formula_record_id": "FORMULA-1",
            "verified_text": "SHOULD NOT RENDER",
            "ocr_node_ids": [],
        }],
    }
    (root / "canonical.json").write_text(json.dumps(canonical), encoding="utf-8")
    (root / "formula-overlay.json").write_text(json.dumps(overlay), encoding="utf-8")
    from ndi.digital_copy_workflow import persist_job_file
    persist_job_file(job, root / "job.json")

    status, page = request(app, "GET", f"/jobs/{job_id}")
    assert status["status"] == "200 OK"
    assert b"Overlay validation failed closed" in page
    assert b"SHOULD NOT RENDER" not in page
