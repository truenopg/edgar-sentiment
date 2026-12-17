# 10-Q pilot

29 recent 10-Qs (3 per watchlist ticker, one ticker had 2), same finbert +
boilerplate pipeline as the 8-K sample, max 200 evenly-sampled sentences per
filing (10-Qs run thousands - the cap is the pilot's main limit).

Findings:
- The keyword flag covers about 6% of sampled 10-Q fragments per filing on
  average, versus 44% in the original 50-filing 8-K comparison (40% in the
  expanded 75-filing sample). The mean absolute change in 10-Q tone when
  dropping flagged fragments is 0.0036. These are filter hit rates, not a
  measurement of all legal text.
- Whole-filing tone is more negative in this 10-Q sample than in the 8-K
  sample. This comparison does not identify the cause. In the separate
  [Meta section audit](meta_sections.md), risk factors score more negatively
  than management discussion in each of three filings, despite a low flag rate.

Limits: keyword boilerplate detection (both directions); 200-sentence even
sample per filing, not full-text; finbert tone only - no claim any of this
predicts returns; 29 filings is a pilot, not a sample to generalize from.

Sampling-sensitivity check ([CSV](../data/tenq/full_vs_sample.csv)): the five
shortest cached filings (238–394 eligible fragments) were scored without the
cap, using the same text splitter and length filters. The 200-fragment score
changed by up to 0.0371 in absolute terms (mean 0.0206); the sign stayed the
same in these five cases. The largest change in keyword flag share was 0.02.
This is a check on five short filings, not an error bound for the full sample.
