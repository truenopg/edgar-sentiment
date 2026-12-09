"""10-Q pilot figure: tone per ticker across the 3 sampled quarters.

Grouped bars: gray = all sentences, blue = news-only (boilerplate removed).
Pure re-aggregation of data/tenq/scores_10q.csv joined to filings_10q.csv
for dates; no rescoring.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TENQ = Path("data/tenq")

dates = {}
with (TENQ / "filings_10q.csv").open() as fh:
    for r in csv.DictReader(fh):
        dates[r["accession"]] = r["date"]

scores = list(csv.DictReader((TENQ / "scores_10q.csv").open()))
tickers = sorted({r["ticker"] for r in scores})

fig, axes = plt.subplots(2, 5, figsize=(17, 6), sharex=False, sharey=True)
for ax, t in zip(axes.flat, tickers):
    rows = sorted([r for r in scores if r["ticker"] == t],
                  key=lambda r: dates[r["accession"]])
    labels = [dates[r["accession"]][:7] for r in rows]
    all_v = [float(r["sentiment_all"]) for r in rows]
    news_v = [float(r["sentiment_news"]) for r in rows]
    x = range(len(rows))
    ax.bar([i - 0.18 for i in x], all_v, width=0.36, color="0.6", label="all sentences")
    ax.bar([i + 0.18 for i in x], news_v, width=0.36, color="tab:blue", label="news-only")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xticks(list(x)); ax.set_xticklabels(labels, rotation=45, fontsize=8)
    ax.set_title(t)
axes.flat[0].legend(fontsize=8)
fig.suptitle("10-Q tone: all sentences vs news-only (200-sentence sample per filing)")
fig.supxlabel("filing month")
fig.tight_layout()
out = Path("report/figures/tenq_tone.png")
fig.savefig(out, dpi=150)
print("->", out)
