"""Plot cached Meta 10-Q section audit results, without model inference."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from audit_10q_sections import ROOT, TENQ, load


def main():
    rows = load(TENQ / "meta_section_audit.csv")
    dates = sorted({r["date"] for r in rows})
    series = {(r["date"], r["section"]): r for r in rows}
    fig, ax = plt.subplots(figsize=(8.4, 4.4), layout="constrained")
    for offset, key, title, color in [(-0.17, "mda", "MD&A (27 fragments per filing)", "#26689d"),
                                       (0.17, "risk_factors", "Risk factors (84 fragments per filing)", "#a44532")]:
        ax.bar([i + offset for i in range(len(dates))],
               [float(series[date, key]["mean_tone"]) for date in dates],
               width=0.3, label=title, color=color, zorder=3)
    ax.set(xticks=range(len(dates)), xticklabels=dates, xlabel="SEC filing date",
           ylabel="Mean P(positive) − P(negative)", ylim=(-0.43, 0.35))
    ax.axhline(0, linewidth=0.9, color="#444444")
    ax.grid(axis="y", color="#e5e7eb")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_title("Meta 10-Qs: tone differs between sections", loc="left", fontweight="bold")
    fig.savefig(ROOT / "report" / "figures" / "meta_section_audit.png", dpi=150)


if __name__ == "__main__":
    main()
