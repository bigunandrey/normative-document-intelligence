from pathlib import Path

from ndi.phase11_corpus import CorpusState, corpus_sha256, load_corpus


ROOT = Path(__file__).parents[1]
CORPUS = ROOT / "benchmarks" / "phase11-corpus.json"


def test_phase11_corpus_register_is_valid_and_deterministic():
    items = load_corpus(CORPUS)
    assert len(items) >= 3
    assert items[0].item_id == "DBN-V2.5-56-2014"
    assert items[0].state == CorpusState.ACQUISITION_PENDING
    assert items[0].source_sha256 is None
    assert corpus_sha256(items) == corpus_sha256(items)


def test_phase11_corpus_does_not_promote_historical_evidence_to_current_acceptance():
    items = load_corpus(CORPUS)
    dbn = items[0]
    assert dbn.metadata["historical_evidence"]
    assert dbn.workflow_result is None
    assert dbn.state != CorpusState.ACCEPTED


def test_phase11_acceptance_requires_current_source_hash_and_clean_result():
    items = load_corpus(CORPUS)
    assert all(item.state != CorpusState.ACCEPTED for item in items)


def test_spz017_is_registered_as_executed_review_required_not_accepted():
    items = load_corpus(CORPUS)
    spz = next(item for item in items if item.item_id == "SPZ-017")
    assert spz.state == CorpusState.EXECUTED
    assert spz.source_sha256 == "f5afa3f95a1b8c1b9a83a5017cbed66fa7a139735cbc3c2306398fa2a407a221"
    assert spz.source_form.startswith("Scanned PDF")
    assert spz.workflow_result == "REVIEW_REQUIRED"
    assert spz.state != CorpusState.ACCEPTED
    assert len(spz.blockers) >= 4
    assert len(spz.discrepancies) >= 4
    assert spz.metadata["downstream_package_revision"] == "1.0.2"
    assert spz.metadata["downstream_package_status"] == "REVIEW_REQUIRED"
    assert spz.metadata["phase11_execution"] == "EXECUTED_REVIEW_REQUIRED"
    assert spz.metadata["phase11_runner_status"].startswith("IMPLEMENTED_AND_CI_VERIFIED")
    assert spz.metadata["phase11_runner_path"] == "src/ndi/phase11_runner.py"
    assert spz.metadata["handoff_status"] == "CREATED_REVIEW_REQUIRED"
    assert spz.metadata["phase11_ocr_lines"] == "1377"
    assert spz.metadata["phase11_canonical_nodes"] == "1412"
    assert spz.metadata["phase11_markitdown"] == "NOT_INSTALLED"
    assert spz.metadata["handoff_accepted"] == "false"
