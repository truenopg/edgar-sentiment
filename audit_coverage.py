"""Inventory section-anchor coverage across every cached 10-Q.

Section tone is only reported where an issuer-specific anchor set has been
reviewed and tested (audit_10q_sections.py). For every other filing this
script records why it is unverified and reports no section tone, so missing
coverage is never read as neutral tone. No rescoring and no new inference.
"""
import argparse
import csv
import re
from pathlib import Path

from audit_10q_sections import (
    HEADINGS,
    ISSUER_ANCHORS,
    TENQ,
    accession_key,
    audit,
    load,
)

VERIFIED = tuple(ISSUER_ANCHORS)
NORMALISED_ENTITIES = (("&#160;", " "), ("&nbsp;", " "), ("&#8217;", "'"),
                       ("&#8211;", "-"), ("&#8212;", "-"))


def normalise(text):
    for entity, plain in NORMALISED_ENTITIES:
        text = text.replace(entity, plain)
    return re.sub(r"\s+", " ", text)


def generic_counts(text):
    """Table-of-contents-prefixed heading hits for the generic heading set."""
    return sum(len(re.findall(r"\bTable of Contents\s+" + heading + r"\b", text, re.I))
               for _, heading in HEADINGS)


def plain_mentions(text):
    return sum(len(re.findall(r"\b" + heading + r"\b", text, re.I))
               for _, heading in HEADINGS)


def classify(text):
    raw = generic_counts(text)
    if raw:
        return "unverified-partial-generic-anchors", raw
    if generic_counts(normalise(text)):
        return "unverified-entity-spaced-anchors", 0
    if plain_mentions(normalise(text)):
        return "unverified-no-toc-anchor", 0
    return "unverified-heading-text-differs", 0


def inventory():
    filings = load(TENQ / "filings_10q.csv")
    verified_rows = {ticker: audit(ticker) for ticker in VERIFIED}
    sections = {}
    for ticker, rows in verified_rows.items():
        for row in rows:
            key = (ticker, accession_key(row["accession"]))
            sections.setdefault(key, {})[row["section"]] = row
    out = []
    for filing in filings:
        ticker, acc = filing["ticker"], accession_key(filing["accession"])
        text = (TENQ / f"{ticker}_{acc}.txt").read_text()
        row = {"ticker": ticker, "accession": filing["accession"], "date": filing["date"]}
        if ticker in ISSUER_ANCHORS:
            # audit() already re-checks exact alignment with the cached scores.
            detail = sections[(ticker, acc)]
            row.update({"coverage": "verified", "generic_toc_hits": generic_counts(text),
                        "sections_verified": 2,
                        "n_mda": detail["mda"]["n"],
                        "tone_mda": detail["mda"]["mean_tone"],
                        "n_risk": detail["risk_factors"]["n"],
                        "tone_risk": detail["risk_factors"]["mean_tone"],
                        "note": "issuer anchors reviewed and tested"})
            if int(detail["risk_factors"]["n"]) == 0:
                row["coverage"] = "verified-no-risk-fragments"
                row["note"] = "anchors verified; no fragment falls inside the risk item"
            out.append(row)
            continue
        coverage, raw = classify(text)
        row.update({"coverage": coverage, "generic_toc_hits": raw, "sections_verified": 0,
                    "n_mda": "", "tone_mda": "", "n_risk": "", "tone_risk": "",
                    "note": "issuer anchor set not reviewed; no section tone reported"})
        out.append(row)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=TENQ / "section_coverage.csv")
    args = parser.parse_args()
    rows = inventory()
    fields = ["ticker", "accession", "date", "coverage", "generic_toc_hits",
              "sections_verified", "n_mda", "tone_mda", "n_risk", "tone_risk", "note"]
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"-> {args.out} ({len(rows)} filings)")


if __name__ == "__main__":
    main()
