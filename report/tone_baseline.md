# Does finbert beat a word list?

![buckets](figures/baseline_buckets.png)

A 258-term finance lexicon (`data/lexicon_finance.csv`, hand-written here, no
negation handling, no stemming) scored the same 7,498 cached sentences that
finbert scored: 1,698 from 75 8-Ks and 5,800 from 29 10-Qs. Nothing was
rescored; `python3 tone_baseline.py` reproduces every number below and writes
`data/baseline_sentences.csv`.

## Ranking filings: barely related

| Form | Filings | Sentences | Spearman, filing means | Spearman, sentences |
| --- | --- | --- | --- | --- |
| 8-K | 75 | 1,698 | +0.13 | +0.06 |
| 10-Q | 29 | 5,800 | +0.20 | +0.42 |

At filing level the two scorers order filings almost independently. With 75 and
29 points those correlations are noisy, so the honest reading is "no usable
agreement", not "no relationship".

## Direction, when the lexicon fires

Raw sign agreement is meaningless here: the lexicon's own mean is +0.28 (8-K)
and +0.42 (10-Q), because most sentences match some positive term. Removing each
scorer's median first:

| Form | Sentences with a hit | Direction agreement | Boilerplate only | Non-boilerplate |
| --- | --- | --- | --- | --- |
| 8-K | 223 of 1,698 (13%) | 0.50 | 0.31 | 0.74 |
| 10-Q | 2,135 of 5,800 (37%) | 0.77 | 0.76 | 0.77 |

The 8-K split is the useful part: where the word list and finbert disagree in
short filings, it is the boilerplate sentences (0.31 agreement), not a random
scatter. Legal text is full of positive-sounding words that finbert reads as
negative, which is the same effect [the boilerplate report](boilerplate.md)
measures from the other side.

## Tone by net lexicon terms

| Net terms | 8-K mean tone (n) | 10-Q mean tone (n) |
| --- | --- | --- |
| <= -2 | -0.42 (9) | -0.51 (296) |
| -1 | -0.14 (33) | -0.37 (650) |
| 0 | +0.00 (1,475) | -0.08 (3,665) |
| +1 | +0.08 (84) | +0.12 (741) |
| >= +2 | +0.01 (97) | +0.39 (448) |

The 8-K positive bucket looks flat only because 74 of its 97 sentences are
boilerplate (mean -0.01); the 23 clean ones average +0.07. In the 10-Q sample
the buckets are monotone, which is what a word list should look like when the
text is actual financial prose rather than cover pages and referrals.

## As a triage filter

If the lexicon were used to shortlist the most negative sentences, how much of
what finbert calls most negative would it catch? Bottom decile by finbert tone
as the reference set:

| Form | Lexicon flags | Precision | Recall | Base rate |
| --- | --- | --- | --- | --- |
| 8-K | 42 | 0.67 | 0.17 | 0.10 |
| 10-Q | 946 | 0.27 | 0.44 | 0.10 |

So the word list is a precise but narrow filter on short filings and a
moderate-lift, wider filter on long ones (2.7x the base rate). It is a
screening aid, not a replacement: half the 10-Q sentences finbert scores most
negative contain no lexicon term at all.

## Limits

- The lexicon is mine, written for this repo, and crude by construction: no
  negation ("no material loss" scores negative), no stemming beyond the forms
  listed, and phrases only where written.
- finbert is a three-class classifier; `pos - neg` discards the neutral class
  and does not calibrate against the lexicon's scale.
- 10-Q sentences are a 200-per-filing even sample, so the 10-Q numbers describe
  the sample, not full text.
- Filing-level correlations rest on 75 and 29 points.
- Nothing here is a return or direction claim: both scorers are descriptions of
  text.
