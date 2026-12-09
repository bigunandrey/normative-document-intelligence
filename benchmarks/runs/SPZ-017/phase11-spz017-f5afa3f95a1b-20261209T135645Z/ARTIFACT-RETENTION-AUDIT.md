# SPZ-017 Phase 11 artifact-retention audit — 2026-12-09

## Finding

<badge>PAYLOAD_RETENTION_NOT_VERIFIED</badge>

The committed run record preserves the hashes and execution metadata for the Phase 11 outputs, but the actual payload bytes were not located during this audit. The earlier README statement that the complete evidence bundle was retained as a separate execution artifact is therefore not currently verifiable.

## Checks performed

1. **NDI repository tree:** the committed run directory contains `README.md` and `run-record.json`; the canonical document, OCR JSON, parser summary, discrepancy payload, page index, graphical-verification payload, independent-validation payload, page images and handoff JSON are not present in the repository tree.
2. **GitHub Actions:** no artifacts were returned for Phase 11 full-suite run [48320363305](https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48320363305), runner test run [48320363243](https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48320363243), or the repository-level artifact listing.
3. **Dropbox:** searches for `phase11-spz017` and `SPZ-017` returned no matching files. The approved `/Projects/Fire Protection Engine/Engineering Evidence/` folder contains only `dbn-v2-5-56-document-ingestion.zip`, which is a separate DBN V.2.5-56:2014 artifact and must not be confused with SPZ-017 Phase 11 evidence.

## What remains preserved

The committed `run-record.json` retains:
- source SHA-256, byte size and page count;
- execution settings and tool versions;
- aggregate page/OCR/canonical counts and validation findings;
- SHA-256 values for canonical document, OCR, parser summary, discrepancies, source-page index, graphical verification and independent validation;
- handoff status `REVIEW_REQUIRED`, `accepted=false`.

These hashes are useful integrity references, but they do not substitute for the missing payload bytes. Individual page-image SHA-256 values are not listed in the committed run record.

## Required handling

- Do not claim that the full bundle is currently accessible.
- Do not promote the Phase 11 handoff to accepted.
- Do not rerun OCR or recreate the bundle as part of this preservation audit.
- If the original execution payload can be recovered from its original workspace, archive it with its existing hashes and record the exact storage location.
- If it cannot be recovered, any new source-bound execution must be a separately scoped and approved action; it must not be presented as the original 2026-12-09 run.

This audit changes no normative transcription, formula, table value, or acceptance status.
