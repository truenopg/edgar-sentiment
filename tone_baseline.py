"""Compare cached finbert sentence tone with a hand-built finance lexicon.

The question is whether the finance-tuned transformer earns its keep against a
cheap word list on the same sentences. Nothing here rescores filings: the
finbert numbers are the cached ones under data/, and the lexicon is applied to
the same sampled text.

The lexicon (data/lexicon_finance.csv) is hand-written for this repo, in the
spirit of the Loughran-McDonald categories but not that list and not a
substitute for it. It is a baseline, so it is deliberately simple: exact terms
and phrases, no stemming. A second variant adds a crude negation window so the
size of the negation problem can be measured instead of assumed.
"""
import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LEXICON = DATA / "lexicon_finance.csv"
SOURCES = (("8-K", DATA / "sentences.csv"), ("10-Q", DATA / "tenq" / "sentences_10q.csv"))
TOKEN = re.compile(r"[a-z][a-z'-]*")
NEGATORS = {"no", "not", "never", "none", "without", "cannot", "nor", "neither",
            "unable", "absence", "fails", "failed", "excluding"}
NEGATION_WINDOW = 3
OPPOSITE = {"negative": "positive", "positive": "negative"}


def load_lexicon(path=LEXICON):
    terms = defaultdict(list)
    for row in csv.DictReader(path.open()):
        terms[row["category"]].append(row["term"])
    patterns = {}
    for category, items in terms.items():
        # Longest first so "margin compression" wins over any single word.
        body = "|".join(re.escape(t) for t in sorted(items, key=len, reverse=True))
        patterns[category] = re.compile(r"(?<![a-z])(?:" + body + r")(?![a-z])", re.I)
    return patterns, dict(terms)


PATTERNS, TERMS = load_lexicon()
PHRASES = {category: [t for t in items if " " in t] for category, items in TERMS.items()}
WORDS = {category: {t for t in items if " " not in t} for category, items in TERMS.items()}


