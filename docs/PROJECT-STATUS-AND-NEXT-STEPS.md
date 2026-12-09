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


### Status correction — actual source processing completed

The previous pre-execution note is superseded by the actual Phase 11 run recorded below. The source PDF is now present in the execution workspace, rendered and OCR-processed. The run is `EXECUTED` at corpus level with `REVIEW_REQUIRED` workflow result; it is not accepted. The earlier statement that source bytes were unavailable no longer applies.


### Actual SPZ-017 Phase 11 source-bound run — 2026-12-09

The exact user-supplied PDF was attached to the execution workspace and independently re-hashed before processing:

- SHA-256: `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`
- Size: 4,827,728 bytes; 34 pages.
- Rendered page images: 34 at 300 DPI, each with a page-image SHA-256.
- OCR: Tesseract 5.5.0, `ukr+eng`, effective OCR input 150 DPI.
- OCR observations: 1,377 lines; 77,002 characters including line separators.
- Canonical structure: 1,412 nodes (34 page nodes, 1,377 paragraph nodes, 1 document node).
- Native text: 0 characters; the source is scanned.
- MarkItDown: not installed; no independent MarkItDown result is claimed.

**Execution provenance:** the local source-bound processing followed the checked-in Phase 11 runner's processing contract and produced its canonical/evidence/handoff artifact shape. The installed `ndi-phase11` CLI itself was not invoked as a command. This distinction is retained in the run manifest.

Run ID: `phase11-spz017-f5afa3f95a1b-20261209T135645Z`.

Independent structural validation: `PASS_WITH_REVIEW_BLOCKERS`. It confirmed source identity, page count, all 34 page-image hashes, OCR presence on every page, canonical node count, parent links, normalized bounding boxes and fail-closed handoff state.

Visual spot checks:
- PDF page 32 / printed page 29: formulas A.8–A.12 and Figure A.1 are present. OCR misreads `φ` in A.9; visual source confirms the symbol. This is a material OCR limitation.
- PDF page 14 / printed page 11: Table 3 and formulas (16)/(17) are present; tabular values require row-by-row verification.
- PDF page 19 / printed page 16: Table 5 and formulas (31)/(32) are present; OCR substitutions require manual correction.

The run and handoff remain `REVIEW_REQUIRED`, `accepted: false`. No `DIGITAL_ACCEPTED` claim is made. Remaining blockers are graphical/region-level verification, MarkItDown/second-parser comparison, official publication provenance and independent second-person verification.

Machine-readable run records are stored under:
`benchmarks/runs/SPZ-017/phase11-spz017-f5afa3f95a1b-20261209T135645Z/`.


### GitHub CI after execution registration

- Full NDI regression on the updated branch: **225 passed, 1 skipped** — https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48320363305
- Phase 11 runner tests: **3 passed** — https://github.com/bigunandrey/normative-document-intelligence/actions/runs/48320363243
- The Phase 11 runner CI uses a synthetic PDF fixture; it validates the runner implementation, not SPZ-017 content. SPZ-017 content execution and visual spot-check evidence are recorded separately in the run record.
- PR #13 remains draft; no merge or promotion to accepted state was performed.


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


---

## Live Phase 11 preservation checkpoint — 2026-12-09

This section supersedes earlier pre-execution statements in this document.

- Current `main` baseline at checkpoint: `dab2f07e55c8ab6f3eb709cdec9cd60538d378a8`.
- SPZ-017 is present in `benchmarks/phase11-corpus.json` with state `EXECUTED`; Phase 11 PR #13 is merged.
- Source identity: SHA-256 `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`; 4,827,728 bytes; 34 scanned pages.
- Run `phase11-spz017-f5afa3f95a1b-20261209T135645Z`: 34/34 pages rendered; 1,377 OCR lines; 1,412 canonical nodes; mean OCR confidence 86.88; median 94.1.
- Independent structural validation: `PASS_WITH_REVIEW_BLOCKERS`. Run manifest SHA-256 `164a375cde1f16abb158394b2f349d9c964541d95367bbeebf28ac40b2b7118e`; handoff SHA-256 `20da7ad5569e082fab2627189fb40c73329ad35fc3005ae3aed09b2e73fde323`.
- The installed `ndi-phase11` CLI was not invoked as a command; the source-bound local run followed the checked-in runner processing contract. Preserve this distinction.
- Handoff is `REVIEW_REQUIRED`, `accepted=false`; this is parser/corpus evidence, not normative acceptance.
- MarkItDown is not installed; no independent second-parser agreement is claimed.
- The controlled Normative Data package remains the sole owner of SPZ-017 transcription. Its already completed graphical audit covers 80 formulas, 8 tables and Figure A.1. **Do not repeat that visual audit or replace controlled registers with OCR.**
- Remaining NDI work is limited to canonical/OCR reconciliation, structured evidence-link validation and explicit review-only handoff completion. Page-level run evidence exists; record-level source-region mapping is still incomplete downstream.

