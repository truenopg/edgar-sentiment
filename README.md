# edgar-sentiment

Tracks the tone of SEC filings over time. Downloads recent 8-Ks from EDGAR
for a 15-company watchlist, scores every sentence with finbert
(ProsusAI/finbert, finance-tuned BERT), and plots each filing's mean
P(positive) - P(negative).

![filing tone](report/figures/filing_tone.png)

## What it shows

Most filings score near zero: 8-K language is legal boilerplate and finbert
reads it as neutral. The interesting cases are the outliers, e.g. JNJ's
strongly negative late-July filing or JPM's negative mid-October one -
worth reading the filing to see what was actually disclosed.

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
- `figures.py`, `figures_news.py`, `figures_10q.py` - the report figures

## Two form types, kept separate

8-Ks and 10-Qs are scored with the same pipeline but stored, compared and
plotted separately, and that is deliberate. The pilot (`report/tenq_pilot.md`)
showed the text mixes differ too much for one scale: boilerplate is 44% of
the sampled 8-K sentences but ~6% of 10-Q sentences, and 10-Q tone runs far
more negative because risk-factor language dominates. Merging both forms
into one timeline would read a change in filing mix as a change in tone.
Compare 8-K to 8-K and 10-Q to 10-Q, never across.

## Data

SEC EDGAR public APIs (no key): `company_tickers.json`, `data.sec.gov`
submissions, filing documents under `www.sec.gov/Archives`.
