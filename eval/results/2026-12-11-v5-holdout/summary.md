# Public-source benchmark results

## Retrieval

Dataset SHA-256 `7c8323b104b258c95d7c068f7e0ce9f446b0b839399e5d938880a490656678aa`

Split `test`, 50 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 50 | 0.3817 | 0.5133 | 0.2999 | 0.3007 | 1655.9778 | 2531.6843 |
| lexical | compare_projects | 10 | 0.2500 | 0.4000 | 0.2533 | 0.2429 | 2431.6922 | 3015.4903 |
| lexical | explain_implementation | 10 | 0.2250 | 0.5167 | 0.3084 | 0.3122 | 1579.2747 | 2095.6892 |
| lexical | explain_project_architecture | 10 | 0.2333 | 0.3000 | 0.4780 | 0.2992 | 1627.7593 | 2094.0061 |
| lexical | locate_symbol | 10 | 0.7000 | 0.8000 | 0.2598 | 0.3826 | 1634.3645 | 1927.2332 |
| lexical | teach_concept | 10 | 0.5000 | 0.5500 | 0.1998 | 0.2667 | 1418.5731 | 1696.4450 |
| symbol | overall | 50 | 0.4367 | 0.4600 | 0.5930 | 0.4549 | 335.2673 | 586.3515 |
| symbol | compare_projects | 10 | 0.3000 | 0.3333 | 0.5611 | 0.3594 | 415.2805 | 594.9510 |
| symbol | explain_implementation | 10 | 0.4000 | 0.4000 | 0.8000 | 0.4451 | 354.2286 | 487.8141 |
| symbol | explain_project_architecture | 10 | 0.0833 | 0.1667 | 0.2310 | 0.1454 | 368.7099 | 479.3696 |
| symbol | locate_symbol | 10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 363.0557 | 610.4211 |
| symbol | teach_concept | 10 | 0.4000 | 0.4000 | 0.3727 | 0.3244 | 303.1518 | 361.2133 |
| vector | overall | 50 | 0.3750 | 0.4567 | 0.3846 | 0.3449 | 1838.8537 | 2731.1908 |
| vector | compare_projects | 10 | 0.2500 | 0.3333 | 0.2316 | 0.2168 | 2470.8523 | 2972.2638 |
| vector | explain_implementation | 10 | 0.3250 | 0.5167 | 0.4802 | 0.3688 | 1660.3259 | 2139.0241 |
| vector | explain_project_architecture | 10 | 0.3500 | 0.4833 | 0.4181 | 0.3629 | 1780.7997 | 2348.7486 |
| vector | locate_symbol | 10 | 0.4000 | 0.4000 | 0.2967 | 0.3018 | 1581.0901 | 2492.4569 |
| vector | teach_concept | 10 | 0.5500 | 0.5500 | 0.4965 | 0.4744 | 1645.9127 | 1976.6537 |
| product_offline | overall | 50 | 0.4633 | 0.4633 | 0.4550 | 0.4120 | 4436.5424 | 8274.2566 |
| product_offline | compare_projects | 10 | 0.1500 | 0.1500 | 0.1083 | 0.0957 | 7659.4967 | 8828.8146 |
| product_offline | explain_implementation | 10 | 0.2333 | 0.2333 | 0.3333 | 0.2070 | 3720.8754 | 5467.4965 |
| product_offline | explain_project_architecture | 10 | 0.1833 | 0.1833 | 0.3500 | 0.2144 | 4582.3996 | 5673.0399 |
| product_offline | locate_symbol | 10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 3490.7700 | 4584.8010 |
| product_offline | teach_concept | 10 | 0.7500 | 0.7500 | 0.4833 | 0.5430 | 3757.2925 | 5766.0363 |
| hybrid_rrf_offline | overall | 50 | 0.5017 | 0.5017 | 0.5400 | 0.4623 | 4301.7759 | 7525.5120 |
| hybrid_rrf_offline | compare_projects | 10 | 0.3500 | 0.3500 | 0.5250 | 0.3594 | 7244.5293 | 8674.5553 |
| hybrid_rrf_offline | explain_implementation | 10 | 0.3583 | 0.3583 | 0.5833 | 0.3816 | 3758.9793 | 4608.7563 |
| hybrid_rrf_offline | explain_project_architecture | 10 | 0.2000 | 0.2000 | 0.2583 | 0.1805 | 3985.4261 | 5849.2918 |
| hybrid_rrf_offline | locate_symbol | 10 | 0.9000 | 0.9000 | 0.8000 | 0.8262 | 3258.9301 | 4251.4295 |
| hybrid_rrf_offline | teach_concept | 10 | 0.7000 | 0.7000 | 0.5333 | 0.5639 | 4453.3733 | 5437.1725 |
| hybrid_rrf | overall | 50 | 0.4683 | 0.4683 | 0.4883 | 0.4332 | 5770.1035 | 13648.3592 |
| hybrid_rrf | compare_projects | 10 | 0.1500 | 0.1500 | 0.1833 | 0.1307 | 12243.5315 | 14252.7270 |
| hybrid_rrf | explain_implementation | 10 | 0.3250 | 0.3250 | 0.4333 | 0.2907 | 4597.8717 | 5931.3686 |
| hybrid_rrf | explain_project_architecture | 10 | 0.3167 | 0.3167 | 0.3917 | 0.2877 | 4996.2315 | 5916.2541 |
| hybrid_rrf | locate_symbol | 10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 7125.6486 | 9019.0745 |
| hybrid_rrf | teach_concept | 10 | 0.5500 | 0.5500 | 0.4333 | 0.4568 | 4823.1600 | 6549.7628 |
| hybrid_rerank | overall | 50 | 0.4950 | 0.4950 | 0.5633 | 0.4758 | 5879.4266 | 11194.4702 |
| hybrid_rerank | compare_projects | 10 | 0.2000 | 0.2000 | 0.3000 | 0.2000 | 10912.5874 | 11790.5489 |
| hybrid_rerank | explain_implementation | 10 | 0.3250 | 0.3250 | 0.4333 | 0.2907 | 4875.6760 | 5917.4499 |
| hybrid_rerank | explain_project_architecture | 10 | 0.4000 | 0.4000 | 0.5833 | 0.4008 | 7197.8651 | 7927.8948 |
| hybrid_rerank | locate_symbol | 10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 4229.0051 | 5413.6602 |
| hybrid_rerank | teach_concept | 10 | 0.5500 | 0.5500 | 0.5000 | 0.4875 | 6930.1390 | 7878.5591 |

