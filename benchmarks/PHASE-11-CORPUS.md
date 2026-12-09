# Phase 11 — Real Normative Corpus Register

**Protocol:** `DIGITAL-NORMATIVE-DOCUMENT-PROTOCOL v2.1`  
**Status:** `IN PROGRESS`  
**Started:** 2026-09-15

## Purpose

Phase 11 validates the generic Digital Copy workflow against real normative documents. Controlled fixtures and historical benchmark evidence are not treated as substitutes for fresh real-document execution.

## Corpus rules

Each corpus item must record:

- document identity and edition;
- authoritative source;
- source form (PDF, scanned/text-native where known);
- revision/amendment state;
- local source SHA-256 after acquisition;
- extraction characteristics;
- tables/formulas/notes/footnotes/change markers present;
- workflow result;
- discrepancies and blockers;
- subsystem classification of every generic capability gap;
- regression fixture created for every generic fix.

A document is not marked `DIGITAL_ACCEPTED` merely because an older benchmark or another repository already processed it.

## Corpus item 001 — DBN V.2.5-56:2014

### Identity

- **Document:** ДБН В.2.5-56:2014 «Системи протипожежного захисту»
- **Target revision:** latest edition with Changes №1 and №2, effective state after Change №2
- **Authoritative registry:** Єдина державна електронна система у сфері будівництва (ЄДЕССБ)
- **Authoritative document page:** `https://e-construction.gov.ua/laws_detail/3778939933176104875?doc_type=2`
- **Authoritative current consolidated text:** 2025 controlled-state consolidated text with Changes №1 and №2
- **Change №2:** effective 2026-03-01

### Available project source

A File Library copy of the consolidated document is available as:

`ДБН В.2.5-56_2014 Системи протипожежного захисту зі Зміною № 1 та 2.pdf`

The indexed copy identifies itself as the 2025 consolidated text with Changes №1 and №2 and contains amendment markers such as additions and deletions introduced by Change №2.

### Historical evidence

A previous NDI benchmark exists under `benchmarks/dbn-v2.5-56-2014/`. Its historical SHA-256 is:

`fbaa2493ed510d621e8f368ec4910e5cc30d177744f22356fe3a120bbe5a5056`

That evidence remains historical evidence only. It is not reused as fresh Phase 11 execution evidence.

### Phase 11 execution state

`SOURCE_IDENTIFIED` → `AUTHORITATIVE_SOURCE_VERIFIED` → `ACQUISITION_PENDING`

Fresh execution requires acquisition of the authoritative PDF bytes into the execution environment so the current source can be hashed and passed through the current generic workflow. No current-head Phase 11 acceptance is claimed until that execution is completed.

## Corpus item 002 — DBN V.2.2-7:2024

- **Document:** ДБН В.2.2-7:2024 «Будівлі і споруди для зберігання пестицидів та агрохімікатів. Основні положення»
- **Authoritative registry:** ЄДЕССБ
- **Registry page:** `https://e-construction.gov.ua/laws_detail/3881854238816470415?doc_type=2`
- **Control copy:** PDF is listed as a control copy with effective date 2025-04-01.
- **Purpose in corpus:** current-generation Ukrainian DBN with tables and domain-specific technical structure.
- **Execution state:** `CANDIDATE`

## Corpus item 003 — DBN V.2.2-10:2022

- **Document:** ДБН В.2.2-10:2022 «Заклади охорони здоров'я. Основні положення»
- **Authoritative registry:** ЄДЕССБ
- **Registry page:** `https://e-construction.gov.ua/laws_detail/3883981694604150151?doc_type=2`
- **Current revision handling:** registry lists the base control copy and Changes №1 and №2, plus consolidated text.
- **Purpose in corpus:** document with multiple amendment layers and a current consolidated representation.
- **Execution state:** `CANDIDATE`

## Planned diversity after item 003

The next corpus items should deliberately add:

1. a text-native DSTU/DSTU EN normative document;
2. a scanned/OCR-heavy normative document;
3. a document with dense numerical/formula tables;
4. an international normative document (ISO/IEC or NFPA) where an authoritative copy is legally available to the project.

The exact document is selected only after authoritative source availability and revision identity are established.

## Failure policy

- Generic parser/extraction/reconciliation/verification defects become regression fixtures.
- Document-specific source anomalies remain document-specific evidence and do not weaken the generic contract.
- No silent fallback from authoritative source to an uncontrolled copy.
- No `DIGITAL_ACCEPTED` on incomplete evidence.


## Corpus item 004 — SPZ-017 / ДСТУ Б В.1.1-36:2016

### Identity and controlled source

- **Document:** ДСТУ Б В.1.1-36:2016 «Визначення категорій приміщень, будинків та зовнішніх установок за вибухопожежною та пожежною небезпекою»
- **Source form:** 34-page scanned PDF; no native text layer.
- **Controlled source location:** private Dropbox storage; exact path, file ID, byte size and source identity are recorded in downstream `SOURCE-MANIFEST.yaml` and `evidence/source-artifacts.json`.
- **Source SHA-256:** `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`.
- **Source identity:** SHA-256 and 4,827,728-byte size matched against the downstream source manifest.
- **Official publication provenance:** public registry URL and legal source provenance are not independently confirmed; do not mark `AUTHORITATIVE_SOURCE_VERIFIED`.

### Downstream source-bound package

The controlled transcription package is maintained in `fire-protection-normative-data`, revision `1.0.2`, status `REVIEW_REQUIRED`.

It contains:
- 80 formula records with normalized symbol definitions, explicitly stated units, applicability conditions and per-symbol page references;
- 8 table records (Tables 1–7 and A.1);
- Figure A.1 with the original source graph kept primary and a separate non-normative approximation;
- a 34-page source index and 90-record record-to-source evidence map;
- a separate limited-scope IPS 2-2017 correction excerpt record. The full amendment document was not received.

### Phase 11 state

`SOURCE_IDENTIFIED` — source hash and controlled source location are known. This item is **not** marked `AUTHORITATIVE_SOURCE_VERIFIED`, `EXECUTED`, `ACCEPTED` or `DIGITAL_ACCEPTED`.

### Blockers before real execution

1. Official publication provenance/source URL must be independently established.
2. The exact PDF bytes must be made available inside the NDI execution workspace. The current connected Dropbox text-extraction path returns no text for this scanned PDF; no substitute source is used.
3. The actual current-head Phase 11 workflow must run against those exact bytes and record parser versions, page observations, canonical structure, graphical evidence and discrepancies.
4. A source-bound handoff to Normative Data must be created only after the actual run; no handoff is claimed at registration time.
5. Region-level crop coordinates/page-image hashes remain pending; current evidence map is page-level only.

### Source-specific findings to preserve

- Formula (A.9): `φ` is printed but not separately defined; keep the source finding open.
- Formulas (A.1)/(A.2): the mixed geometric case is not explicitly covered; do not infer a rule.
- The 2016 base PDF remains unchanged; IPS 2-2017 is a separate, limited-scope correction layer.


### Registration validation

The machine-readable corpus record and its fail-closed state were validated by PR #13 CI run **48313066135**: **223 tests passed**. This validates corpus registration and existing NDI contracts only; it is not a real SPZ-017 Phase 11 document-processing run.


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
