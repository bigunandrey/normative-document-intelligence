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

**Concrete scanned DSTU corpus candidate:** ДСТУ Б В.1.1-36:2016 (SPZ-017), a 34-page scanned PDF with no native text layer. Its controlled transcription package rev.1.0.1 is maintained downstream in `fire-protection-normative-data`; its current acceptance state is `REVIEW_REQUIRED`, not `DIGITAL_ACCEPTED`. NDI Phase 11 must process the primary source PDF from controlled private storage, preserve parser observations and source-region evidence, and record a fail-closed accepted/blocked result. NDI must not duplicate the normative register or publish the source PDF/standard text. The downstream package may be promoted only through an explicit versioned handoff after NDI verification and Normative Data acceptance gates pass.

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


---

## Live Phase 11 checkpoint — 2026-12-09

SPZ-017 has now been registered as a real scanned-document corpus on Draft PR #13:
- Source: 34-page scanned PDF; source SHA-256 `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`.
- OCR/corpus run: 34/34 pages processed; 1,412 canonical nodes; OCR confidence mean 86.88, median 94.1.
- Current-head GitHub Actions for PR #13: `phase11-runner` and `tests` both completed successfully.
- Handoff/acceptance remains fail-closed: this run is parser/corpus evidence, not normative acceptance. The controlled package remains `REVIEW_REQUIRED`.
- Do not repeat the completed source visual audit of formulas (1)–(68), (A.1)–(A.12), tables 1–7 and A.1, or Figure A.1. Do not use OCR output to replace the controlled formula/table registers.
- The prior attempt to create a Digital Copy from raw OCR is not an authoritative artifact and must not be reused. The actual Digital Copy must be assembled from controlled registers plus source-bound prose/graphics and carry explicit provenance.

Next NDI work: complete Phase 11 canonical reconciliation/evidence and the explicit handoff contract, then rerun current-head checks. Keep UI hardening as a separate P1 track.
