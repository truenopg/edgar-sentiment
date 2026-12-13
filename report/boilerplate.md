# Boilerplate vs news tone

75 filings. Boilerplate share of sentences: 40% on average.

Biggest shifts when boilerplate is removed:
- V 000140316126000143: all 0.1271 -> news-only 0.1618 (boilerplate 18%)
- AMZN 000101872426000036: all 0.0447 -> news-only 0.0728 (boilerplate 23%)
- JNJ 000020040626000163: all -0.0606 -> news-only -0.0864 (boilerplate 28%)
- JPM 000162828026065582: all -0.0398 -> news-only -0.0655 (boilerplate 64%)
- XOM 000211543626000013: all -0.0266 -> news-only -0.0493 (boilerplate 55%)
- HD 000035495026000148: all 0.0206 -> news-only 0.0421 (boilerplate 29%)
- V 000140316126000121: all -0.0618 -> news-only -0.0739 (boilerplate 22%)
- MSFT 000119312526448357: all -0.0242 -> news-only -0.0361 (boilerplate 36%)

Limits: keyword patterns miss boilerplate phrased differently and can catch a real sentence that mentions risk factors. Scores are finbert's, tone only - no claim this predicts anything.