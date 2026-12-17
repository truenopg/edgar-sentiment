# Meta 10-Qs: management discussion vs risk factors

For each of three Meta filings, FinBERT scored the risk factors more negatively
than management's discussion and analysis (MD&A). The keyword filter marked
only 10 of the 252 sampled risk-factor fragments. In this example, dropping
keyword-flagged boilerplate is not equivalent to separating sections.

![Meta 10-Q section scores](figures/meta_section_audit.png)

| Filing date | MD&A (27 fragments) | Risk factors (84 fragments) | Other sections (87–89 fragments) |
| --- | ---: | ---: | ---: |
| 2026-04-30 | -0.0416 | -0.3335 | -0.1602 |
| 2026-07-30 | +0.2411 | -0.2613 | -0.1038 |
| 2026-10-22 | +0.0550 | -0.3780 | -0.1404 |

The score is the mean of `P(positive) - P(negative)`, without removing any
keyword-flagged rows. Section membership comes from body headings checked in
each cached filing. The script checks the order and uniqueness of those
headings, reconstructs the original whole-document sample, and matches all
600 scored fragments exactly before assigning a section. Three fragments
cross a boundary and are kept separate in the CSV. The audit uses the
existing rounded FinBERT scores, with no new model inference.

- Run `python audit_10q_sections.py` to regenerate the
  [CSV](../data/tenq/meta_section_audit.csv).
- Run `python -m unittest discover -s tests` to check the section and sample logic.
- Run `python figures_meta_sections.py` with Matplotlib to regenerate the figure.

The headings are specific to this Meta layout. Other issuers can have missing,
repeated, or differently formatted headings. The counts here come from an
existing 200-fragment sample per filing, not an independent sample from each
section or a full-text score. This checks three filings from one company. It
does not establish what drives tone in all 10-Qs or test any return signal.
