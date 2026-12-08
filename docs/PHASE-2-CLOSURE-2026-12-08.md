# Phase 2 Closure — Parser Observation and Canonical Structural Layer

**Repository:** `bigunandrey/normative-document-intelligence`  
**Date:** 2026-12-08  
**Status:** COMPLETE — generic contract verified on current `main`

## Scope

Phase 2 establishes a parser-neutral structural representation and preserves parser-specific extraction as evidence. It does not certify the normative correctness of any particular document and does not replace real-corpus validation.

## Closure checks

| Requirement | Implementation evidence | Result |
|---|---|---|
| Parser-neutral canonical document/node model | `src/ndi/canonical.py` | PASS |
| Stable source-bound document identity | `stable_document_id` and source SHA-256 binding | PASS |
| Stable node identity and ordered hierarchy | `stable_node_id`, canonical parent/order fields | PASS |
| Parser adapters and declared capabilities | `src/ndi/adapters.py`, `adapter_registry.py`, `adapter_contract.py` | PASS |
| Multi-parser observation preservation | `ParserObservation`, observation artifacts and ingestion package | PASS |
| Page, geometry, character-span and source-fragment anchors | `SourceAnchor` and adapter provenance mapping | PASS |
| Nested table/list structural expansion and parent links | adapter expansion and parent-ordinal resolution | PASS |
| Explicit parser disagreement and unmatched-node handling | `matching.py`, `reconciliation.py`, verification gates | PASS |
| Deterministic serialization and content hash | `observation_artifacts.py`, canonical JSON | PASS |
| Structural validation and fail-closed behavior | `validator.py`, adapter contract, Gates A–C | PASS |
| Regression coverage on current main | GitHub Actions run 325 | PASS |

## Defects found and corrected during closure audit

1. Parser-provided `source_fragment` was retained in raw attributes but omitted from the typed `SourceAnchor`. The adapter now copies it from either the parser record or nested provenance.
2. Explicit `parent_ordinal` references were interpreted as expanded canonical-node positions. When earlier parser records expanded into multiple table/list nodes, this could attach a later node to the wrong parent. The adapter now resolves the reference against original parser-record indices.
3. Invalid or non-integer parent references were silently ignored. They now fail closed with `ValueError`.

Regression tests cover direct and nested source fragments, parent resolution after table expansion, and invalid parent references.

## Verification evidence

- Merge commit: `3f5e5cc3962656d8960979dfd0dcbc0b7f7b6ea0`
- Pull request: [#11 — preserve canonical source provenance and hierarchy](https://github.com/bigunandrey/normative-document-intelligence/pull/11)
- Pull-request Actions run: 324 — `tests` — SUCCESS
- Post-merge main Actions run: 325 — `tests` — SUCCESS
- Workflow test command: `pytest -q`

## Boundary: not part of Phase 2 closure

The uploaded DSTU B V.1.1-36:2016 PDF has 34 pages and no extractable text layer (pypdf returned zero text characters on all pages). It is therefore a scanned real-document fixture. Its OCR quality, table/formula reconstruction and end-to-end processing belong to Phase 11 real normative corpus validation, not to the generic Phase 2 contract. The source file must remain outside the public repository unless its redistribution rights are confirmed.

Phase 2 completion does not mean this DSTU digital copy is `DIGITAL_ACCEPTED`.
