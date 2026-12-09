# 10-Q pilot

29 recent 10-Qs (3 per watchlist ticker, one ticker had 2), same finbert +
boilerplate pipeline as the 8-K sample, max 200 evenly-sampled sentences per
filing (10-Qs run thousands - the cap is the pilot's main limit).

Findings:
- Boilerplate share is ~6% in 10-Qs vs 44% in the 8-K sample. The legal
  blocks that dominate 8-Ks barely register here, so the news-only
  correction barely moves the score (avg |shift| 0.0036 vs headline
  shifts in the 8-K sample). The boilerplate problem is an 8-K artifact.
- 10-Q tone is far more negative overall (META -0.22, MSFT -0.15, NVDA
  -0.10 avg) than 8-K tone: risk-factor and legal-hedge language is the
  bulk of a 10-Q, and finbert reads hedged caution as negative. JPM and
  TSLA are the only mildly positive ones in this sample.
- So cross-form tone comparison is not apples to apples: an 8-K score and
  a 10-Q score measure different text mixes, not different news.

Limits: keyword boilerplate detection (both directions); 200-sentence even
sample per filing, not full-text; finbert tone only - no claim any of this
predicts returns; 29 filings is a pilot, not a sample to generalize from.

Sampling-bias check (full_vs_sample.csv): the five smallest filings
(238-394 sentences) were also scored in full. The 200-sentence even sample
moves a single filing's tone by up to +/-0.037 (mean |diff| 0.021), always
preserving sign and rough magnitude; boilerplate-share estimates are stable
to within 0.02. Treat any single 10-Q score as noisy at the +/-0.03 level.
