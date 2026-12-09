"""Sampling-bias check: score the FULL text of the smallest 10-Qs and
compare against the 200-sentence sample tone in scores_10q.csv."""
import csv, re
from pathlib import Path
from score_filings import scorer
from score_sentences import BOILER

FILES = ["AAPL_0000320193-26-000006", "AAPL_0000320193-26-000020",
         "AAPL_0000320193-26-000013", "XOM_0002115436-26-000020",
         "XOM_0000034088-26-000093"]
pipe = scorer()
import os
done = set()
if os.path.exists("data/tenq/full_vs_sample.csv"):
    import csv as _c
    done = {r["accession"] for r in _c.DictReader(open("data/tenq/full_vs_sample.csv"))}
for stem in FILES:
    acc = stem.split("_", 1)[1]
    if acc in done:
        continue
    text = Path(f"data/tenq/{stem}.txt").read_text()
    parts = re.split(r"(?<=[.!?])\s+", text)
    sents = [s.strip() for s in parts if 25 <= len(s) <= 1500]
    pos = neg = bp = 0
    for i in range(0, len(sents), 32):
        batch = sents[i:i + 32]
        for j, res in enumerate(pipe(batch)):
            p = {r["label"]: r["score"] for r in res}
            pos += p.get("positive", 0); neg += p.get("negative", 0)
            bp += int(bool(BOILER.search(batch[j])))
    tone_all = (pos - neg) / len(sents)
    row = {"accession": acc, "ticker": stem.split("_")[0],
           "n_full": len(sents), "full_all": round(tone_all, 4),
           "boilerplate_share_full": round(bp / len(sents), 3)}
    first = not os.path.exists("data/tenq/full_vs_sample.csv")
    with open("data/tenq/full_vs_sample.csv", "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["accession", "ticker", "n_full", "full_all", "boilerplate_share_full"])
        if first: w.writeheader()
        w.writerow(row)
    print(stem, len(sents), "sentences ->", round(tone_all, 4), flush=True)
print("chunk done")
