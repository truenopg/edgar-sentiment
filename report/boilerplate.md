# Boilerplate vs news tone

50 filings. Boilerplate share of sentences: 33% on average.

Biggest shifts when boilerplate is removed:
- JNJ 000020040626000163: all -0.0606 -> news-only -0.0864 (boilerplate 28%)
- AMZN 000101872426000036: all 0.0447 -> news-only 0.068 (boilerplate 18%)
- JPM 000162828026065616: all -0.0184 -> news-only -0.0066 (boilerplate 59%)
- XOM 000211543626000013: all -0.0266 -> news-only -0.0378 (boilerplate 36%)
- JNJ 000020040626000155: all 0.0596 -> news-only 0.05 (boilerplate 71%)
- JPM 000162828026065582: all -0.0398 -> news-only -0.0493 (boilerplate 50%)
- NVDA 000104581026000078: all -0.0184 -> news-only -0.0096 (boilerplate 18%)
- META 000119312526438017: all 0.01 -> news-only 0.0183 (boilerplate 15%)

Limits: keyword patterns miss boilerplate phrased differently and can catch a real sentence that mentions risk factors. Scores are finbert's, tone only - no claim this predicts anything.