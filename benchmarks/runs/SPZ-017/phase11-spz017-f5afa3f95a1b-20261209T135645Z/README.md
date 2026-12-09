# SPZ-017 Phase 11 run

- Run: `phase11-spz017-f5afa3f95a1b-20261209T135645Z`
- Source SHA-256: `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`
- Source size/pages: 4,827,728 bytes / 34 pages
- Status: `REVIEW_REQUIRED`; accepted=false
- Render: 300 DPI; OCR effective input 150 DPI; Tesseract 5.5.0 (`ukr+eng`)
- OCR: 1,377 lines; 77,002 characters including line separators
- Canonical structure: 1,412 nodes
- MarkItDown: not installed; no second-parser agreement claimed

The local run followed the checked-in Phase 11 runner's processing contract. The `ndi-phase11` CLI package was not invoked as an installed command. This is explicitly retained in the execution record.

Independent structural validation passed source identity, source size, page count, image hashes, OCR coverage, canonical node count, hierarchy and bounding-box checks. Visual spot checks detected OCR symbol loss in formula A.9 (phi) and table transcription errors. No normative acceptance is claimed.

The run record preserves the run-manifest SHA-256 `164a375cde1f16abb158394b2f349d9c964541d95367bbeebf28ac40b2b7118e`, handoff SHA-256 `20da7ad5569e082fab2627189fb40c73329ad35fc3005ae3aed09b2e73fde323`, and hashes for the expected payload components. **A 2026-12-09 retention audit did not locate the payload bytes** in the NDI repository, its GitHub Actions artifacts, or the checked Dropbox evidence folder. Therefore the prior statement that the full evidence bundle is retained is not currently verifiable. See `ARTIFACT-RETENTION-AUDIT.md`; do not assume the payloads or individual page-image hashes are retrievable.
