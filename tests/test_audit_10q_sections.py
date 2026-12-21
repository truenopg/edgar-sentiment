import unittest

from audit_10q_sections import audit, bucket, section_ranges

BODY = "Table of Contents Item 2. Management's Discussion and Analysis of Financial Condition and Results of Operations BODY A " \
       "Table of Contents Item 3. Quantitative and Qualitative Disclosures About Market Risk MARKET " \
       "Table of Contents Item 1A. Risk Factors BODY B " \
       "Table of Contents Item 2. Unregistered Sales of Equity Securities and Use of Proceeds"


class SectionAuditTest(unittest.TestCase):
    def test_toc_entry_does_not_replace_body(self):
        text = 'Item 1A. Risk Factors 27 ' + BODY
        ranges = section_ranges(text)
        for label, sample in [("mda", "BODY A"), ("risk_factors", "BODY B")]:
            left = text.index(sample)
            self.assertEqual(bucket((left, left + len(sample)), ranges), label)
        self.assertEqual(bucket((0, 24), ranges), "other")
        self.assertEqual(bucket((ranges["mda"][0] - 1, ranges["mda"][0] + 1), ranges), "boundary_overlap")

    def test_ambiguous_or_missing_heading_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "found 2"):
            section_ranges(BODY + " Table of Contents Item 1A. Risk Factors")
        with self.assertRaisesRegex(ValueError, "found 0"):
            section_ranges(BODY.replace("Item 1A. Risk Factors", "no heading"))

    def test_all_cached_rows_align_and_are_accounted_for(self):
        totals = {}
        rows = audit()
        for row in rows:
            key = row["accession"]
            totals[key] = totals.get(key, 0) + row["n"]
        self.assertEqual(list(totals.values()), [200, 200, 200])
        self.assertEqual({r["section"] for r in rows}, {"mda", "risk_factors", "other", "boundary_overlap"})

    def test_tesla_requires_body_context_not_toc_or_inline_reference(self):
        from audit_10q_sections import TENQ

        path = sorted(TENQ.glob("TSLA*.txt"))[0]
        text = path.read_text()
        ranges = section_ranges(text, "TSLA")
        start, end = ranges["risk_factors"]
        self.assertTrue(text[start:end].lstrip().startswith("Our operations"))
        without_body_anchor = text.replace("FACTORS Our operations", "FACTORS Changed wording")
        with self.assertRaisesRegex(ValueError, "risk_factors, found 0"):
            section_ranges(without_body_anchor, "TSLA")
        duplicated = text + " " + text[start - len("ITEM 1A. RISK FACTORS"):end]
        with self.assertRaisesRegex(ValueError, "risk_factors, found 2"):
            section_ranges(duplicated, "TSLA")

    def test_tesla_empty_risk_strata_stay_blank(self):
        totals = {}
        rows = audit("TSLA")
        for row in rows:
            key = row["accession"]
            totals[key] = totals.get(key, 0) + row["n"]
            if row["section"] == "risk_factors":
                self.assertEqual((row["n"], row["mean_tone"]), (0, ""))
        self.assertEqual(list(totals.values()), [200, 200, 200])
