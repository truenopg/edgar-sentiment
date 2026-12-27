import csv

from tone_baseline import (LEXICON, PATTERNS, TERMS, load_sentences, ranks, score_sentence,
                           spearman, summarise, triage)


def test_lexicon_categories_are_disjoint_and_populated():
    assert set(TERMS) == {"negative", "positive", "uncertainty", "litigious"}
    for category, items in TERMS.items():
        assert items, category
    seen = {}
    for row in csv.DictReader(LEXICON.open()):
        assert row["term"] not in seen, row["term"]
        seen[row["term"]] = row["category"]


def test_score_sentence_direction():
    assert score_sentence("we recorded a net loss for the quarter", PATTERNS)["net_terms"] < 0
    assert score_sentence("record revenue growth and strong demand", PATTERNS)["net_terms"] > 0
    assert score_sentence("the company filed the exhibit", PATTERNS)["net_terms"] == 0


def test_phrase_counts_once():
    hit = score_sentence("margin compression continued", PATTERNS)
    assert hit["n_negative"] == 1 and hit["net_terms"] == -1


def test_ranks_and_spearman():
    assert ranks([10, 20, 30]) == [1.0, 2.0, 3.0]
    assert ranks([5, 5, 9]) == [1.5, 1.5, 3.0]
    assert abs(spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1.0) < 1e-9
    assert abs(spearman([1, 2, 3, 4], [40, 30, 20, 10]) + 1.0) < 1e-9


def test_triage_on_synthetic_rows():
    rows = [{"sid": f"s{i}", "finbert": -1.0 if i < 2 else 1.0,
             "net_terms": -1 if i < 2 else 0} for i in range(10)]
    result = triage(rows, share=0.2)
    assert result["flagged"] == 2 and result["hits"] == 2
    assert result["precision"] == 1.0 and result["recall"] == 1.0


def test_summary_covers_both_forms():
    rows = load_sentences()
    eight = summarise([r for r in rows if r["form"] == "8-K"])
    tenq = summarise([r for r in rows if r["form"] == "10-Q"])
    assert (eight["filings"], eight["sentences"]) == (75, 1698)
    assert (tenq["filings"], tenq["sentences"]) == (29, 5800)
    # Monotone buckets in the 10-Q sample are the finding; guard against drift.
    tones = [b[2] for b in tenq["buckets"]]
    assert tones == sorted(tones)
    assert eight["triage"]["precision"] > eight["triage"]["base_rate"]


def test_negation_flips_polarity():
    plain = score_sentence("no material loss was recorded")
    negated = score_sentence("no material loss was recorded", negation=True)
    assert plain["net_terms"] < 0 and negated["net_terms"] > plain["net_terms"]
    assert negated["flipped"] >= 1
    assert score_sentence("loss was recorded", negation=True)["flipped"] == 0


def test_negation_variant_barely_moves_the_aggregate():
    rows = load_sentences()
    plain = summarise([r for r in rows if r["form"] == "10-Q"], "lexicon")
    negated = summarise([r for r in rows if r["form"] == "10-Q"], "lexicon_neg")
    assert negated["centred"]["rate"] > plain["centred"]["rate"]
    assert negated["centred"]["rate"] - plain["centred"]["rate"] < 0.05
