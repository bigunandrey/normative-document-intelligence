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

A dependency-free generic workspace is available through `ndi-ui` (or `ndi.digital_copy_ui`). It provides PDF intake, persisted job/status inspection, package-local source viewing, graphical-evidence display and an injected workflow-runner boundary. The full interactive workspace remains under implementation hardening against the closed Product UI Contract.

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


### SPZ-017 Phase 11 artifact retention update — 2026-12-09

Two candidate ZIP archives were located in the controlled Dropbox folder after the initial retention audit: `SPZ-017-Phase11-Evidence-Package.zip` (15,568,985 bytes) and `SPZ-017-Digital-Copy-Working-Package.zip` (20,247,491 bytes). Their names and upload times are promising, but contents have not yet been inspected. Corpus status is `CANDIDATE_ARCHIVES_LOCATED_CONTENT_UNVERIFIED`; no payload-retention or handoff acceptance promotion is implied. See the run-specific `ARTIFACT-RETENTION-AUDIT.md`.
