"""Compare cached FinBERT sentence scores by section by issuer.

These are post-strata of an existing 200-fragment sample, not new inference
or a fresh sample from each section. Body-anchor checks are issuer-specific.
"""
import argparse
from collections import Counter, defaultdict
import csv
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
TENQ = ROOT / "data" / "tenq"
HEADINGS = (
    ("mda", r"Item 2\. Management(?:'|&#8217;)s Discussion and Analysis of Financial Condition and Results of Operations"),
    ("mda_end", r"Item 3\. Quantitative and Qualitative Disclosures About Market Risk"),
    ("risk_factors", r"Item 1A\. Risk Factors"),
    ("risk_end", r"Item 2\. Unregistered Sales of Equity Securities and Use of Proceeds"),
)


BODY_PREFIX = r"\bTable of Contents\s+"
META_ANCHORS = {name: BODY_PREFIX + heading + r"\b" for name, heading in HEADINGS}
TESLA_ANCHORS = {
    **META_ANCHORS,
    "risk_factors": r"\bItem 1A\. Risk Factors(?= Our operations and financial results)",
    "risk_end": (r"\bItem 2\. Unregistered Sales of Equity Securities and Use of Proceeds"
                 r"(?= None\. Item 3\. Defaults Upon Senior Securities)"),
}
ISSUER_ANCHORS = {"META": META_ANCHORS, "TSLA": TESLA_ANCHORS}


def accession_key(accession):
    return accession.replace("-", "")


def section_ranges(text, ticker="META"):
    hits = {}
    for name, pattern in ISSUER_ANCHORS[ticker].items():
        matches = list(re.finditer(pattern, text, re.I))
        if len(matches) != 1:
            raise ValueError(f"expected one body anchor for {name}, found {len(matches)}")
        hits[name] = matches[0]
    if not all(a.end() < b.start() for a, b in zip(hits.values(), list(hits.values())[1:])):
        raise ValueError("unexpected section order")
    return {name: (hits[name].end(), hits[end].start())
            for name, end in (("mda", "mda_end"), ("risk_factors", "risk_end"))}


def sampled_spans(text, cap=200):
    """Reproduce the original sampler while retaining offsets into raw text."""
    spans = []
    start = 0
    for sep in (*re.finditer(r"(?<=[.!?])\s+", text), None):
        end = sep.start() if sep is not None else len(text)
        chunk = text[start:end]
        clean = chunk.strip()
        if 25 <= len(clean) <= 1500:
            left = start + len(chunk) - len(chunk.lstrip())
            spans.append((left, left + len(clean)))
        if sep is not None:
            start = sep.end()
    if len(spans) > cap:
        step = len(spans) / cap
        spans = [spans[int(i * step)] for i in range(cap)]
    return spans


def bucket(span, ranges):
    start, end = span
    for section, (left, right) in ranges.items():
        if left <= start and end <= right:
            return section
        if start < right and left < end:
            return "boundary_overlap"
    return "other"


def load(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def audit(ticker="META"):
    cache = defaultdict(list)
    for row in load(TENQ / "sentences_10q.csv"):
        cache[(row["ticker"], accession_key(row["accession"]))].append(row)
    metadata = sorted((r for r in load(TENQ / "filings_10q.csv") if r["ticker"] == ticker),
                      key=lambda row: row["date"])
    if len(metadata) != 3 or len({r["accession"] for r in metadata}) != 3:
        raise ValueError(f"expected three filings for {ticker} in the frozen pilot")
    summary = []
    for filing in metadata:
        key = filing["ticker"], accession_key(filing["accession"])
        text = (TENQ / f"{key[0]}_{key[1]}.txt").read_text()
        ranges = section_ranges(text, ticker)
        spans = sampled_spans(text)
        scores = cache[key]
        if len(spans) != len(scores) or any(text[a:b] != row["text"]
                                             for (a, b), row in zip(spans, scores)):
            raise ValueError(f"cached sample does not align exactly for {key[1]}")
        buckets = defaultdict(list)
        for span, row in zip(spans, scores):
            buckets[bucket(span, ranges)].append(row)
        for section in ("mda", "risk_factors", "other", "boundary_overlap"):
            rows = buckets[section]
            summary.append({**{name: filing[name] for name in ("ticker", "accession", "date")},
                            "section": section, "n": len(rows),
                            "mean_tone": f'{mean(float(r["pos"]) - float(r["neg"]) for r in rows):.4f}' if rows else "",
                            "n_flagged": Counter(r["boilerplate"] for r in rows)["1"]})
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticker", choices=ISSUER_ANCHORS, default="META")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = audit(args.ticker)
    out = args.out or TENQ / ("meta_section_audit.csv" if args.ticker == "META" else "tesla_section_audit.csv")
    with out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
