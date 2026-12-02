"""Tone over time, all sentences vs news-only (boilerplate removed).

Reads data/sentences.csv (persisted per-sentence scores) and
data/filings.csv (dates). No rescoring: this is a pure re-aggregation.
"""
import csv
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path(__file__).parent / "data"
OUT = Path(__file__).parent / "report" / "figures" / "filing_tone_news.png"

dates = {r["accession"].replace("-", ""): r["date"]
         for r in csv.DictReader((DATA / "filings.csv").open())}

by = {}
for r in csv.DictReader((DATA / "sentences.csv").open()):
    key = (r["ticker"], r["accession"])
    by.setdefault(key, []).append(r)

rows = []
for (t, acc), rs in by.items():
    news = [r for r in rs if r["boilerplate"] == "0"]
    def tone(rr):
        return sum(float(x["pos"]) - float(x["neg"]) for x in rr) / len(rr)
    d = dates.get(acc)
    if d and news:
        rows.append((t, datetime.strptime(d, "%Y-%m-%d"), tone(rs), tone(news)))

tickers = sorted({r[0] for r in rows})
fig, axes = plt.subplots(2, 5, figsize=(16, 6), sharey=True)
fig.suptitle("8-K tone: all sentences vs news-only (legal boilerplate removed)")
for ax, t in zip(axes.flat, tickers):
    pts = sorted(r for r in rows if r[0] == t)
    xs = [p[1] for p in pts]
    ax.plot(xs, [p[2] for p in pts], "o-", color="0.6", ms=4, label="all sentences")
    ax.plot(xs, [p[3] for p in pts], "o-", color="tab:blue", ms=4, label="news-only")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_title(t)
    ax.tick_params(axis="x", rotation=45, labelsize=7)
for ax in axes.flat[len(tickers):]:
    ax.axis("off")
axes.flat[0].legend(fontsize=8)
fig.text(0.5, 0.01, "filing date", ha="center")
fig.tight_layout(rect=[0, 0.03, 1, 0.96])
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=130)
print("->", OUT)