Current open PRs at checkpoint: #14 and #15 are Dependabot action-version updates. They are separate from Phase 11 and must be reviewed independently; do not merge them as part of SPZ-017 work.


### Phase 11 artifact retention audit — 2026-12-09

A follow-up retention audit found that the Phase 11 run's payload bytes are **not currently verifiable as retained**:
- NDI run directory contains only `README.md` and `run-record.json`; payload files and 34 page images are not committed.
- GitHub Actions artifact inventory returned zero artifacts for the Phase 11 full-suite and runner-test runs and zero repository artifacts.
- Dropbox searches for `phase11-spz017` and `SPZ-017` returned no matches; the approved Engineering Evidence folder contains only the separate DBN ingestion ZIP.
- Run manifest, handoff and component hashes remain preserved in `run-record.json`, but individual page-image hashes and payload bytes were not located.

The previous claim that the full evidence bundle is retained as a separate execution artifact is therefore superseded by `benchmarks/runs/SPZ-017/phase11-spz017-f5afa3f95a1b-20261209T135645Z/ARTIFACT-RETENTION-AUDIT.md`. Status: `PAYLOAD_RETENTION_NOT_VERIFIED`. Do not claim payload accessibility, promote the handoff, or rerun OCR as part of this preservation audit. Recover the original execution payload if available; any new execution requires a separately scoped decision.


---

## Verified text overlay support — 2026-12-09

A generic read-only presentation layer is now available in `src/ndi/verified_text_overlay.py`:

- `build_verified_text_overlay_view` accepts external verified-text overlay payloads.
- It validates immutable raw-OCR declaration, source SHA-256, typed record IDs, node existence, source-page membership, normalized bbox equality and page-image hashes where the canonical page node carries one.
- It returns a separate presentation view; it never overwrites `CanonicalNode.text` or `ParserObservation.text`.
- Table title anchors remain explicitly title-only; the API does not infer table-body geometry.
- Five regression tests cover formula overlays, table-title anchors, source-hash mismatch, unknown node references and page-only records.
- GitHub Actions pytest run #372 completed successfully for implementation commit `11bc00c4eb035bd317a8ba0666f781835fa47087`.

The generic NDI repository contains no SPZ-017 normative values. The actual verified formula/table overlays remain in the private Normative Data repository.


---

## Verified OCR overlay and Digital Copy UI checkpoint — 2026-12-09

The verified-text overlay support has progressed from a validation API to a generic, read-only Digital Copy UI path.

- `src/ndi/verified_text_overlay.py`: validates source SHA-256, external authority, typed record IDs, OCR node references, source-page membership, normalized bbox equality and page-image hashes where supplied.
- `src/ndi/verified_text_overlay_ui.py`: reconstructs the canonical model from its JSON representation and creates a display view containing verified text and the original OCR observations as separate fields.
- `src/ndi/digital_copy_ui_v2.py`: adds a **Verified Text Overlay** section. It displays verified transcription, unchanged raw OCR/parser observations, confidence, authority, verification metadata and open findings.
- Validated OCR-line/title-line anchors can be opened from the UI; the source PDF viewer navigates to the page and highlights the existing normalized bbox.
- Hash or anchor validation failure is fail-closed: the verified text is not rendered. A page-only record remains unlinked; no node or coordinates are fabricated.
- Table title geometry is explicitly title-only; no table-body geometry is inferred.
- New helper and UI tests cover raw/verified separation, source-hash mismatch, page-only records, source-region navigation and fail-closed rendering.
- GitHub Actions run #381 on commit `34daf2f49a3ef6ad6e50cfb904f0c5cbfbeb2978`: **235 passed, 1 skipped**.

**Integration boundary:** this is a generic UI capability tested with synthetic job artifacts. It does not automatically retrieve the private `fire-protection-normative-data` overlays, and it does not claim that a real SPZ-017 job is already wired to them. The real SPZ-017 normative registers and verified overlays remain authoritative only in Normative Data. No duplicate normative register is created in NDI.

Next: define and execute the explicit, hash-bound artifact handoff for a real Digital Copy job; then continue remaining page-region mapping only where source evidence permits. Keep SPZ-017 at `REVIEW_REQUIRED` until its independent verification, provenance/validity and other acceptance gates pass.
