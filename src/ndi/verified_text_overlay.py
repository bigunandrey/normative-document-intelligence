from __future__ import annotations

"""Read-only presentation overlays for externally verified source text."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
import math
import re
from typing import Any

from .canonical import CanonicalDocument, CanonicalNode, NodeType


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class VerifiedTextOverlayItem:
    """One verified text record kept separate from parser observations."""

    record_id: str
    element_kind: str
    designation: str
    verified_text: str
    source_pages: tuple[int, ...]
    ocr_node_ids: tuple[str, ...]
    anchor_scopes: tuple[str, ...] = ()
    authority: str = ""
    verification: Mapping[str, Any] = field(default_factory=dict)
    open_findings: tuple[Mapping[str, Any], ...] = ()


@dataclass(frozen=True)
class VerifiedTextOverlayView:
    """Read-only view assembled from one or more external overlay artifacts."""

    source_sha256: str
    items: tuple[VerifiedTextOverlayItem, ...]


def _bbox_values(value: Any) -> dict[str, float]:
    if isinstance(value, Mapping):
        keys = ("left", "top", "right", "bottom")
        if not all(key in value for key in keys):
            raise ValueError("Overlay bbox must contain left, top, right and bottom.")
        raw = {key: value[key] for key in keys}
    else:
        raw = {key: getattr(value, key, None) for key in ("left", "top", "right", "bottom")}
        if any(v is None for v in raw.values()):
            raise ValueError("Canonical bbox must contain left, top, right and bottom.")

    result: dict[str, float] = {}
    for key, raw_value in raw.items():
        if isinstance(raw_value, bool) or not isinstance(raw_value, (int, float)):
            raise ValueError(f"Overlay bbox coordinate {key!r} must be numeric.")
        number = float(raw_value)
        if not math.isfinite(number) or not 0.0 <= number <= 1.0:
            raise ValueError(f"Overlay bbox coordinate {key!r} must be within [0, 1].")
        result[key] = number
    if result["left"] > result["right"] or result["top"] > result["bottom"]:
        raise ValueError("Overlay bbox has inverted coordinates.")
    return result


def _validate_anchor(
    document: CanonicalDocument,
    anchor_data: Mapping[str, Any],
    node_ids: set[str],
    *,
    label: str,
) -> str:
    node_id = anchor_data.get("node_id")
    page = anchor_data.get("page")
    if not isinstance(node_id, str) or not node_id:
        raise ValueError(f"{label} must identify a canonical node.")
    if node_id not in node_ids:
        raise ValueError(f"{label} references unknown canonical node {node_id!r}.")
    if isinstance(page, bool) or not isinstance(page, int) or page < 1:
        raise ValueError(f"{label} page must be a positive integer.")

    node = document.node(node_id)
    if node.anchor is None or node.anchor.page != page:
        raise ValueError(f"{label} page does not match canonical node {node_id!r}.")
    if node.anchor.bbox is None:
        raise ValueError(f"{label} references a node without a canonical bbox.")

    expected_bbox = _bbox_values(anchor_data.get("bbox_normalized"))
    actual_bbox = _bbox_values(node.anchor.bbox)
    if any(abs(expected_bbox[key] - actual_bbox[key]) > 1e-9 for key in expected_bbox):
        raise ValueError(f"{label} bbox does not match canonical node {node_id!r}.")

    page_hash = anchor_data.get("page_image_sha256")
    if page_hash is not None and not _SHA256.fullmatch(str(page_hash)):
        raise ValueError(f"{label} page_image_sha256 must be a SHA-256 hex digest.")
    page_nodes = [
        candidate for candidate in document.nodes
        if candidate.node_type == NodeType.PAGE and candidate.anchor and candidate.anchor.page == page
    ]
    if page_hash and page_nodes:
        canonical_hash = page_nodes[0].attributes.get("page_image_sha256")
        if canonical_hash and canonical_hash != page_hash:
            raise ValueError(f"{label} page-image hash does not match the canonical page node.")
    return str(anchor_data.get("anchor_scope") or "SOURCE_REGION")


def build_verified_text_overlay_view(
    document: CanonicalDocument,
    overlays: Iterable[Mapping[str, Any]],
) -> VerifiedTextOverlayView:
    """Validate external verified-text overlays without mutating the canonical document.

    The returned items are presentation data. They never replace CanonicalNode.text
    or ParserObservation.text. The source hash, node references and any supplied
    normalized geometry must match the canonical document exactly.
    """
    canonical_nodes = {node.node_id for node in document.nodes}
    seen_record_ids: set[tuple[str, str]] = set()
    items: list[VerifiedTextOverlayItem] = []

    for overlay_index, overlay in enumerate(overlays):
        if not isinstance(overlay, Mapping):
            raise ValueError(f"Overlay {overlay_index} must be a mapping.")
        if overlay.get("layer_type") != "VERIFIED_OCR_OVERLAY":
            raise ValueError(f"Overlay {overlay_index} has an unsupported layer_type.")
        if overlay.get("raw_ocr_preservation") != "IMMUTABLE":
            raise ValueError(f"Overlay {overlay_index} must declare raw OCR as IMMUTABLE.")
        source_hash = overlay.get("source_sha256")
        if not isinstance(source_hash, str) or not _SHA256.fullmatch(source_hash):
            raise ValueError(f"Overlay {overlay_index} has an invalid source_sha256.")
        if source_hash != document.source_sha256:
            raise ValueError("Overlay source_sha256 does not match the canonical document.")
        authority = overlay.get("authority")
        if not isinstance(authority, str) or not authority.strip():
            raise ValueError(f"Overlay {overlay_index} must declare its external authority.")
        records = overlay.get("records")
        if not isinstance(records, list):
            raise ValueError(f"Overlay {overlay_index} records must be a list.")

        for record_index, record in enumerate(records):
            if not isinstance(record, Mapping):
                raise ValueError(f"Overlay record {record_index} must be a mapping.")
            id_fields = [
                key for key in record
                if key.endswith("_record_id") and isinstance(record.get(key), str) and record[key]
            ]
            if len(id_fields) != 1:
                raise ValueError("Each overlay record must contain exactly one typed record ID.")
            id_field = id_fields[0]
            record_id = record[id_field]
            element_kind = id_field.removesuffix("_record_id")
            identity = (element_kind, record_id)
            if identity in seen_record_ids:
                raise ValueError(f"Duplicate verified overlay record: {identity!r}.")
            seen_record_ids.add(identity)

            verified_text = record.get("verified_text")
            if not isinstance(verified_text, str) or not verified_text.strip():
                raise ValueError(f"Overlay record {record_id!r} has no verified_text.")
            designation = record.get("designation", "")
            if not isinstance(designation, str):
                raise ValueError(f"Overlay record {record_id!r} designation must be text.")

            raw_pages = record.get("pdf_pages")
            if raw_pages is None:
                raw_pages = [record["pdf_page"]] if record.get("pdf_page") is not None else []
            if not isinstance(raw_pages, list) or any(
                isinstance(page, bool) or not isinstance(page, int) or page < 1 for page in raw_pages
            ):
                raise ValueError(f"Overlay record {record_id!r} has invalid source pages.")
            source_pages = tuple(dict.fromkeys(raw_pages))

            raw_node_ids = record.get("ocr_node_ids", [])
            if not isinstance(raw_node_ids, list) or any(not isinstance(node_id, str) for node_id in raw_node_ids):
                raise ValueError(f"Overlay record {record_id!r} has invalid ocr_node_ids.")
            node_ids = tuple(dict.fromkeys(raw_node_ids))
            unknown = set(node_ids) - canonical_nodes
            if unknown:
                raise ValueError(f"Overlay record {record_id!r} references unknown OCR nodes: {sorted(unknown)}.")

            scopes: list[str] = []
            formula_anchors = record.get("ocr_node_anchors", [])
            if not isinstance(formula_anchors, list):
                raise ValueError(f"Overlay record {record_id!r} ocr_node_anchors must be a list.")
            for anchor_index, anchor_data in enumerate(formula_anchors):
                if not isinstance(anchor_data, Mapping):
                    raise ValueError("OCR node anchor must be a mapping.")
                if anchor_data.get("node_id") not in node_ids:
                    raise ValueError("OCR node anchor must refer to an ID in ocr_node_ids.")
                scopes.append(_validate_anchor(
                    document, anchor_data, canonical_nodes,
                    label=f"{record_id} OCR anchor {anchor_index}",
                ))

            title_anchor = record.get("title_anchor")
            if title_anchor is not None:
                if not isinstance(title_anchor, Mapping):
                    raise ValueError(f"Overlay record {record_id!r} title_anchor must be a mapping.")
                if title_anchor.get("node_id") not in node_ids:
                    raise ValueError("Table title anchor must refer to an ID in ocr_node_ids.")
                scopes.append(_validate_anchor(
                    document, title_anchor, canonical_nodes,
                    label=f"{record_id} table title anchor",
                ))

            for node_id in node_ids:
                node = document.node(node_id)
                if source_pages and node.anchor and node.anchor.page not in source_pages:
                    raise ValueError(
                        f"Overlay record {record_id!r} node {node_id!r} is outside its declared source pages."
                    )

            verification = record.get("verification", {})
            findings = record.get("open_findings", [])
            if not isinstance(verification, Mapping) or not isinstance(findings, list):
                raise ValueError(f"Overlay record {record_id!r} has invalid verification metadata.")

            items.append(VerifiedTextOverlayItem(
                record_id=record_id,
                element_kind=element_kind,
                designation=designation,
                verified_text=verified_text,
                source_pages=source_pages,
                ocr_node_ids=node_ids,
                anchor_scopes=tuple(scopes),
                authority=authority,
                verification=dict(verification),
                open_findings=tuple(x for x in findings if isinstance(x, Mapping)),
            ))

    return VerifiedTextOverlayView(document.source_sha256, tuple(items))
