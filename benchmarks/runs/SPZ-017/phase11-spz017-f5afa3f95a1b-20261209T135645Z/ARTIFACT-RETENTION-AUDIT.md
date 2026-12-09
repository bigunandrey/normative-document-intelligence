# SPZ-017 Phase 11 artifact-retention audit — 2026-12-09

## Finding

**Status:** `PAYLOAD_RETENTION_NOT_VERIFIED`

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


## Supplemental Dropbox search — 2026-12-09 17:xx UTC

Two candidate archives were subsequently located in the controlled Dropbox source folder. They were uploaded after the original retention search, so the earlier search result remains historically accurate but is superseded as the latest location check.

| Candidate | Dropbox path | Size (bytes) | Dropbox server modified (UTC) | Dropbox content_hash |
|---|---|---:|---|---|
| `SPZ-017-Phase11-Evidence-Package.zip` | `/Standarts/Ukrainian/FireProtection/ДСТУ Б.В.1.1-36_Категорії приміщень/SPZ-017-Phase11-Evidence-Package.zip` | 15,568,985 | 2026-12-09T16:59:20Z | `3060cbe1f075eaa49d989332a01402076a0dcb9690291a047293e498346ad64b` |
| `SPZ-017-Digital-Copy-Working-Package.zip` | `/Standarts/Ukrainian/FireProtection/ДСТУ Б.В.1.1-36_Категорії приміщень/SPZ-017-Digital-Copy-Working-Package.zip` | 20,247,491 | 2026-12-09T16:59:30Z | `5dc4afaf8b48d1713aba7e8aafd81f5a7b4c9ce030f67367aa1a17dbe86f916e` |

Dropbox metadata confirms both are downloadable ZIP files. The Dropbox content hashes above are Dropbox content_hash values, **not SHA-256**, and must not be compared directly with component SHA-256 values in `run-record.json`.

**Current status:** `CANDIDATE_ARCHIVES_LOCATED_CONTENT_UNVERIFIED`. The archive names and timestamps strongly suggest relevance, but archive members, exact Phase 11 payload files, component hashes, and per-page image hashes have not yet been inspected. Do not mark payload retention verified until archive contents are extracted and reconciled against the existing run record. Do not rerun OCR or recreate the original run.


## Owner decision — canonical-copy policy

The project owner has clarified that SPZ-017 must have one working digital copy only, maintained in `bigunandrey/fire-protection-normative-data@main`. Separate Dropbox ZIP packages are not admitted as working copies, normative sources or required Phase 11 handoff artifacts. Their archive contents are not required to maintain or complete the canonical digital copy, and no OCR rerun or archive reconstruction is authorized by this decision.

The two Dropbox ZIPs listed in the supplemental search are therefore retained here only as historical audit observations (they were found in Dropbox; their contents were not inspected). They do not establish payload retention and are not acceptance blockers for the canonical SPZ-017 package. Their cleanup in Dropbox is a separate file-management action and remains pending owner confirmation of the exact deletion targets.

**Revised disposition:** `NONCANONICAL_CANDIDATES_NOT_ADMITTED`. The historical run payload bytes remain unverified/not retained; the canonical normative package is maintained independently from that run payload.


---

## Superseding Dropbox extraction update — 2026-12-09

This update supersedes the earlier Dropbox inventory statements above for the current storage state. The earlier search was accurate at the time it ran; the payload was subsequently recovered, extracted by the owner, and the ZIP archives were then deleted.

- Extracted evidence folder: `/Standarts/Ukrainian/FireProtection/ДСТУ Б.В.1.1-36_Категорії приміщень/SPZ-017-Phase11/`.
- Dropbox recursive inventory: 44 files and 3 directories. The `page-images/` directory contains exactly 34 PNG files; `ocr/page-observations.json` and `canonical/document-structure.json` are present, along with the run manifest, source page index, discrepancies, parser summary, handoff and validation artifacts.
- The recovered archive was validated before extraction: 8 manifest artifact SHA-256 values matched the archive payload, and all 34 page-image SHA-256 values matched the archived `source-page-index.json`. The 34 page-image SHA-256 values are persisted in the NData `evidence/source-pages.json` register.
- The Dropbox connector confirmed the extracted filenames and file sizes. A second byte-level SHA-256 pass over the extracted PNG files has not been performed because the connector does not expose their raw bytes. Do not claim that post-extraction byte identity has been independently rechecked.
- The owner deleted both ZIP files after extraction. The extracted folder remains the retained auxiliary evidence copy; do not restore/recreate the ZIPs.
- This payload is not a second canonical normative copy. The sole canonical SPZ-017 digital copy remains `bigunandrey/fire-protection-normative-data@main`. OCR/canonical content is parser evidence and must be reconciled to controlled NData records before use.

**Current retention disposition:** `EXTRACTED_AUXILIARY_PAYLOAD_RETAINED_IN_DROPBOX; POST_EXTRACTION_PNG_REHASH_PENDING`.

The historical `run-record.json` is immutable evidence of the original execution and its embedded `artifact_retention` field reflects an earlier inventory snapshot. This addendum is the later storage-state update; do not rewrite the original run record or rerun OCR.
