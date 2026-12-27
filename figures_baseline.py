"""Figure for the lexicon-vs-finbert comparison: mean finbert tone per net
lexicon bucket, one panel per form."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tone_baseline import summarise, load_sentences

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "report" / "figures" / "baseline_buckets.png"


def main():
    rows = load_sentences()
    forms = ("8-K", "10-Q")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, form in zip(axes, forms):
        stats = summarise([r for r in rows if r["form"] == form])
        labels = [b[0] for b in stats["buckets"]]
        tones = [b[2] for b in stats["buckets"]]
        counts = [b[1] for b in stats["buckets"]]
        colours = ["#b2182b" if t < 0 else "#2166ac" for t in tones]
        bars = ax.bar(labels, tones, color=colours, width=0.6)
        for bar, tone, n in zip(bars, tones, counts):
            ax.annotate(f"n={n}", (bar.get_x() + bar.get_width() / 2, 0), ha="center",
                        va="bottom" if tone >= 0 else "top", fontsize=7, color="#333333")
        ax.axhline(0, color="#444444", lw=0.8)
        ax.set_title(f"{form}: {stats['filings']} filings, {stats['sentences']} sentences", fontsize=9)
        ax.set_xlabel("net lexicon terms in sentence", fontsize=8)
        ax.tick_params(labelsize=8)
        ax.grid(axis="y", lw=0.3, color="#dddddd")
    axes[0].set_ylabel("mean finbert tone (P(pos) - P(neg))", fontsize=8)
    fig.suptitle("Word list and finbert agree on direction, not on scale", fontsize=10)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160)
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
