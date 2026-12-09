> **Historical preflight snapshot — actual execution supersedes the blocker statements below.** The source-bound SPZ-017 Phase 11 run was completed on 2026-12-09 and is recorded at `benchmarks/runs/SPZ-017/phase11-spz017-f5afa3f95a1b-20261209T135645Z/`. The current result is `EXECUTED` / `REVIEW_REQUIRED`, `accepted=false`; 34/34 pages, 1,412 canonical nodes, 1,377 OCR lines. The installed CLI was not invoked as a command; execution followed the checked-in runner processing contract. See `docs/PROJECT-STATUS-AND-NEXT-STEPS.md` and the run record for authoritative current evidence. The preflight details below are retained as historical context only.

# SPZ-017 — Phase 11 execution preflight

## Registered source

- Document ID: `SPZ-017`
- Source SHA-256: `f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221`
- Size: `4,827,728` bytes
- Pages: `34`
- Source type: scanned PDF; no native text layer.
- Controlled source location: private Dropbox; source binary is not committed to this repository.

## Runner readiness

The new `ndi-phase11` command is source-bound and fail-closed. It:

1. verifies exact SHA-256, byte size and page count before processing;
2. renders each page through PyMuPDF and stores a page-image SHA-256;
3. runs Tesseract OCR with the configured language data (default `ukr+eng`);
4. records OCR lines, confidence values, normalized bounding boxes and page anchors;
5. records pypdf and MarkItDown observations separately, including empty native-text results;
6. creates a canonical structural document and parser summary;
7. creates a discrepancy register, page-image index, run manifest and review-only handoff.

The runner does not infer normative meaning, does not mark graphical verification as passed, does not create an accepted revision lock, and never emits `DIGITAL_ACCEPTED`.

## Command

After the exact PDF bytes are available in the execution workspace:

```bash
ndi-phase11 "/path/to/SPZ-017-source.pdf" \
  --output "./phase11-runs" \
  --expected-sha256 "f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221" \
  --expected-size-bytes 4827728 \
  --expected-pages 34 \
  --language "ukr+eng" \
  --dpi 300
```

Install the runner extra and system OCR runtime first:

```bash
pip install -e ".[test,phase11]"
sudo apt-get install tesseract-ocr tesseract-ocr-ukr tesseract-ocr-eng
```

## Current execution blockers

- The connected Dropbox text extractor returns only whitespace for this scanned PDF; it does not expose the original PDF bytes to the NDI execution workspace.
- The source PDF must be attached to the execution environment or acquired through a secure, non-repository transfer. Do not commit the original PDF to GitHub.
- The actual SPZ-017 run has not been executed. No parser observations, page-image hashes, OCR output or handoff are claimed for SPZ-017 yet.
- Tesseract OCR output will remain an observation requiring page-by-page visual verification and independent review.
- Official publication provenance remains unverified.

## Expected run outputs

- `canonical/document-structure.json`
- `ocr/page-observations.json`
- `page-images/page-NNN.png`
- `source-page-index.json` (page image hashes and dimensions)
- `parser-summary.json`
- `discrepancies.json`
- `graphical-verification-pending.json`
- `run-manifest.json`
- `handoff.json` (`REVIEW_REQUIRED`, `accepted: false`)

The handoff is a parser-evidence package only. It is not a normative acceptance or a digital-copy release.
