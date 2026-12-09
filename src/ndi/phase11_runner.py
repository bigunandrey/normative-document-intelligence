from __future__ import annotations

"""Source-bound Phase 11 runner for scanned normative PDFs.

The runner records parser observations and page-image provenance. OCR output is
never promoted to normative truth or DIGITAL_ACCEPTED without separate review.
"""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
from typing import Any

from .canonical import BoundingBox, CanonicalDocument, NodeType, SourceAnchor, stable_document_id
from .hashing import sha256_file
from .observations import RawObservation, add_observation


@dataclass(frozen=True)
class Phase11RunResult:
    run_id: str
    run_dir: Path
    source_sha256: str
    page_count: int
    status: str
    canonical_document_id: str
    ocr_line_count: int
    native_text_characters: int
    markitdown_characters: int
    blockers: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "run_dir": str(self.run_dir),
            "source_sha256": self.source_sha256,
            "page_count": self.page_count,
            "status": self.status,
            "canonical_document_id": self.canonical_document_id,
            "ocr_line_count": self.ocr_line_count,
            "native_text_characters": self.native_text_characters,
            "markitdown_characters": self.markitdown_characters,
            "blockers": list(self.blockers),
        }


def _version(distribution: str, fallback: str = "not-installed") -> str:
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return fallback


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _ocr_lines(image: Any, *, language: str, pytesseract: Any) -> list[dict[str, Any]]:
    raw = pytesseract.image_to_data(
        image,
        lang=language,
        config="--psm 6",
        output_type=pytesseract.Output.DICT,
    )
    grouped: dict[tuple[int, int, int], list[dict[str, Any]]] = {}
    for index, text in enumerate(raw.get("text", [])):
        value = str(text).strip()
        if not value:
            continue
        try:
            confidence = float(raw["conf"][index])
        except (TypeError, ValueError, KeyError):
            confidence = -1.0
        if confidence < 0:
            continue
        key = (
            int(raw["block_num"][index]),
            int(raw["par_num"][index]),
            int(raw["line_num"][index]),
        )
        grouped.setdefault(key, []).append({
            "text": value,
            "left": int(raw["left"][index]),
            "top": int(raw["top"][index]),
            "width": int(raw["width"][index]),
            "height": int(raw["height"][index]),
            "confidence": confidence,
        })

    width, height = image.size
    result: list[dict[str, Any]] = []
    for key, words in sorted(grouped.items()):
        text = " ".join(word["text"] for word in words)
        x0 = min(word["left"] for word in words)
        y0 = min(word["top"] for word in words)
        x1 = max(word["left"] + word["width"] for word in words)
        y1 = max(word["top"] + word["height"] for word in words)
        result.append({
            "block_num": key[0],
            "paragraph_num": key[1],
            "line_num": key[2],
            "text": text,
            "confidence": round(sum(word["confidence"] for word in words) / len(words), 3),
            "bbox_pixels": {"x0": x0, "y0": y0, "x1": x1, "y1": y1},
            "bbox_normalized": {
                "left": round(x0 / width, 6),
                "top": round(y0 / height, 6),
                "right": round(x1 / width, 6),
                "bottom": round(y1 / height, 6),
            },
            "word_count": len(words),
        })
    return result


