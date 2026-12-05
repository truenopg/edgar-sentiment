# Boilerplate vs news tone

50 filings. Boilerplate share of sentences: 44% on average.

Biggest shifts when boilerplate is removed:
- AMZN 000101872426000036: all 0.0447 -> news-only 0.0728 (boilerplate 23%)
- JNJ 000020040626000163: all -0.0606 -> news-only -0.0864 (boilerplate 28%)
- JPM 000162828026065582: all -0.0398 -> news-only -0.0655 (boilerplate 64%)
- XOM 000211543626000013: all -0.0266 -> news-only -0.0493 (boilerplate 55%)
- MSFT 000119312526448357: all -0.0242 -> news-only -0.0361 (boilerplate 36%)
- BA 000162828026058481: all 0.0526 -> news-only 0.0643 (boilerplate 20%)
- JPM 000162828026065616: all -0.0184 -> news-only -0.0071 (boilerplate 73%)
- META 000119312526450074: all 0.0411 -> news-only 0.0522 (boilerplate 28%)

Limits: keyword patterns miss boilerplate phrased differently and can catch a real sentence that mentions risk factors. Scores are finbert's, tone only - no claim this predicts anything.