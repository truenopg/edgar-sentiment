"""Per-sentence finbert scores + boilerplate comparison.

Reads the cached filings, scores every sampled sentence once, and writes:
- data/sentences.csv: one row per sentence (accession, idx, text, pos, neg)
- data/scores_nobp.csv: filing-level sentiment recomputed WITHOUT the
  sentences flagged as legal boilerplate, next to the original score
- report/boilerplate.md: how much of each filing's tone is boilerplate

Boilerplate here means the standard legal blocks (forward-looking
statements, risk-factor pointers, exhibit tables, signatures) that say
nothing about the company's news but finbert reads as negative.
Detection is keyword-based and deliberately simple; see PATTERNS.
"""
import csv
import re
from pathlib import Path

from score_filings import scorer, sentences, DATA

PATTERNS = [
    r"forward-looking statements",
    r"risk factors",
    r"undue reliance",
    r"securities and exchange commission",
    r"exhibit\s*(index|number|\d)",
    r"signatures?\b",
    r"pursuant to the requirements",
    r"duly authorized",
    r"item\s*\d\.\d\d",          # item headers like ITEM 5.02
    r"table of contents",
    r"emerging growth company",
    r"check the appropriate box",
    r"cover page interactive data file",
    r"inline xbrl",
]
BOILER = re.compile("|".join(PATTERNS), re.I)


def main() -> None:
    filings = sorted(DATA.glob("*.txt"))
    pipe = scorer()
    srows = []
    done = set()
    spath = DATA / "sentences.csv"
    if spath.exists():
        with spath.open() as fh:
            for r in csv.DictReader(fh):
                r["pos"] = float(r["pos"]); r["neg"] = float(r["neg"])
                r["idx"] = int(r["idx"]); r["boilerplate"] = int(r["boilerplate"])
                srows.append(r)
                done.add(r["accession"])
        print(f"resume: {len(done)} filings already scored")
    for f in filings:
        ticker, acc = f.stem.split("_", 1)
        if acc in done:
            continue
        sents = sentences(f.read_text())
        new = []
        for i in range(0, len(sents), 32):
            batch = sents[i:i + 32]
            for j, res in enumerate(pipe(batch)):
                p = {r["label"]: r["score"] for r in res}
                new.append({"ticker": ticker, "accession": acc, "idx": i + j,
                            "pos": round(p.get("positive", 0), 4),
                            "neg": round(p.get("negative", 0), 4),
                            "boilerplate": int(bool(BOILER.search(batch[j]))),
                            "text": batch[j]})
        srows.extend(new)
        with spath.open("a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "idx",
                                               "pos", "neg", "boilerplate", "text"])
            if not done and spath.stat().st_size == 0:
                w.writeheader()
            w.writerows(new)
        done.add(acc)
        print(ticker, acc, len(sents), "sentences")

    # per-filing comparison, original vs boilerplate excluded
    by_filing = {}
    for r in srows:
        by_filing.setdefault((r["ticker"], r["accession"]), []).append(r)
    out = ["# Boilerplate vs news tone", ""]
    comp = []
    for (ticker, acc), rows in sorted(by_filing.items()):
        all_n = len(rows)
        bp = [r for r in rows if r["boilerplate"]]
        news = [r for r in rows if not r["boilerplate"]]
        def tone(rs):
            if not rs:
                return None
            return round(sum(r["pos"] - r["neg"] for r in rs) / len(rs), 4)
        comp.append({"ticker": ticker, "accession": acc,
                     "sentiment_all": tone(rows), "sentiment_news": tone(news),
                     "boilerplate_share": round(len(bp) / all_n, 3)})
    with (DATA / "scores_nobp.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "sentiment_all",
                                           "sentiment_news", "boilerplate_share"])
        w.writeheader()
        w.writerows(comp)
    moved = sorted(comp, key=lambda c: abs((c["sentiment_news"] or 0) - (c["sentiment_all"] or 0)), reverse=True)
    out.append(f"{len(comp)} filings. Boilerplate share of sentences: "
               f"{sum(c['boilerplate_share'] for c in comp) / len(comp):.0%} on average.")
    out.append("")
    out.append("Biggest shifts when boilerplate is removed:")
    for c in moved[:8]:
        out.append(f"- {c['ticker']} {c['accession']}: all {c['sentiment_all']} -> "
                   f"news-only {c['sentiment_news']} (boilerplate {c['boilerplate_share']:.0%})")
    out.append("")
    out.append("Limits: keyword patterns miss boilerplate phrased differently and can "
               "catch a real sentence that mentions risk factors. Scores are finbert's, "
               "tone only - no claim this predicts anything.")
    Path("report/boilerplate.md").write_text("\n".join(out))
    print("->", "data/sentences.csv", "data/scores_nobp.csv", "report/boilerplate.md")


if __name__ == "__main__":
    main()
