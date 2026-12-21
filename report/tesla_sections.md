# Tesla 10-Qs: when risk-factor tone is missing

The three Tesla filings do not replicate the [Meta section comparison](meta_sections.md).
Each has a short Risk Factors item that refers readers to the 2025 annual report.
In the cached filing, the only eligible fragment touching that item also contains
its heading, so it crosses the boundary. This holds even without the 200-fragment
cap. There are no scored risk-factor fragments assigned to the section, so the
risk-factor mean stays blank, not zero. The referenced 10-K was not scored here.

| Filing date | MD&A fragments | Mean MD&A tone | Risk-factor fragments | Mean risk-factor tone |
| --- | ---: | ---: | ---: | ---: |
| 2026-04-23 | 48 | +0.2349 | 0 | Missing |
| 2026-07-23 | 60 | +0.3357 | 0 | Missing |
| 2026-10-22 | 56 | +0.4423 | 0 | Missing |

Meta had 84 sampled risk-factor fragments in each of its three filings. A section
with no usable fragments must not be treated as neutral or pooled as if its coverage
were the same. Tesla's MD&A scores describe the observed text; they do not establish
a trend beyond these three filings or predict anything.

Regenerate with `python audit_10q_sections.py --ticker TSLA`. The script checks
issuer-specific body anchors and exact alignment with the existing scores. The
[CSV](../data/tenq/tesla_section_audit.csv) accounts for all 600 previously
scored fragments, including three boundary overlaps overall. There was no new
inference or independent sampling within each section.
