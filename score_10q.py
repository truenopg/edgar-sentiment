"""10-Q pilot scoring: same finbert + boilerplate flags as the 8-K sample.

Reads data/tenq/*.txt, scores up to 200 evenly-sampled sentences per filing
(10-Qs run thousands of sentences; the cap is the pilot's main limit),
writes data/tenq/sentences_10q.csv and scores_10q.csv. Resumable per filing.
"""
import csv
from pathlib import Path

from score_filings import scorer, sentences
from score_sentences import BOILER

TENQ = Path("data/tenq")

def main() -> None:
    pipe = scorer()
    spath = TENQ / "sentences_10q.csv"
    srows, done = [], set()
    if spath.exists():
        with spath.open() as fh:
            for r in csv.DictReader(fh):
                srows.append(r)
                done.add(r["accession"])
        print(f"resume: {len(done)} filings already scored")
    for f in sorted(TENQ.glob("*.txt")):
        ticker, acc = f.stem.split("_", 1)
        done_norm = {d.replace("-", "") for d in done}
        if acc.replace("-", "") in done_norm:
            continue
        sents = sentences(f.read_text())
        new = []
        for i in range(0, len(sents), 32):
            batch = sents[i:i + 32]
            for j, res in enumerate(pipe(batch)):
                p = {r["label"]: r["score"] for r in res}
                new.append({"ticker": ticker, "accession": acc,
                            "pos": round(p.get("positive", 0), 4),
                            "neg": round(p.get("negative", 0), 4),
                            "boilerplate": int(bool(BOILER.search(batch[j]))),
                            "text": batch[j]})
        srows.extend(new)
        with spath.open("a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "pos", "neg", "boilerplate", "text"])
            if not done and spath.stat().st_size == 0:
                w.writeheader()
            w.writerows(new)
        done.add(acc)
        print(ticker, acc, len(sents), "sentences", flush=True)

    by_filing = {}
    for r in srows:
        r["pos"] = float(r["pos"]); r["neg"] = float(r["neg"])
        by_filing.setdefault((r["ticker"], r["accession"]), []).append(r)
    comp = []
    for (ticker, acc), rows in sorted(by_filing.items()):
        news = [r for r in rows if not int(r["boilerplate"])]
        def tone(rs):
            return round(sum(r["pos"] - r["neg"] for r in rs) / len(rs), 4) if rs else None
        comp.append({"ticker": ticker, "accession": acc,
                     "sentiment_all": tone(rows), "sentiment_news": tone(news),
                     "boilerplate_share": round(1 - len(news) / len(rows), 3)})
    with (TENQ / "scores_10q.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "sentiment_all", "sentiment_news", "boilerplate_share"])
        w.writeheader()
        w.writerows(comp)
    print("->", spath, TENQ / "scores_10q.csv")

if __name__ == "__main__":
    main()
