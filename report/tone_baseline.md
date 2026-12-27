# Does finbert beat a word list?

![buckets](figures/baseline_buckets.png)

A 258-term finance lexicon (`data/lexicon_finance.csv`, hand-written here, no
stemming) scored the same 7,498 cached sentences that finbert scored: 1,698 from
75 8-Ks and 5,800 from 29 10-Qs. Nothing was rescored. `python3 tone_baseline.py`
reproduces every number below and writes `data/baseline_sentences.csv`.

## Ranking filings: barely related

| Form | Filings | Sentences | Spearman, filing means | Spearman, sentences |
| --- | --- | --- | --- | --- |
| 8-K | 75 | 1,698 | +0.11 | +0.07 |
| 10-Q | 29 | 5,800 | +0.14 | +0.42 |

At filing level the two scorers order filings almost independently. With 75 and
29 points those correlations are noisy, so the honest reading is "no usable
agreement", not "no relationship". Sentence by sentence the 10-Q sample agrees
far better than the 8-K sample, which points at the text rather than the tool:
10-Q sentences are financial prose, 8-K sentences are often cover pages.

## Direction, when the lexicon fires

Raw sign agreement is meaningless here: the lexicon's own mean is +0.28 (8-K)
and +0.40 (10-Q), because most sentences match some positive term. Removing each
scorer's median first:

| Form | Sentences with a hit | Direction agreement | Boilerplate only | Non-boilerplate |
| --- | --- | --- | --- | --- |
| 8-K | 224 of 1,698 (13%) | 0.50 | 0.31 | 0.74 |
| 10-Q | 2,130 of 5,800 (37%) | 0.77 | 0.76 | 0.77 |

The 8-K split is the useful part: where the word list and finbert disagree in
short filings, it is the boilerplate sentences (0.31 agreement), not a random
scatter. Legal text carries positive-sounding words that finbert reads as
negative, the same effect [the boilerplate report](boilerplate.md) measures from
the other side.

## Tone by net lexicon terms

| Net terms | 8-K mean tone (n) | 10-Q mean tone (n) |
| --- | --- | --- |
| <= -2 | -0.42 (9) | -0.51 (297) |
| -1 | -0.14 (33) | -0.38 (648) |
| 0 | +0.00 (1,474) | -0.08 (3,670) |
| +1 | +0.09 (85) | +0.12 (742) |
| >= +2 | +0.01 (97) | +0.40 (443) |

The 8-K positive bucket looks flat only because 74 of its 97 sentences are
boilerplate (mean -0.01); the 23 clean ones average +0.07. In the 10-Q sample the
buckets are monotone, which is what a word list should look like on actual
financial prose.

## As a triage filter

If the lexicon were used to shortlist the most negative sentences, how much of
what finbert calls most negative would it catch? Reference set: the bottom
decile by finbert tone.

| Form | Lexicon flags | Precision | Recall | Base rate |
| --- | --- | --- | --- | --- |
| 8-K | 42 | 0.67 | 0.17 | 0.10 |
| 10-Q | 945 | 0.27 | 0.44 | 0.10 |

A precise but narrow filter on short filings, a wider moderate-lift filter on
long ones (2.7x the base rate). It is a screening aid, not a replacement: more
than half the 10-Q sentences finbert scores most negative contain no lexicon term.

## Adding negation does not close the gap

A second variant flips polarity when a negator (no, not, never, without, unable,
...) sits within three tokens before a term. It touches 53 of 7,498 sentences and
moves almost nothing:

| Form | Direction agreement | Triage recall | Filing rank correlation |
| --- | --- | --- | --- |
| 8-K, plain | 0.504 | 0.166 | +0.112 |
| 8-K, negation-aware | 0.509 | 0.178 | +0.149 |
| 10-Q, plain | 0.765 | 0.441 | +0.136 |
| 10-Q, negation-aware | 0.771 | 0.450 | +0.228 |

So negation is not what separates the two scorers. What does is the composition
of the text (boilerplate) and the fact that a word list has no notion of context:
"record revenue" and "record loss" share a word.

## Limits

- The lexicon is mine, written for this repo, and crude by construction: no
  stemming beyond the forms listed, phrases only where written, and the negation
  window is a toy next to a transformer's attention.
- finbert is a three-class classifier; `pos - neg` discards the neutral class and
  does not calibrate against the lexicon's scale.
- 10-Q sentences are a 200-per-filing even sample, so those numbers describe the
  sample, not full text.
- Filing-level correlations rest on 75 and 29 points.
- Nothing here is a return or direction claim: both scorers describe text.
