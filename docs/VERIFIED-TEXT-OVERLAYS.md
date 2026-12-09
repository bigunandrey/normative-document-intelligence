# Verified Text Overlays

**Scope:** generic, read-only presentation support for verified text supplied by an external authoritative register.

## Purpose

A parser observation can be low-confidence or malformed even when a controlled source transcription has already been visually verified. A verified text overlay allows a Digital Copy workspace to present the verified transcription alongside the original parser observation without changing the observation or canonical structure.

This capability is deliberately generic. It does not contain document-specific normative values, formulas, tables, or rules.

## Authority and preservation

- The source PDF remains immutable.
- `CanonicalNode.text` and every `ParserObservation.text` remain unchanged.
- The overlay is an external, versioned presentation artifact.
- The external register remains authoritative for the verified content.
- NDI validates source identity, referenced node IDs, page consistency, normalized geometry and page-image hashes where supplied.
- A mismatch fails closed; NDI does not guess or repair anchors.
- A title-line anchor must not be interpreted as the geometry of the table body.

## API

```python
from ndi import build_verified_text_overlay_view

view = build_verified_text_overlay_view(
    canonical_document,
    [formula_overlay_payload, table_overlay_payload],
)

for item in view.items:
    print(item.element_kind, item.record_id, item.verified_text)
```

The function returns a read-only view with the external record ID, element kind, designation, verified text, source pages, OCR node IDs, anchor scopes, authority reference, verification metadata and open findings.

Supported record ID fields end in `_record_id` (for example `formula_record_id` and `table_record_id`). A record may be page-anchored without a node link; it remains visible as an unlinked verified item rather than receiving a fabricated node ID.

## Validation contract

The loader requires:

1. `layer_type = VERIFIED_OCR_OVERLAY`;
2. `raw_ocr_preservation = IMMUTABLE`;
3. a valid source SHA-256 equal to the canonical document's source hash;
4. a non-empty external authority reference;
5. exactly one typed record ID and non-empty verified text per record;
6. all referenced OCR node IDs to exist in the canonical document;
7. any supplied node anchor to match the canonical node's page and normalized bbox;
8. any supplied page-image hash to match the canonical page node when that hash is available;
9. each linked node to lie on one of the record's declared source pages.

The loader does not change `CanonicalDocument`, `CanonicalNode`, or parser observations. Consumers decide how to render verified text and raw OCR side by side; they must not present the overlay as a parser observation or silently overwrite source evidence.

## Deliberate limitations

- No OCR correction is written back into the canonical parser document.
- No coordinates are inferred from text, neighboring nodes or page-level anchors.
- No table-body geometry is inferred from a table-title bbox.
- No normative acceptance decision is made by this presentation utility.
- The overlay's external authority, review status and open findings must remain visible to the consuming UI.