def score_sentence(text, negation=False):
    """Count lexicon hits, optionally flipping polarity inside a negation window."""
    lowered = text.lower()
    tokens = [(m.group(0), m.start(), m.end()) for m in TOKEN.finditer(lowered)]
    counts = {category: 0 for category in TERMS}
    flipped = 0
    phrase_spans = []
    for category, items in PHRASES.items():
        for term in items:
            for match in re.finditer(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", lowered):
                phrase_spans.append((match.start(), match.end(), category))

    def negated_before(position):
        prior = [(word, end) for word, start, end in tokens if end <= position]
        return any(word in NEGATORS for word, _ in prior[-NEGATION_WINDOW:])

    for start, end, category in phrase_spans:
        counts[category] += 1
        if negation and negated_before(start) and category in OPPOSITE:
            counts[category] -= 1
            counts[OPPOSITE[category]] += 1
            flipped += 1
    for word, start, end in tokens:
        if any(a <= start and end <= b for a, b, _ in phrase_spans):
            continue
        for category, items in WORDS.items():
            if word in items:
                counts[category] += 1
                if negation and negated_before(start) and category in OPPOSITE:
                    counts[category] -= 1
                    counts[OPPOSITE[category]] += 1
                    flipped += 1
                break
    net = counts["positive"] - counts["negative"]
    n_tokens = max(len(tokens), 1)
    return {"n_tokens": len(tokens), "net_terms": net, "flipped": flipped,
            "lexicon": round(100.0 * net / n_tokens, 4),
            **{f"n_{category}": counts[category] for category in counts}}


def load_sentences():
    rows = []
    for form, path in SOURCES:
        for position, row in enumerate(csv.DictReader(path.open())):
            tone = float(row["pos"]) - float(row["neg"])
            plain = score_sentence(row["text"])
            negated = score_sentence(row["text"], negation=True)
            rows.append({"form": form, "ticker": row["ticker"], "accession": row["accession"],
                         "sid": f"{form}:{row['accession']}:{position}",
                         "finbert": round(tone, 4), "boilerplate": int(row["boilerplate"]),
                         "n_tokens": plain["n_tokens"], "net_terms": plain["net_terms"],
                         "lexicon": plain["lexicon"], "net_terms_neg": negated["net_terms"],
                         "lexicon_neg": negated["lexicon"], "flipped": negated["flipped"],
                         **{k: v for k, v in plain.items()
                            if k.startswith("n_") and k != "n_tokens"}})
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


def centred_agreement(rows, field="lexicon"):
    """Sign agreement after removing each scorer's own median.

    Raw sign agreement is dominated by the lexicon's positive offset (most
    sentences match some positive term), so it says nothing about whether the
    two rank sentences the same way.
    """
    if not rows:
        return {"n": 0, "rate": float("nan")}
    fin_mid = median([r["finbert"] for r in rows])
    lex_mid = median([r[field] for r in rows])
    both = [r for r in rows if r["finbert"] != fin_mid and r[field] != lex_mid]
    same = sum(1 for r in both if sign(r["finbert"] - fin_mid) == sign(r[field] - lex_mid))
    return {"n": len(both), "rate": same / len(both) if both else float("nan")}


def net_buckets(rows, field="net_terms"):
    buckets = [("<= -2", lambda n: n <= -2), ("-1", lambda n: n == -1), ("0", lambda n: n == 0),
               ("+1", lambda n: n == 1), (">= +2", lambda n: n >= 2)]
    out = []
    for label, test in buckets:
        chunk = [r for r in rows if test(r[field])]
        out.append((label, len(chunk), round(mean(r["finbert"] for r in chunk), 4) if chunk else None))
    return out


def triage(rows, share=0.1, field="net_terms"):
    """If the lexicon were used to flag the most negative sentences, how well
    does it match what finbert calls most negative?"""
    if not rows:
        return None
    ordered = sorted(rows, key=lambda r: r["finbert"])
    cut = max(int(len(ordered) * share), 1)
    worst = {r["sid"] for r in ordered[:cut]}
    flagged = [r for r in rows if r[field] < 0]
    hit = sum(1 for r in flagged if r["sid"] in worst)
    return {"cut": cut, "flagged": len(flagged), "hits": hit,
            "precision": hit / len(flagged) if flagged else float("nan"),
            "recall": hit / cut, "base_rate": cut / len(rows)}


def summarise(rows, field="lexicon"):
    by_filing = defaultdict(list)
    for row in rows:
        by_filing[(row["form"], row["ticker"], row["accession"])].append(row)
    filing_fin = [mean(r["finbert"] for r in group) for group in by_filing.values()]
    filing_lex = [mean(r[field] for r in group) for group in by_filing.values()]
    return {"filings": len(by_filing), "sentences": len(rows),
            "rho_filing": spearman(filing_lex, filing_fin),
            "rho_sentence": spearman([r[field] for r in rows], [r["finbert"] for r in rows]),
            "centred": centred_agreement(rows, field),
            "centred_boiler": centred_agreement([r for r in rows if r["boilerplate"]], field),
            "centred_clean": centred_agreement([r for r in rows if not r["boilerplate"]], field),
            "buckets": net_buckets(rows, "net_terms" if field == "lexicon" else "net_terms_neg"),
            "triage": triage(rows, field="net_terms" if field == "lexicon" else "net_terms_neg"),
            "mean_finbert": mean(r["finbert"] for r in rows),
            "mean_lexicon": mean(r[field] for r in rows),
            "hits": sum(1 for r in rows if r["net_terms" if field == "lexicon" else "net_terms_neg"])}


def report(rows, label, field):
    print(f"\n{label}")
    for form in ("8-K", "10-Q"):
        stats = summarise([r for r in rows if r["form"] == form], field)
        print(f"  {form}: {stats['filings']} filings, {stats['sentences']} sentences, "
              f"{stats['hits']} with a hit, mean lexicon {stats['mean_lexicon']:+.4f}")
        print(f"    spearman: filings {stats['rho_filing']:+.3f}, sentences {stats['rho_sentence']:+.3f}")
        print(f"    centred sign agreement {stats['centred']['rate']:.3f} on {stats['centred']['n']} "
              f"(boilerplate {stats['centred_boiler']['rate']:.3f}/{stats['centred_boiler']['n']}, "
              f"clean {stats['centred_clean']['rate']:.3f}/{stats['centred_clean']['n']})")
        print("    net terms -> mean finbert: " + ", ".join(
            f"{label_}{'':0s}{tone:+.3f}(n={n})" for label_, n, tone in stats["buckets"]))
        t = stats["triage"]
        print(f"    triage: flags {t['flagged']}, precision {t['precision']:.3f}, "
              f"recall {t['recall']:.3f}, base rate {t['base_rate']:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DATA / "baseline_sentences.csv")
    args = parser.parse_args()
    rows = load_sentences()
    fields = ["form", "ticker", "accession", "sid", "finbert", "lexicon", "net_terms",
              "lexicon_neg", "net_terms_neg", "flipped", "n_tokens", "boilerplate",
              "n_negative", "n_positive", "n_uncertainty", "n_litigious"]
    with args.out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"lexicon terms: { {k: len(v) for k, v in TERMS.items()} } -> {args.out} ({len(rows)} sentences)")
    print(f"negation flips: {sum(1 for r in rows if r['flipped'])} sentences changed")
    report(rows, "plain lexicon", "lexicon")
    report(rows, "negation-aware lexicon", "lexicon_neg")


if __name__ == "__main__":
    main()
