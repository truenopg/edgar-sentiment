import csv
from collections import Counter
from pathlib import Path

from audit_coverage import TENQ, inventory

ROWS = inventory()
BY = Counter(row["ticker"] for row in ROWS)


def test_every_cached_filing_is_inventoried_once():
    filings = list(csv.DictReader((TENQ / "filings_10q.csv").open()))
    assert len(ROWS) == len(filings) == 29
    assert sorted((r["ticker"], r["accession"]) for r in ROWS) == sorted(
        (f["ticker"], f["accession"]) for f in filings)


def test_only_reviewed_issuers_are_verified():
    verified = {row["ticker"] for row in ROWS if row["coverage"].startswith("verified")}
    assert verified == {"META", "TSLA"}
    assert set(BY) - verified == {"AAPL", "AMZN", "BA", "JNJ", "JPM", "MSFT", "NVDA", "XOM"}


def test_unverified_filings_report_no_section_tone():
    for row in ROWS:
        if row["coverage"].startswith("verified"):
            continue
        assert row["sections_verified"] == 0
        assert (row["n_mda"], row["tone_mda"], row["n_risk"], row["tone_risk"]) == ("", "", "", "")


def test_verified_filings_carry_counts_and_tones():
    for row in ROWS:
        if not row["coverage"].startswith("verified"):
            continue
        assert row["sections_verified"] == 2
        assert int(row["n_mda"]) > 0 and row["tone_mda"]
        if row["coverage"] == "verified-no-risk-fragments":
            assert int(row["n_risk"]) == 0 and row["tone_risk"] == ""
        else:
            assert int(row["n_risk"]) > 0 and row["tone_risk"]


def test_unverified_reasons_are_layout_specific():
    reasons = {row["ticker"]: row["coverage"] for row in ROWS}
    assert reasons["AAPL"] == "unverified-no-toc-anchor"
    assert reasons["AMZN"] == "unverified-entity-spaced-anchors"
    assert reasons["BA"] == "unverified-entity-spaced-anchors"
    assert reasons["JNJ"] == "unverified-heading-text-differs"
    assert reasons["XOM"] == "unverified-partial-generic-anchors"
