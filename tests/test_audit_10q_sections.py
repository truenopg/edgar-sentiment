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