## Citations

Dataset SHA-256 `7c8323b104b258c95d7c068f7e0ce9f446b0b839399e5d938880a490656678aa`

Split `test`, 50 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 564 | 2 | 5 | 93 | 0.9965 | 0.9912 | 0.0211 |
| wrong_file | 95 | 2 | 0 | 93 | 0.9794 | 1.0000 | 0.0211 |
| shifted_range | 95 | 2 | 0 | 93 | 0.9794 | 1.0000 | 0.0211 |
| out_of_range | 95 | 2 | 0 | 93 | 0.9794 | 1.0000 | 0.0211 |
| absent_quote | 95 | 2 | 0 | 93 | 0.9794 | 1.0000 | 0.0211 |
| unrelated_lines | 89 | 2 | 5 | 93 | 0.9780 | 0.9468 | 0.0211 |
| different_commit | 95 | 2 | 0 | 93 | 0.9794 | 1.0000 | 0.0211 |

| Stage | Citations | Errors | Citation error rate | Questions with citations |
| --- | --- | --- | --- | --- |
| before | 75 | 3 | 0.0400 | 40 |
| after | 67 | 1 | 0.0149 | 37 |

Live model `gpt-6.1-terra`. The 12-question dev dry run recorded 89153 input and 4315 output tokens.

Projected round cost including prior reserves was $1.328736. The configured hard reservation cap was $2.00.

The scored attempt recorded 239 paid test calls, 401393 input tokens (including 0 cached) and 23058 output tokens, priced at $0.516683. Graded questions 40, failed questions 0, direct LOCATE questions excluded 10.
