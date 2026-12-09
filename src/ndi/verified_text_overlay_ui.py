from __future__ import annotations

"""Validated, read-only display data for verified OCR text overlays."""

from collections.abc import Mapping, Sequence
from typing import Any

from .canonical import (
    BoundingBox,
    CanonicalDocument,
    CanonicalNode,
    NodeType,
    ParserObservation,
    SourceAnchor,
)
from .verified_text_overlay import build_verified_text_overlay_view


def _anchor_from_payload(value: Any) -> SourceAnchor | None:
    if value is None:
        return None
    if not isinstance(value, Mapping):
        raise ValueError("Canonical source anchor must be an object.")
    raw_bbox = value.get("bbox")
    bbox = None
    if raw_bbox is not None:
        if not isinstance(raw_bbox, Mapping):
            raise ValueError("Canonical bbox must be an object.")
        bbox = BoundingBox(
            left=raw_bbox["left"],
            top=raw_bbox["top"],
            right=raw_bbox["right"],
            bottom=raw_bbox["bottom"],
        )
    return SourceAnchor(
        page=value.get("page"),
        bbox=bbox,
        char_start=value.get("char_start"),
        char_end=value.get("char_end"),
        source_fragment=value.get("source_fragment"),
    )


def canonical_document_from_payload(payload: Mapping[str, Any]) -> CanonicalDocument:
    """Reconstruct the canonical model from its JSON serialization."""
    if not isinstance(payload, Mapping):
        raise ValueError("Canonical document payload must be an object.")
    data = payload.get("document") if isinstance(payload.get("document"), Mapping) else payload
    nodes_data = data.get("nodes")
    if not isinstance(nodes_data, list):
        raise ValueError("Canonical document payload must contain a nodes list.")
    document = CanonicalDocument(
        document_id=str(data.get("document_id") or ""),
        source_name=str(data.get("source_name") or ""),
        source_sha256=str(data.get("source_sha256") or ""),
        page_count=data.get("page_count"),
        parser_versions=dict(data.get("parser_versions") or {}),
        metadata=dict(data.get("metadata") or {}),
    )
    for raw in nodes_data:
        if not isinstance(raw, Mapping):
            raise ValueError("Canonical node payload must be an object.")
        node_type = NodeType(raw.get("node_type", NodeType.UNKNOWN.value))
        observations = []
        for raw_observation in raw.get("observations") or []:
            if not isinstance(raw_observation, Mapping):
                raise ValueError("Canonical parser observation must be an object.")
            observations.append(ParserObservation(
                parser=str(raw_observation.get("parser") or ""),
                parser_version=str(raw_observation.get("parser_version") or ""),
                observation_id=str(raw_observation.get("observation_id") or ""),
                node_type=NodeType(raw_observation.get("node_type", NodeType.UNKNOWN.value)),
                text=str(raw_observation.get("text") or ""),
                anchor=_anchor_from_payload(raw_observation.get("anchor")),
                confidence=raw_observation.get("confidence"),
                attributes=dict(raw_observation.get("attributes") or {}),
            ))
        document.add_node(CanonicalNode(
            node_id=str(raw.get("node_id") or ""),
            node_type=node_type,
            text=str(raw.get("text") or ""),
            parent_id=raw.get("parent_id"),
            order=int(raw.get("order") or 0),
            anchor=_anchor_from_payload(raw.get("anchor")),
            attributes=dict(raw.get("attributes") or {}),
            observations=observations,
        ))
    return document


def build_verified_text_display(
    canonical_payload: Mapping[str, Any],
    overlay_payloads: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Build validated UI data while retaining raw OCR text as a separate field."""
    document = canonical_document_from_payload(canonical_payload)
    view = build_verified_text_overlay_view(document, overlay_payloads)
    items = []
    for overlay in overlay_payloads:
        for record in overlay.get("records", []):
            id_fields = [
                key for key in record
                if key.endswith("_record_id") and isinstance(record.get(key), str)
            ]
            if len(id_fields) != 1:
                continue
            record_id = record[id_fields[0]]
            element_kind = id_fields[0].removesuffix("_record_id")
            validated = next(
                item for item in view.items
                if item.record_id == record_id and item.element_kind == element_kind
            )
            anchors = []
            for key in ("ocr_node_anchors",):
                for anchor in record.get(key, []) or []:
                    node = document.node(anchor["node_id"])
                    anchors.append({
                        "node_id": node.node_id,
                        "page": node.anchor.page,
                        "bbox_normalized": anchor["bbox_normalized"],
                        "anchor_scope": anchor.get("anchor_scope") or "SOURCE_REGION",
                        "confidence": anchor.get("confidence"),
                    })
            title_anchor = record.get("title_anchor")
            if isinstance(title_anchor, Mapping):
                node = document.node(title_anchor["node_id"])
                anchors.append({
                    "node_id": node.node_id,
                    "page": node.anchor.page,
                    "bbox_normalized": title_anchor["bbox_normalized"],
                    "anchor_scope": title_anchor.get("anchor_scope") or "SOURCE_REGION",
                    "confidence": title_anchor.get("confidence"),
                })
            raw_ocr = []
            for node_id in validated.ocr_node_ids:
                node = document.node(node_id)
                raw_ocr.append({
                    "node_id": node_id,
                    "node_type": node.node_type.value,
                    "text": node.text,
                    "observations": [
                        {
                            "parser": observation.parser,
                            "parser_version": observation.parser_version,
                            "text": observation.text,
                            "confidence": observation.confidence,
                        }
                        for observation in node.observations
                    ],
                })
            items.append({
                "record_id": validated.record_id,
                "element_kind": validated.element_kind,
                "designation": validated.designation,
                "verified_text": validated.verified_text,
                "source_pages": list(validated.source_pages),
                "ocr_node_ids": list(validated.ocr_node_ids),
                "anchors": anchors,
                "anchor_scopes": list(validated.anchor_scopes),
                "authority": validated.authority,
                "verification": dict(validated.verification),
                "open_findings": [dict(x) for x in validated.open_findings],
                "raw_ocr": raw_ocr,
            })
    return {"source_sha256": view.source_sha256, "items": items}
