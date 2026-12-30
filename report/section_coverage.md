# Section coverage across the cached 10-Qs

Reproducible inventory of which filings have a section split we can defend:
`python3 audit_coverage.py` writes [the CSV](../data/tenq/section_coverage.csv)
for all 29 cached 10-Qs (10 issuers). It recomputes the verified issuer audits
rather than copying their numbers, and it reports **no** section tone for any
issuer whose anchors have not been reviewed.

| Issuer | Filings | Coverage | Reason |
| --- | --- | --- | --- |
| META | 3 | verified | body anchors reviewed, 27 MD&A / 84 risk fragments per filing |
| TSLA | 3 | verified, no risk fragments | anchors reviewed; the risk item is a heading plus a referral to the 10-K |
| AMZN | 3 | unverified | headings split by non-breaking-space entities; no body anchor without normalization |
| BA | 3 | unverified | same entity-spaced layout |
| XOM | 2 | unverified | one of the four headings carries the contents prefix, the others do not |
| AAPL | 3 | unverified | headings appear, but never with the contents prefix, so no unambiguous body start |
| JPM | 3 | unverified | same, no contents-prefixed heading |
| MSFT | 3 | unverified | same |
| NVDA | 3 | unverified | same |
| JNJ | 3 | unverified | heading wording differs from the generic text at every occurrence |

## What the two verified profiles show

- [Meta](meta_sections.md): risk factors score below management discussion in
  each of the three filings, roughly −0.26 to −0.38 against −0.04 to +0.24.
- [Tesla](tesla_sections.md): the risk item holds no sampled fragment at all
  (heading plus referral to the 10-K), and management discussion runs +0.23 to +0.44.

## What this inventory does not support

- No pooled section tone across issuers. Four distinct layout failures are
  visible in the eight unverified issuers, and each would need its own anchor
  review before a span could be attributed; normalizing entities recovers some
  headings but shifts offsets, so it is used here only to explain a miss, never
  to cut a span.
- No statement that unverified filings are neutral or that their legal text is
  small. A filing without a verified anchor contributes no section evidence;
  absence of measurement is not a measurement of absence.
- Nothing predictive. Tone scores, not returns.

Verified: 2 of 10 issuers (META, TSLA). The other eight are listed above with
the reason each one fails, and carry no section tone.

## Why the line stops here

The portfolio question this line serves is whether filing text carries
measurable tone structure. Two reviewed issuers answer it in opposite
directions, and that difference is the finding: section definitions are
issuer-specific, so adding more issuers at this level of care means one anchor
review per issuer, not more cached files. Widening the count would add rows to
this table without adding evidence, so the section work closes here unless a
specific issuer becomes load-bearing for a decision.

Limits carried from the pilot: 200 evenly-sampled sentences per filing (not
full text), FinBERT tone only, three filings per issuer, and anchor sets
hand-written for META and TSLA only.
