# edgar-sentiment

Tracks the tone of SEC filings over time. Downloads recent 8-Ks from EDGAR
for a 15-company watchlist, scores sampled text fragments with FinBERT
(ProsusAI/finbert, finance-tuned BERT), and plots each filing's mean
P(positive) - P(negative).

![filing tone](report/figures/filing_tone.png)

## What it shows

Many 8-Ks score near zero. The keyword filter flags some standard legal and
cover-page text, but the score still depends on the mix of sampled text. The interesting cases are the outliers, e.g. JNJ's
strongly negative late-July filing or JPM's negative mid-October one -
worth reading the filing to see what was actually disclosed.

## Does finbert earn its keep?

[tone_baseline.md](report/tone_baseline.md) puts a hand-written 258-term finance
lexicon on the same 7,498 cached sentences. The word list orders filings almost
independently of finbert (rank correlation +0.11 on 8-Ks, +0.14 on 10-Qs), agrees
with it on 77% of the sentences where it fires in 10-Qs and 50% in 8-Ks, and the
8-K disagreements sit almost entirely in boilerplate (31% agreement there, 74%
elsewhere). Used as a triage filter it recovers 44% of the 10-Q sentences finbert
scores most negative at 2.7x the base rate: a screening aid, not a replacement.
Adding negation handling changes almost nothing (53 of 7,498 sentences), so the
gap is text composition, not polarity logic.

## What it is not

Not a price signal and not investment advice. Filing tone is descriptive
text analysis. Nothing here tests whether tone predicts returns, and small
sampled-sentence counts (a few dozen per filing) make single scores noisy.

## Layout

- `edgar/client.py` - polite EDGAR client (declared UA, ~8 req/s cap, cached downloads)
- `fetch_sample.py` - last 5 8-Ks per watchlist ticker -> `data/` + `data/filings.csv`
- `fetch_more.py` - adds tickers to the 8-K sample without re-downloading
- `score_filings.py` - sentence-level finbert scoring -> `data/scores.csv` (resumable)
- `score_sentences.py` - per-sentence scores + boilerplate flags -> `data/sentences.csv`,
  `data/scores_nobp.csv`, `report/boilerplate.md`
- `reflag.py` - re-derives boilerplate flags after a PATTERNS change, no rescoring
- `fetch_10q.py` / `score_10q.py` - 10-Q pilot under `data/tenq/` (see below)
- `figures.py`, `figures_news.py`, `figures_10q.py` - the general report figures
- `audit_10q_sections.py` / `figures_meta_sections.py` - [Meta](report/meta_sections.md) and [Tesla](report/tesla_sections.md) section audits
- `audit_coverage.py` - [section coverage](report/section_coverage.md) across all 29 cached 10-Qs; verified issuers only, no tone for the rest
- `tone_baseline.py`, `figures_baseline.py`, `data/lexicon_finance.csv` - [finbert vs a 258-term word list](report/tone_baseline.md) on the same cached sentences
- `reproduce.py` + `MANIFEST.sha256` - rebuild every table and figure, then check them against the pinned hashes

## Two form types, kept separate

8-Ks and 10-Qs are scored with the same pipeline but stored, compared and
plotted separately, and that is deliberate. The pilot (`report/tenq_pilot.md`)
found that the keyword filter flagged about 6% of 10-Q fragments per filing on
average, versus about 40% in the current 8-K sample. These percentages are
filter hit rates, not measured shares of legal text. The
[Meta section audit](report/meta_sections.md) shows why that distinction matters:
risk-factor text can score negatively while rarely matching the keyword filter.
[Section coverage](report/section_coverage.md) records which issuers have a
section split we can defend (2 of 10) and why the rest do not.
A pooled timeline can mistake changes in the mix of forms or sections for
changes in tone.

## Reproducibility

`MANIFEST.sha256` pins the hash of every file the repo ships. Three commands:

```bash
python3 reproduce.py --check    # do my files match the manifest?
python3 reproduce.py --claims   # do the reports still contain the numbers the data gives?
python3 reproduce.py --build    # rerun the analysis and figures, rewrite the manifest
```

The inputs are the cached finbert sentence scores and the filing tables, so a
build re-aggregates rather than re-scores: reproducing the scores themselves
needs the model weights and a fresh EDGAR download. `--claims` recomputes
eleven numbers quoted in the reports (fragment counts, filing and sentence
totals, triage precision and recall, how many issuers have a verified section
split) and fails if a report no longer contains them. Figure PNGs are hashed
too, but their bytes depend on the matplotlib version, so a figure mismatch is
reported as a warning rather than a failure.

## Data

SEC EDGAR public APIs (no key): `company_tickers.json`, `data.sec.gov`
submissions, filing documents under `www.sec.gov/Archives`.
