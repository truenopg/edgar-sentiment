"""Rebuild every derived artifact here from the cached data, then check it.

The repo separates three kinds of file:

- inputs    cached model output and filing metadata (data/sentences.csv,
            data/tenq/sentences_10q.csv, filings and score tables). Regenerating
            these needs the finbert weights and a download, so they are inputs.
- derived   tables this repo computes from those inputs: the two section
            audits, the coverage inventory and the sentence-level baseline.
- authored  the markdown reports and the figures.

`--build` reruns the analysis scripts in order and rewrites MANIFEST.sha256.
`--check` recomputes the hashes and compares them with that manifest, so a
reader can tell whether what they have is what the reports were written from.
`--claims` recomputes a handful of numbers quoted in the reports and fails if
the report text no longer contains them.

Nothing here calls the network or scores a sentence; it only re-aggregates
cached output.
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "MANIFEST.sha256"
PY = [sys.executable, "-B"]

INPUTS = [
    "data/filings.csv",
    "data/scores.csv",
    "data/scores_nobp.csv",
    "data/sentences.csv",
    "data/lexicon_finance.csv",
    "data/tenq/filings_10q.csv",
    "data/tenq/scores_10q.csv",
    "data/tenq/sentences_10q.csv",
    "data/tenq/full_vs_sample.csv",
]
DERIVED = [
    "data/tenq/meta_section_audit.csv",
    "data/tenq/tesla_section_audit.csv",
    "data/tenq/section_coverage.csv",
    "data/baseline_sentences.csv",
]
AUTHORED = [
    "README.md",
    "report/boilerplate.md",
    "report/drilldown.md",
    "report/meta_sections.md",
    "report/section_coverage.md",
    "report/tenq_pilot.md",
    "report/tesla_sections.md",
    "report/tone_baseline.md",
]
FIGURES = [
    "report/figures/baseline_buckets.png",
    "report/figures/filing_tone.png",
    "report/figures/filing_tone_news.png",
    "report/figures/meta_section_audit.png",
    "report/figures/tenq_tone.png",
]

ANALYSIS = [
    ("sections", [PY + ["audit_10q_sections.py", "--ticker", "META",
                        "--out", "data/tenq/meta_section_audit.csv"],
                  PY + ["audit_10q_sections.py", "--ticker", "TSLA",
                        "--out", "data/tenq/tesla_section_audit.csv"]]),
    ("coverage", [PY + ["audit_coverage.py"]]),
    ("baseline", [PY + ["tone_baseline.py"]]),
]
PLOTS = [
    ("filing_tone", PY + ["figures.py"]),
    ("filing_tone_news", PY + ["figures_news.py"]),
    ("tenq_tone", PY + ["figures_10q.py"]),
    ("meta_section_audit", PY + ["figures_meta_sections.py"]),
    ("baseline_buckets", PY + ["figures_baseline.py"]),
]


def digest(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


HARD = INPUTS + DERIVED + AUTHORED
SOFT = FIGURES


def tracked():
    return HARD + SOFT


def run(command, label):
    print(f"  {label}: {' '.join(command[1:])}")
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout[-2000:])
        print(result.stderr[-2000:], file=sys.stderr)
        raise SystemExit(f"{label} failed")


def build(with_figures=True):
    for label, commands in ANALYSIS:
        for command in commands:
            run(command, label)
    if with_figures:
        for label, command in PLOTS:
            run(command, label)
    write_manifest()


def write_manifest():
    missing = [path for path in tracked() if not (ROOT / path).exists()]
    if missing:
        raise SystemExit(f"cannot hash missing files: {missing}")
    lines = ["# sha256 of the files this repo ships, sorted by path.",
             "# rebuild the derived rows and figures with: python3 reproduce.py --build",
             "# verify with: python3 reproduce.py --check"]
    for path in sorted(tracked()):
        lines.append(f"{digest(ROOT / path)}  {path}")
    MANIFEST.write_text("\n".join(lines) + "\n")
    print(f"-> {MANIFEST.name} ({len(tracked())} files)")


def read_manifest():
    expected = {}
    for line in MANIFEST.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        sha, path = line.split("  ", 1)
        expected[path] = sha
    return expected


def check():
    if not MANIFEST.exists():
        raise SystemExit("MANIFEST.sha256 missing; run --build")
    expected = read_manifest()
    problems = []
    warnings = []
    for path, sha in sorted(expected.items()):
        actual = ROOT / path
        if not actual.exists():
            problems.append((path, "missing"))
        elif digest(actual) != sha:
            (warnings if path in SOFT else problems).append((path, "changed"))
    listed = set(expected)
    unlisted = [p for p in tracked() if p not in listed]
    stale = [p for p in listed if p not in set(tracked())]
    for path, state in problems:
        print(f"  {state:8s} {path}")
    for path, state in warnings:
        print(f"  {state:8s} {path} (figure: PNG bytes depend on the matplotlib version)")
    for path in unlisted:
        print(f"  unlisted {path}")
    for path in stale:
        print(f"  stale    {path}")
    ok = not problems and not unlisted and not stale
    if warnings and ok:
        print(f"  {len(warnings)} figure(s) differ; rerun --build if the matplotlib version changed")
    print(f"{len(expected)} files hashed, "
          f"{'all match' if ok else f'{len(problems)} mismatch, {len(unlisted)} unlisted, {len(stale)} stale'}")
    return ok


def claims():
    """Recompute numbers the reports quote and look for them in the text."""
    from audit_coverage import inventory
    from audit_10q_sections import audit
    from tone_baseline import load_sentences, summarise

    meta = {(r["section"], r["accession"]): r for r in audit("META")}
    mda = [r for (section, _), r in meta.items() if section == "mda"]
    risk = [r for (section, _), r in meta.items() if section == "risk_factors"]
    tesla = [r for r in audit("TSLA") if r["section"] == "risk_factors"]
    coverage = inventory()
    rows = load_sentences()
    eight = summarise([r for r in rows if r["form"] == "8-K"])
    tenq = summarise([r for r in rows if r["form"] == "10-Q"])
    verified = {r["ticker"] for r in coverage if r["coverage"].startswith("verified")}

    checks = [
        ("Meta MD&A fragments per filing", f"{int(mda[0]['n'])}", "report/meta_sections.md"),
        ("Meta risk fragments per filing", f"{int(risk[0]['n'])}", "report/meta_sections.md"),
        ("Tesla risk fragments", f"{sum(int(r['n']) for r in tesla)}", "report/tesla_sections.md"),
        ("8-K filings scored", f"{eight['filings']}", "report/tone_baseline.md"),
        ("10-Q filings scored", f"{tenq['filings']}", "report/tone_baseline.md"),
        ("8-K sentences", f"{eight['sentences']:,}", "report/tone_baseline.md"),
        ("10-Q sentences", f"{tenq['sentences']:,}", "report/tone_baseline.md"),
        ("10-Q triage precision", f"{tenq['triage']['precision']:.2f}", "report/tone_baseline.md"),
        ("10-Q triage recall", f"{tenq['triage']['recall']:.2f}", "report/tone_baseline.md"),
        ("verified issuers out of all", f"{len(verified)} of {len({r['ticker'] for r in coverage})}",
         "report/section_coverage.md"),
        ("flipped sentences", f"{sum(1 for r in rows if r['flipped'])}", "report/tone_baseline.md"),
    ]
    failures = 0
    for label, value, report in checks:
        text = (ROOT / report).read_text()
        found = value in text
        failures += 0 if found else 1
        print(f"  {'ok  ' if found else 'MISS'} {label}: {value!r} in {report}")
    print(f"{len(checks)} claims checked, {failures} not found")
    return failures == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build", action="store_true", help="regenerate artifacts and rewrite the manifest")
    parser.add_argument("--check", action="store_true", help="verify files against MANIFEST.sha256")
    parser.add_argument("--claims", action="store_true", help="verify numbers quoted in the reports")
    parser.add_argument("--skip-figures", action="store_true", help="with --build: leave the PNGs alone")
    args = parser.parse_args()
    if not (args.build or args.check or args.claims):
        args.check = True
    if args.build:
        build(with_figures=not args.skip_figures)
    if args.claims and not claims():
        raise SystemExit(1)
    if args.check and not check():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
