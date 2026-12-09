# Normative Document Intelligence

Open-source framework for converting normative documents into structured, traceable and verifiable digital representations.

## Scope

This repository contains the generic document-intelligence layer for PDF and other normative sources. Domain-specific engineering semantics and calculation engines remain downstream consumers.

## Project status and next steps

Read [Project Status & Next Steps](docs/PROJECT-STATUS-AND-NEXT-STEPS.md) before resuming work. The cross-repository architecture and overall roadmap are maintained in [FPE Project Continuity & Roadmap](https://github.com/bigunandrey/fire-protection-engine/blob/main/docs/PROJECT-CONTINUITY-AND-ROADMAP.md).

## Protocols

- `docs/DIGITAL-NORMATIVE-DOCUMENT-PROTOCOL.md` — source-derived normative process specification, v2.1.
- `docs/NDI-DIGITAL-COPY-OPERATING-PROTOCOL.md` — NDI implementation and user-workflow supplement.
- `docs/IMPLEMENTATION-STATUS-DIGITAL-NORMATIVE-PROTOCOL.md` — implementation status against the protocol.
- `docs/ROADMAP-DIGITAL-NORMATIVE-DOCUMENT.md` — phase roadmap and definition of done.
- `docs/PRODUCT-UI-CONTRACT.md` — closed generic Product UI specification.
- `docs/VERIFIED-TEXT-OVERLAYS.md` — read-only contract for presenting externally verified text without mutating parser observations.

## Protocol pipeline

```text
Original source
    ↓
Identity / integrity
    ↓
Multi-parser observations
    ↓
Canonical structure
    ↓
External evidence / comparison
    ↓
Reconciliation / discrepancy resolution
    ↓
Digital Copy semantics / tables / formulas / changes / dependencies
    ↓
Graphical verification
    ↓
Revision lock
    ↓
Independent verification
    ↓
Regression
    ↓
DIGITAL_ACCEPTED
    ↓
Downstream normative/domain layer
```

The executable gate contracts live in `src/ndi/verification.py`; the implementation contract is documented in `docs/VERIFICATION-GATES.md`.

## Digital Copy UI

A dependency-free generic workspace is available through `ndi-ui` (or `ndi.digital_copy_ui`). It provides PDF intake, persisted job/status inspection, package-local source viewing, graphical-evidence display, an injected workflow-runner boundary and a read-only **Verified Text Overlay** view when matching canonical and verified-overlay artifacts are attached. Verified text is rendered separately from immutable raw OCR; validated source bboxes support PDF page navigation/highlighting, and invalid overlays fail closed. The generic UI path is covered by current CI; wiring a specific private downstream normative-data job remains an explicit handoff task.

## Principles

- Extraction is evidence, not normative truth.
- Parser disagreement is retained explicitly.
- Every accepted element is traceable to source evidence.
- AI can assist verification but cannot silently promote inferred content to normative truth.
- Quality gates are fail-closed.
- Generic document intelligence is separated from domain-specific engineering logic.

## Current validation corpus

DBN V.2.5-56:2014 with Changes No. 1 and 2 is a registered fixture. Source PDFs are not redistributed by default; they are referenced by provenance/hash and supplied through appropriately licensed storage. Historical multi-parser benchmark evidence is not a substitute for fresh Phase 11 real-corpus execution.

## Status

Generic contracts through Phase 10 are recorded as closed at contract/regression level. **Phase 11 real normative corpus validation is the current priority.** Product UI implementation is partial; Phase 12 downstream integration follows Phase 11. See the status and roadmap documents above.

## License

TBD.


## SPZ-017 integration boundary

For SPZ-017, the only canonical digital copy is maintained in `bigunandrey/fire-protection-normative-data`, on its `main` branch, under `standards/DSTU_B_V.1.1-36_2016/`. This repository is a generic ingestion and analysis tool, not a second normative-data repository.

- OCR, parser output, canonicalization and Phase 11 run records are observations and provenance evidence only.
- NDI must not generate or retain a parallel ZIP-based working copy or evidence package as a prerequisite for the canonical digital copy.
- Handoff references the exact canonical package revision; it does not transfer normative authority to NDI.
- Routine NDI maintenance is committed directly to `main`; do not create task-specific branches or PR branches unless the owner explicitly approves an exception.
- Do not repeat the already completed visual audit of the 80 formulas, 8 tables and Figure A.1 absent a specific discrepancy.

Historical Phase 11 run metadata and component hashes remain useful provenance. The original execution payload is not treated as a required parallel archive; its non-retention must not be confused with loss of the canonical SPZ-017 package.
