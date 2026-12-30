import hashlib

import reproduce


def test_manifest_lists_every_tracked_file():
    assert set(reproduce.read_manifest()) == set(reproduce.tracked())


def test_every_tracked_file_exists():
    assert [p for p in reproduce.tracked() if not (reproduce.ROOT / p).exists()] == []


def test_check_passes_on_clean_tree():
    assert reproduce.check() is True


def test_claims_match_the_reports():
    assert reproduce.claims() is True


def test_digest_matches_hashlib():
    path = reproduce.ROOT / "data" / "lexicon_finance.csv"
    assert reproduce.digest(path) == hashlib.sha256(path.read_bytes()).hexdigest()
