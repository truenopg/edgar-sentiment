"""Pilot: pull the 3 most recent 10-Qs per watchlist ticker.

10-Qs are far longer than 8-Ks, so this is a separate sample kept under
data/tenq/ to leave the 8-K outputs untouched.
"""
import csv
from pathlib import Path

from edgar.client import recent_filings, filing_text

WATCHLIST = ["AAPL", "MSFT", "JPM", "XOM", "NVDA",
             "TSLA", "AMZN", "META", "JNJ", "BA"]
OUT = Path("data/tenq")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rows = []
    for t in WATCHLIST:
        for f in recent_filings(t, form="10-Q", limit=3):
            dest = OUT / f"{f['ticker']}_{f['accession']}.txt"
            if dest.exists():
                text = dest.read_text()
            else:
                text = filing_text(f)
                dest.write_text(text)
            rows.append({"ticker": f["ticker"], "accession": f["accession"],
                         "date": f["date"]})
            print(f"{f['ticker']:5s} {f['date']}  {len(text):8d} chars")
    with (OUT / "filings_10q.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "date"])
        w.writeheader()
        w.writerows(rows)
    print("->", OUT / "filings_10q.csv", len(rows), "filings")
