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

def _rename_legacy_cache() -> None:
    """Early pilot fetches wrote dashed-accession names; the client cache
    uses no-dash. Rename once so cached texts are reused."""
    for p in OUT.glob("*.txt"):
        ticker, acc = p.stem.split("_", 1)
        if "-" in acc:
            p.rename(OUT / f"{ticker}_{acc.replace('-', '')}.txt")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    _rename_legacy_cache()
    rows = []
    for t in WATCHLIST:
        for f in recent_filings(t, form="10-Q", limit=3):
            # cache lands directly in data/tenq/ so the 8-K scorer never
            # picks 10-Qs up from the shared top-level cache
            text = filing_text(f, subdir="tenq")
            rows.append({"ticker": f["ticker"], "accession": f["accession"],
                         "date": f["date"]})
            print(f"{f['ticker']:5s} {f['date']}  {len(text):8d} chars")
    with (OUT / "filings_10q.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "date"])
        w.writeheader()
        w.writerows(rows)
    print("->", OUT / "filings_10q.csv", len(rows), "filings")
