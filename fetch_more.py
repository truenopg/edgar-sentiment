"""Add tickers to the 8-K sample without re-downloading existing filings.

Appends new rows to data/filings.csv (skips accessions already there) and
lets edgar.client's per-accession cache skip texts already on disk.
"""
import csv
import sys
from pathlib import Path

from edgar.client import recent_filings, filing_text

OUT = Path("data/filings.csv")

if __name__ == "__main__":
    tickers = sys.argv[1:]
    have = {r["accession"] for r in csv.DictReader(OUT.open())}
    rows = []
    for t in tickers:
        for f in recent_filings(t, form="8-K", limit=5):
            if f["accession"] in have:
                continue
            text = filing_text(f)
            rows.append({"ticker": f["ticker"], "accession": f["accession"],
                         "date": f["date"], "items": f["items"]})
            print(f"{f['ticker']:5s} {f['date']}  {len(text):7d} chars", flush=True)
    with OUT.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "date", "items"])
        w.writerows(rows)
    print(f"-> {OUT} +{len(rows)} filings")