def run_phase11(
    source_pdf: Path,
    output_root: Path,
    *,
    expected_sha256: str,
    expected_size_bytes: int,
    expected_page_count: int,
    language: str = "ukr+eng",
    dpi: int = 300,
) -> Phase11RunResult:
    """Verify exact source identity, render/OCR pages and persist a review-only handoff."""
    source_pdf = source_pdf.resolve()
    if not source_pdf.is_file():
        raise FileNotFoundError(source_pdf)
    if dpi < 72 or dpi > 600:
        raise ValueError("dpi must be between 72 and 600")

    actual_sha256 = sha256_file(source_pdf)
    actual_size = source_pdf.stat().st_size
    if actual_sha256 != expected_sha256.lower():
        raise ValueError("SPZ-017 source SHA-256 does not match the registered source.")
    if actual_size != expected_size_bytes:
        raise ValueError("SPZ-017 source byte size does not match the registered source.")

    try:
        import fitz
        from PIL import Image
        import pytesseract
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "Install the Phase 11 extra: pip install 'normative-document-intelligence[phase11]'"
        ) from exc

    available_languages = set(pytesseract.get_languages(config=""))
    requested_languages = set(language.split("+"))
    missing_languages = sorted(requested_languages - available_languages)
    if missing_languages:
        raise RuntimeError(f"Tesseract language data is missing: {', '.join(missing_languages)}")

    reader = PdfReader(str(source_pdf))
    page_texts = [(page.extract_text() or "") for page in reader.pages]
    if len(page_texts) != expected_page_count:
        raise ValueError(
            f"SPZ-017 page count mismatch: expected {expected_page_count}, found {len(page_texts)}."
        )

    try:
        from markitdown import MarkItDown
        converted = MarkItDown().convert(str(source_pdf))
        markitdown_text = (
            getattr(converted, "markdown", None)
            or getattr(converted, "text_content", None)
            or ""
        )
        markitdown_error = None
    except Exception as exc:  # noqa: BLE001 - preserve parser failure as evidence.
        markitdown_text = ""
        markitdown_error = f"{type(exc).__name__}: {exc}"

    tesseract_version = str(pytesseract.get_tesseract_version())
    pypdf_version = _version("pypdf")
    markitdown_version = _version("markitdown")
    pymupdf_version = getattr(fitz, "VersionBind", "unknown")
    document_id = stable_document_id(actual_sha256)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"phase11-spz017-{actual_sha256[:12]}-{timestamp}"
    run_dir = output_root.resolve() / run_id
    run_dir.mkdir(parents=True, exist_ok=False)

    document = CanonicalDocument(
        document_id=document_id,
        source_name=source_pdf.name,
        source_sha256=actual_sha256,
        page_count=expected_page_count,
        parser_versions={
            "tesseract": tesseract_version,
            "pypdf": pypdf_version,
            "pymupdf": str(pymupdf_version),
            "markitdown": markitdown_version,
        },
        metadata={
            "phase": "11",
            "source_mode": "SCANNED_PDF_OCR",
            "ocr_language": language,
            "render_dpi": dpi,
            "native_text_layer": "PRESENT" if sum(len(x.strip()) for x in page_texts) else "ABSENT",
            "markitdown_status": "EXTRACTED" if markitdown_text.strip() else "EMPTY_OR_FAILED",
        },
    )

    page_images: list[dict[str, Any]] = []
    page_ocr: list[dict[str, Any]] = []
    ordinal = 0
    total_ocr_lines = 0
    total_ocr_characters = 0
    image_matrix = fitz.Matrix(dpi / 72.0, dpi / 72.0)

    with fitz.open(source_pdf) as pdf:
        for page_number, page in enumerate(pdf, 1):
            pixmap = page.get_pixmap(matrix=image_matrix, alpha=False)
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
            image_path = run_dir / "page-images" / f"page-{page_number:03d}.png"
            image_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(image_path, format="PNG")
            image_sha256 = sha256_file(image_path)

            lines = _ocr_lines(image, language=language, pytesseract=pytesseract)
            page_text = "\n".join(line["text"] for line in lines)
            total_ocr_lines += len(lines)
            total_ocr_characters += len(page_text)

            page_anchor = SourceAnchor(page=page_number)
            page_node = add_observation(
                document,
                RawObservation(
                    parser="pypdf",
                    parser_version=pypdf_version,
                    node_type=NodeType.PAGE,
                    text=page_texts[page_number - 1],
                    anchor=page_anchor,
                    attributes={"native_text_characters": len(page_texts[page_number - 1])},
                ),
                ordinal=ordinal,
            )
            add_observation(
                document,
                RawObservation(
                    parser="tesseract",
                    parser_version=tesseract_version,
                    node_type=NodeType.PAGE,
                    text="",
                    anchor=page_anchor,
                    attributes={
                        "page_image_sha256": image_sha256,
                        "page_image_path": image_path.relative_to(run_dir).as_posix(),
                        "render_dpi": dpi,
                    },
                ),
                ordinal=ordinal,
            )
            page_node_id = page_node.node_id
            ordinal += 1

            for line in lines:
                box = line["bbox_normalized"]
                anchor = SourceAnchor(
                    page=page_number,
                    bbox=BoundingBox(
                        box["left"], box["top"], box["right"], box["bottom"]
                    ),
                    source_fragment=line["text"],
                )
                add_observation(
                    document,
                    RawObservation(
                        parser="tesseract",
                        parser_version=tesseract_version,
                        node_type=NodeType.PARAGRAPH,
                        text=line["text"],
                        anchor=anchor,
                        confidence=line["confidence"] / 100.0,
                        attributes={
                            "ocr_block": line["block_num"],
                            "ocr_paragraph": line["paragraph_num"],
                            "ocr_line": line["line_num"],
                            "word_count": line["word_count"],
                            "page_image_sha256": image_sha256,
                        },
                    ),
                    ordinal=ordinal,
                    parent_id=page_node_id,
                )
                ordinal += 1

            page_record = {
                "page": page_number,
                "printed_page": page_number - 3 if page_number >= 4 else None,
                "page_image_path": image_path.relative_to(run_dir).as_posix(),
                "page_image_sha256": image_sha256,
                "image_width": image.width,
                "image_height": image.height,
                "native_text_characters": len(page_texts[page_number - 1]),
                "ocr_text_characters": len(page_text),
                "ocr_line_count": len(lines),
                "ocr_text_sha256": hashlib.sha256(page_text.encode("utf-8")).hexdigest(),
                "ocr_lines": lines,
            }
            page_ocr.append(page_record)
            page_images.append({
                "page": page_number,
                "path": page_record["page_image_path"],
                "sha256": image_sha256,
                "width": image.width,
                "height": image.height,
            })

    add_observation(
        document,
        RawObservation(
            parser="markitdown",
            parser_version=markitdown_version,
            node_type=NodeType.DOCUMENT,
            text=markitdown_text,
            anchor=None,
            attributes={
                "output_characters": len(markitdown_text),
                "error": markitdown_error,
            },
        ),
        ordinal=0,
    )
    document.metadata["page_images"] = page_images
    document.metadata["ocr_line_count"] = total_ocr_lines
    document.metadata["ocr_characters"] = total_ocr_characters

    native_text_characters = sum(len(text.strip()) for text in page_texts)
    markitdown_characters = len(markitdown_text.strip())
    blockers = [
        "OCR output is a parser observation and requires visual verification against the source page images.",
        "Independent second-parser agreement is not established for the scanned source.",
        "Official publication provenance/public registry URL is not independently confirmed.",
        "Independent second-person verification is pending.",
    ]
    discrepancies: list[dict[str, Any]] = []
    if native_text_characters == 0:
        discrepancies.append({
            "id": "SPZ-017-NATIVE-TEXT-LAYER-ABSENT",
            "status": "OBSERVED",
            "description": "pypdf extracted no native text from the scanned source PDF.",
        })
    if markitdown_characters == 0:
        discrepancies.append({
            "id": "SPZ-017-MARKITDOWN-EMPTY",
            "status": "OBSERVED",
            "description": "MarkItDown produced no usable text from the scanned source PDF.",
        })
    if total_ocr_characters == 0:
        blockers.append("Tesseract produced no OCR text on any source page.")
        status = "BLOCKED"
    else:
        status = "REVIEW_REQUIRED"

    artifact_paths = {
        "canonical_document": "canonical/document-structure.json",
        "page_ocr": "ocr/page-observations.json",
        "parser_summary": "parser-summary.json",
        "discrepancies": "discrepancies.json",
        "source_page_index": "source-page-index.json",
        "graphical_verification": "graphical-verification-pending.json",
    }
    canonical_path = run_dir / artifact_paths["canonical_document"]
    canonical_path.parent.mkdir(parents=True, exist_ok=True)
    canonical_path.write_text(document.to_json() + "\n", encoding="utf-8")
    _write_json(run_dir / artifact_paths["page_ocr"], page_ocr)
    _write_json(run_dir / artifact_paths["discrepancies"], {
        "source_sha256": actual_sha256,
        "status": "REVIEW_REQUIRED" if discrepancies or blockers else "PASS",
        "discrepancies": discrepancies,
        "blockers": blockers,
    })
    _write_json(run_dir / artifact_paths["source_page_index"], {
        "source_sha256": actual_sha256,
        "page_count": expected_page_count,
        "pages": [
            {key: value for key, value in page.items() if key != "ocr_lines"}
            for page in page_ocr
        ],
    })
    _write_json(run_dir / artifact_paths["parser_summary"], {
        "source_sha256": actual_sha256,
        "parsers": {
            "pypdf": {
                "version": pypdf_version,
                "native_text_characters": native_text_characters,
                "status": "TEXT_FOUND" if native_text_characters else "NO_NATIVE_TEXT",
            },
            "markitdown": {
                "version": markitdown_version,
                "characters": markitdown_characters,
                "status": "TEXT_FOUND" if markitdown_characters else "EMPTY_OR_FAILED",
                "error": markitdown_error,
            },
            "tesseract": {
                "version": tesseract_version,
                "language": language,
                "line_count": total_ocr_lines,
                "characters": total_ocr_characters,
                "status": "OCR_TEXT_FOUND" if total_ocr_characters else "NO_OCR_TEXT",
            },
        },
    })
    _write_json(run_dir / artifact_paths["graphical_verification"], {
        "source_sha256": actual_sha256,
        "status": "PENDING",
        "checked_pages": [],
        "page_image_refs": [item["path"] for item in page_images],
        "verifier": "NOT_RECORDED",
        "verified_at": "NOT_RECORDED",
        "note": "Page images were generated, but no human graphical verification has been performed by this runner.",
    })

    artifact_hashes = {}
    for name, relative in artifact_paths.items():
        artifact_hashes[name] = sha256_file(run_dir / relative)
    run_manifest = {
        "run_id": run_id,
        "document_id": document_id,
        "source": {
            "filename": source_pdf.name,
            "sha256": actual_sha256,
            "size_bytes": actual_size,
            "page_count": expected_page_count,
            "identity_verified": True,
        },
        "execution": {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": status,
            "render_dpi": dpi,
            "ocr_language": language,
            "parser_versions": document.parser_versions,
        },
        "counts": {
            "page_images": len(page_images),
            "ocr_lines": total_ocr_lines,
            "ocr_characters": total_ocr_characters,
            "native_text_characters": native_text_characters,
            "markitdown_characters": markitdown_characters,
            "canonical_nodes": len(document.nodes),
        },
        "artifacts": artifact_paths,
        "artifact_sha256": artifact_hashes,
        "blockers": blockers,
        "accepted": False,
    }
    _write_json(run_dir / "run-manifest.json", run_manifest)
    _write_json(run_dir / "handoff.json", {
        "handoff_version": "1.0",
        "run_id": run_id,
        "document_id": document_id,
        "source_sha256": actual_sha256,
        "status": status,
        "accepted": False,
        "next_system": "fire-protection-normative-data",
        "artifacts": artifact_paths,
        "blockers": blockers,
        "note": "This is a parser-evidence handoff only; no normative acceptance or DIGITAL_ACCEPTED state is asserted.",
    })

    return Phase11RunResult(
        run_id=run_id,
        run_dir=run_dir,
        source_sha256=actual_sha256,
        page_count=expected_page_count,
        status=status,
        canonical_document_id=document_id,
        ocr_line_count=total_ocr_lines,
        native_text_characters=native_text_characters,
        markitdown_characters=markitdown_characters,
        blockers=tuple(blockers),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run source-bound Phase 11 OCR on a scanned normative PDF.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("phase11-runs"))
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--expected-size-bytes", type=int, required=True)
    parser.add_argument("--expected-pages", type=int, required=True)
    parser.add_argument("--language", default="ukr+eng")
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()
    result = run_phase11(
        args.pdf,
        args.output,
        expected_sha256=args.expected_sha256,
        expected_size_bytes=args.expected_size_bytes,
        expected_page_count=args.expected_pages,
        language=args.language,
        dpi=args.dpi,
    )
    print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
    return 0 if result.status == "REVIEW_REQUIRED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
