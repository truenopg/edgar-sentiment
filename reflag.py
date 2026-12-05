"""Re-derive boilerplate flags + scores_nobp after a PATTERNS change, no rescoring."""
import csv
import re
from pathlib import Path
PATTERNS = [
    r"forward-looking statements",
    r"risk factors",
    r"undue reliance",
    r"securities and exchange commission",
    r"exhibit\s*(index|number|\d)",
    r"signatures?\b",
    r"pursuant to the requirements",
    r"duly authorized",
    r"item\s*\d\.\d\d",
    r"table of contents",
    r"emerging growth company",
    r"check the appropriate box",
    r"cover page interactive data file",
    r"inline xbrl",
]
BOILER = re.compile("|".join(PATTERNS), re.I)
DATA = Path("data")

rows = list(csv.DictReader((DATA / "sentences.csv").open()))
changed = 0
for r in rows:
    new = int(bool(BOILER.search(r["text"])))
    if new != int(r["boilerplate"]):
        changed += 1
        r["boilerplate"] = str(new)
print(f"{changed} flags changed of {len(rows)}")
with (DATA / "sentences.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "idx", "pos", "neg", "boilerplate", "text"])
    w.writeheader()
    w.writerows(rows)

by_filing = {}
for r in rows:
    r["pos"] = float(r["pos"]); r["neg"] = float(r["neg"])
    by_filing.setdefault((r["ticker"], r["accession"]), []).append(r)

def tone(rs):
    return round(sum(r["pos"] - r["neg"] for r in rs) / len(rs), 4) if rs else None

comp = []
for (ticker, acc), frs in sorted(by_filing.items()):
    bp = [r for r in frs if r["boilerplate"] == "1"]
    news = [r for r in frs if r["boilerplate"] == "0"]
    comp.append({"ticker": ticker, "accession": acc,
                 "sentiment_all": tone(frs), "sentiment_news": tone(news),
                 "boilerplate_share": round(len(bp) / len(frs), 3)})
with (DATA / "scores_nobp.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["ticker", "accession", "sentiment_all", "sentiment_news", "boilerplate_share"])
    w.writeheader()
    w.writerows(comp)

moved = sorted(comp, key=lambda c: abs((c["sentiment_news"] or 0) - (c["sentiment_all"] or 0)), reverse=True)
out = ["# Boilerplate vs news tone", ""]
out.append(f"{len(comp)} filings. Boilerplate share of sentences: "
           f"{sum(c['boilerplate_share'] for c in comp) / len(comp):.0%} on average.")
out += ["", "Biggest shifts when boilerplate is removed:"]
for c in moved[:8]:
    out.append(f"- {c['ticker']} {c['accession']}: all {c['sentiment_all']} -> "
               f"news-only {c['sentiment_news']} (boilerplate {c['boilerplate_share']:.0%})")
out += ["", "Limits: keyword patterns miss boilerplate phrased differently and can "
            "catch a real sentence that mentions risk factors. Scores are finbert's, "
            "tone only - no claim this predicts anything."]
Path("report/boilerplate.md").write_text("\n".join(out))
print("rewritten: sentences.csv, scores_nobp.csv, report/boilerplate.md")
