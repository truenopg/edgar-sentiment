"""Compare cached finbert sentence tone with a hand-built finance lexicon.

The question is whether the finance-tuned transformer earns its keep against a
cheap word list on the same sentences. Nothing here rescores filings: the
finbert numbers are the cached ones under data/, and the lexicon is applied to
the same sampled text.

The lexicon (data/lexicon_finance.csv) is hand-written for this repo, in the
spirit of the Loughran-McDonald categories but not that list and not a
substitute for it. It is a baseline, so it is deliberately simple: exact terms
and phrases, no negation handling, no stemming.
"""
import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LEXICON = DATA / "lexicon_finance.csv"
SOURCES = (("8-K", DATA / "sentences.csv"), ("10-Q", DATA / "tenq" / "sentences_10q.csv"))
TOKEN = re.compile(r"[a-z][a-z'-]*")


def load_lexicon(path=LEXICON):
    terms = defaultdict(list)
    for row in csv.DictReader(path.open()):
        terms[row["category"]].append(row["term"])
    patterns = {}
    for category, items in terms.items():
        # Longest first so "margin compression" wins over any single word.
        body = "|".join(re.escape(t) for t in sorted(items, key=len, reverse=True))
        patterns[category] = re.compile(r"(?<![a-z])(?:" + body + r")(?![a-z])", re.I)
    return patterns, terms


def score_sentence(text, patterns):
    lowered = text.lower()
    tokens = TOKEN.findall(lowered)
    counts = {category: len(pattern.findall(lowered)) for category, pattern in patterns.items()}
    n_tokens = max(len(tokens), 1)
    net = counts["positive"] - counts["negative"]
    return {"n_tokens": len(tokens),
            "net_terms": net,
            "lexicon": round(100.0 * net / n_tokens, 4),
            **{f"n_{category}": count for category, count in counts.items()}}


def load_sentences():
    rows = []
    for form, path in SOURCES:
        for position, row in enumerate(csv.DictReader(path.open())):
            tone = float(row["pos"]) - float(row["neg"])
            scored = score_sentence(row["text"], PATTERNS)
            rows.append({"form": form, "ticker": row["ticker"], "accession": row["accession"],
                         "sid": f"{form}:{row['accession']}:{position}",
                         "finbert": round(tone, 4), "boilerplate": int(row["boilerplate"]),
                         **scored})
    return rows


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        shared = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = shared
        i = j + 1
    return out


def spearman(xs, ys):
    rx, ry = ranks(xs), ranks(ys)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def sign(value):
    return (value > 0) - (value < 0)


def median(values):
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2


def centred_agreement(rows):
    """Sign agreement after removing each scorer's own median.

    Raw sign agreement is dominated by the lexicon's positive offset (most
    sentences match some positive term), so it says nothing about whether the
    two rank sentences the same way.
    """
    if not rows:
        return None
    fin_mid = median([r["finbert"] for r in rows])
    lex_mid = median([r["lexicon"] for r in rows])
    both = [r for r in rows if r["finbert"] != fin_mid and r["lexicon"] != lex_mid]
    same = sum(1 for r in both if sign(r["finbert"] - fin_mid) == sign(r["lexicon"] - lex_mid))
    return {"n": len(both), "rate": same / len(both) if both else float("nan")}


def net_buckets(rows):
    buckets = [("<= -2", lambda n: n <= -2), ("-1", lambda n: n == -1), ("0", lambda n: n == 0),
               ("+1", lambda n: n == 1), (">= +2", lambda n: n >= 2)]
    out = []
    for label, test in buckets:
        chunk = [r for r in rows if test(r["net_terms"])]
        out.append((label, len(chunk), round(mean(r["finbert"] for r in chunk), 4) if chunk else None))
    return out


def triage(rows, share=0.1):
    """If the lexicon were used to flag the most negative sentences, how well
    does it match what finbert calls most negative?"""
    if not rows:
        return None
    ordered = sorted(rows, key=lambda r: r["finbert"])
    cut = max(int(len(ordered) * share), 1)
    worst = {r["sid"] for r in ordered[:cut]}
    flagged = [r for r in rows if r["net_terms"] < 0]
    hit = sum(1 for r in flagged if r["sid"] in worst)
    return {"cut": cut, "flagged": len(flagged), "hits": hit,
            "precision": hit / len(flagged) if flagged else float("nan"),
            "recall": hit / cut, "base_rate": cut / len(rows)}


def summarise(rows):
    by_filing = defaultdict(list)
    for row in rows:
        by_filing[(row["form"], row["ticker"], row["accession"])].append(row)
    filing_fin = [mean(r["finbert"] for r in group) for group in by_filing.values()]
    filing_lex = [mean(r["lexicon"] for r in group) for group in by_filing.values()]
    boiler = [r for r in rows if r["boilerplate"]]
    clean = [r for r in rows if not r["boilerplate"]]
    return {"filings": len(by_filing), "sentences": len(rows),
            "rho_filing": spearman(filing_lex, filing_fin),
            "rho_sentence": spearman([r["lexicon"] for r in rows], [r["finbert"] for r in rows]),
            "centred": centred_agreement(rows),
            "centred_boiler": centred_agreement(boiler),
            "centred_clean": centred_agreement(clean),
            "buckets": net_buckets(rows),
            "triage": triage(rows),
            "mean_finbert": mean(r["finbert"] for r in rows),
            "mean_lexicon": mean(r["lexicon"] for r in rows),
            "lexicon_hits": sum(1 for r in rows if r["net_terms"])}


PATTERNS, TERMS = load_lexicon()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DATA / "baseline_sentences.csv")
    args = parser.parse_args()
    rows = load_sentences()
    fields = ["form", "ticker", "accession", "sid", "finbert", "lexicon", "net_terms", "n_tokens",
              "boilerplate", "n_negative", "n_positive", "n_uncertainty", "n_litigious"]
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"lexicon terms: { {k: len(v) for k, v in TERMS.items()} } -> {args.out} ({len(rows)} sentences)")
    for form in ("8-K", "10-Q"):
        stats = summarise([r for r in rows if r["form"] == form])
        print(f"\n{form}: {stats['filings']} filings, {stats['sentences']} sentences")
        print(f"  spearman(finbert, lexicon): filings {stats['rho_filing']:+.3f}, sentences {stats['rho_sentence']:+.3f}")
        print(f"  mean finbert {stats['mean_finbert']:+.4f}  mean lexicon {stats['mean_lexicon']:+.4f}  "
              f"sentences with any lexicon hit {stats['lexicon_hits']}")
        for label in ("centred", "centred_boiler", "centred_clean"):
            a = stats[label]
            print(f"  {label} sign agreement {a['rate']:.3f} on {a['n']} sentences")
        print("  net lexicon terms -> mean finbert tone:")
        for label, n, tone in stats["buckets"]:
            print(f"    {label:>7s} n={n:4d}  {tone:+.4f}")
        t = stats["triage"]
        print(f"  triage: bottom-decile finbert {t['cut']} sentences; lexicon flags {t['flagged']}; "
              f"precision {t['precision']:.3f} recall {t['recall']:.3f} (base rate {t['base_rate']:.3f})")


if __name__ == "__main__":
    main()
