# NDI Project Status & Next Steps

**Status date:** 2026-12-07  
**Canonical ecosystem roadmap:** [FPE Project Continuity & Roadmap](https://github.com/bigunandrey/fire-protection-engine/blob/main/docs/PROJECT-CONTINUITY-AND-ROADMAP.md)

## Ownership
NDI owns generic PDF/document intake, parser adapters, canonical structure, reconciliation, semantic decomposition, graphical evidence, verification, revision archive and generic Digital Copy workflow/UI. It does not own fire-protection-specific engineering calculations or the authoritative SPZ normative register.

## Completed at generic contract level

- Phase 2 closure audit and provenance/hierarchy regression corrections: `docs/PHASE-2-CLOSURE-2026-12-08.md`.
- Phases 0–5: CI/baseline, identity/source registry, parser observation/canonical structure, external-source comparison, reconciliation, Digital Copy persistence.
- Phase 6: semantic Digital Copy contract implemented; product integration remains open.
- Phases 7–8: graphical evidence, revision lock, independent verification and operational archive contracts.
- Phase 9: Product UI Contract specification closed; implementation remains partial.
- Phase 10: generic E2E regression matrix closed on recorded historical implementation head. Re-check current main CI before relying on that run.
- Core fail-closed and provenance requirements are represented in implementation contracts and tests.

## Current priority — Phase 11
Validate the generic workflow against a diverse real authoritative corpus:
1. DBN, DSTU/DSTU EN, ISO/IEC, NFPA and relevant regulatory sources where available.
2. Text-native and scanned documents.
3. Tables, formulas, notes/footnotes, amendments/deletions and complex page layouts.
4. Classify failures by generic subsystem and convert generic defects into regression fixtures.
Historical benchmark results are evidence only; they do not replace fresh current-head execution.

**Concrete scanned DSTU corpus candidate:** ДСТУ Б В.1.1-36:2016 (SPZ-017), a 34-page scanned PDF with no native text layer. Its controlled transcription package rev.1.0.2 is maintained downstream in `fire-protection-normative-data`; its current acceptance state is `REVIEW_REQUIRED`, not `DIGITAL_ACCEPTED`. Its current page-level evidence map covers 80 formulas, 8 tables, Figure A.1 and a separate limited-scope amendment excerpt; region-level crop coordinates remain pending. NDI Phase 11 must process the primary source PDF from controlled private storage, preserve parser observations and source-region evidence, and record a fail-closed accepted/blocked result. NDI must not duplicate the normative register or publish the source PDF/standard text. The downstream package may be promoted only through an explicit versioned handoff after NDI verification and Normative Data acceptance gates pass.

## Phase 12 — downstream integration (after Phase 11)
Define a stable, versioned handoff contract to Fire Protection Normative Data. NDI must provide accepted source-bound Digital Copy artifacts, revision identity, hashes, semantic/table/formula evidence, verification records, and explicit blocked states. Domain-specific normative register and engineering calculations remain downstream.

## Product UI hardening (parallel P1)
Implement against the closed Product UI Contract; do not weaken the contract:
- native PDF rendering and source-region overlays;
- bidirectional PDF ↔ canonical node ↔ Digital Copy navigation;
- Structure Explorer;
- discrepancy/evidence workspaces;
- verification/acceptance workspaces;
- revision history and export/handoff;
- deployment/accessibility and persistence hardening.

## Operational gate
After every change: commit to GitHub, inspect Actions for the exact current main/head, fix failures before advancing. Never treat a generic contract passing as acceptance of a real normative document.


### OCR runner implementation (pre-execution)

A source-bound scanned-PDF runner is now implemented at `src/ndi/phase11_runner.py` and exposed as `ndi-phase11`. It verifies exact SHA-256, byte size and page count; renders page images; records per-page image hashes; performs Tesseract OCR; preserves pypdf/MarkItDown observations; emits canonical structure, OCR observations, discrepancy records, a run manifest and a review-only handoff. It never sets an accepted state.

- Dedicated OCR runner CI: 3 passed — https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48315302868
- NDI full test suite: 225 passed, 1 skipped — https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48315313625

**Important:** these are synthetic-runner tests and corpus-contract tests, not an actual SPZ-017 document run. The exact 4,827,728-byte PDF must be present in the execution workspace before `ndi-phase11` can run.
