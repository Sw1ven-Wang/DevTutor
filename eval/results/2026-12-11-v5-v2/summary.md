# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 116 | 0.3836 | 0.4928 | 0.3663 | 0.3316 | 1435.2557 | 2126.8306 |
| lexical | compare_projects | 20 | 0.1917 | 0.1917 | 0.2803 | 0.1566 | 1502.0027 | 2191.4973 |
| lexical | explain_implementation | 24 | 0.2778 | 0.3750 | 0.3671 | 0.2464 | 1456.0070 | 2623.2349 |
| lexical | explain_project_architecture | 24 | 0.3542 | 0.5347 | 0.4060 | 0.3821 | 1341.5654 | 2001.2093 |
| lexical | locate_symbol | 24 | 0.6250 | 0.7500 | 0.4253 | 0.4984 | 1253.8713 | 1888.9120 |
| lexical | teach_concept | 24 | 0.4375 | 0.5625 | 0.3382 | 0.3455 | 1435.2557 | 1963.6666 |
| symbol | overall | 116 | 0.4698 | 0.5489 | 0.4452 | 0.3964 | 419.2097 | 616.8169 |
| symbol | compare_projects | 20 | 0.1250 | 0.1250 | 0.1180 | 0.0835 | 448.2825 | 587.6402 |
| symbol | explain_implementation | 24 | 0.5417 | 0.6736 | 0.5407 | 0.3812 | 390.5394 | 562.9455 |
| symbol | explain_project_architecture | 24 | 0.2708 | 0.3542 | 0.3117 | 0.2663 | 431.8864 | 690.4827 |
| symbol | locate_symbol | 24 | 0.7917 | 0.8750 | 0.7391 | 0.7643 | 375.8915 | 610.5389 |
| symbol | teach_concept | 24 | 0.5625 | 0.6458 | 0.4621 | 0.4347 | 397.8459 | 622.3945 |
| vector | overall | 116 | 0.5747 | 0.6710 | 0.4711 | 0.4481 | 1731.1394 | 2340.1712 |
| vector | compare_projects | 20 | 0.1333 | 0.2583 | 0.2298 | 0.1640 | 1963.6797 | 2488.3077 |
| vector | explain_implementation | 24 | 0.5486 | 0.6875 | 0.5274 | 0.4230 | 1678.9402 | 2044.4896 |
| vector | explain_project_architecture | 24 | 0.5556 | 0.6944 | 0.4274 | 0.4446 | 1445.5580 | 2361.2234 |
| vector | locate_symbol | 24 | 0.8333 | 0.8333 | 0.5931 | 0.6481 | 1903.5026 | 2351.2823 |
| vector | teach_concept | 24 | 0.7292 | 0.8125 | 0.5376 | 0.5136 | 1703.2610 | 2055.8996 |
| product_offline | overall | 116 | 0.4626 | 0.4626 | 0.4296 | 0.3992 | 2456.6956 | 4724.1563 |
| product_offline | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 4379.9603 | 5238.0235 |
| product_offline | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 2397.3130 | 2864.9304 |
| product_offline | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 2467.1292 | 3008.3968 |
| product_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 2031.8010 | 2537.2393 |
| product_offline | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 2436.6100 | 3440.2600 |
| hybrid_rrf_offline | overall | 116 | 0.5287 | 0.5287 | 0.4698 | 0.4276 | 2359.5650 | 4372.8461 |
| hybrid_rrf_offline | compare_projects | 20 | 0.1250 | 0.1250 | 0.1417 | 0.0989 | 3782.2722 | 5311.8915 |
| hybrid_rrf_offline | explain_implementation | 24 | 0.5347 | 0.5347 | 0.5417 | 0.3857 | 2376.4022 | 2954.1957 |
| hybrid_rrf_offline | explain_project_architecture | 24 | 0.3125 | 0.3125 | 0.3056 | 0.2729 | 2269.7400 | 3054.4874 |
| hybrid_rrf_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.8576 | 0.8939 | 2011.0396 | 2846.7007 |
| hybrid_rrf_offline | teach_concept | 24 | 0.6042 | 0.6042 | 0.4479 | 0.4319 | 2312.8316 | 3329.9762 |
| hybrid_rrf | overall | 116 | 0.5733 | 0.5733 | 0.5338 | 0.4851 | 3733.5614 | 5678.3882 |
| hybrid_rrf | compare_projects | 20 | 0.2250 | 0.2250 | 0.2333 | 0.1942 | 4848.2554 | 6198.7811 |
| hybrid_rrf | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 3312.7832 | 5163.1149 |
| hybrid_rrf | explain_project_architecture | 24 | 0.4444 | 0.4444 | 0.3472 | 0.3446 | 3386.1025 | 5133.0801 |
| hybrid_rrf | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 3534.0904 | 4992.5384 |
| hybrid_rrf | teach_concept | 24 | 0.6458 | 0.6458 | 0.5451 | 0.5033 | 3346.1957 | 5270.5307 |
| hybrid_rerank | overall | 116 | 0.5819 | 0.5819 | 0.5618 | 0.4955 | 4229.3957 | 6689.8536 |
| hybrid_rerank | compare_projects | 20 | 0.2167 | 0.2167 | 0.2458 | 0.1850 | 6286.9487 | 7524.3562 |
| hybrid_rerank | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 2962.3016 | 3251.9852 |
| hybrid_rerank | explain_project_architecture | 24 | 0.5556 | 0.5556 | 0.4444 | 0.4176 | 4697.1788 | 5255.2062 |
| hybrid_rerank | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 2777.7103 | 3035.9492 |
| hybrid_rerank | teach_concept | 24 | 0.5833 | 0.5833 | 0.5729 | 0.4882 | 4568.4863 | 5611.2261 |

## Citations

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 1226 | 0 | 52 | 213 | 1.0000 | 0.9593 | 0.0000 |
| wrong_file | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 161 | 0 | 52 | 213 | 1.0000 | 0.7559 | 0.0000 |
| different_commit | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |

| Stage | Citations | Errors | Citation error rate | Questions with citations |
| --- | --- | --- | --- | --- |
| before | 123 | 11 | 0.0894 | 82 |
| after | 113 | 7 | 0.0619 | 73 |

Live model `gpt-6.1-terra`. The 12-question dev dry run recorded 89153 input and 4315 output tokens.

Projected round cost including prior reserves was $1.328736. The configured hard reservation cap was $2.00.

The scored attempt recorded 411 paid test calls, 740242 input tokens (including 0 cached) and 40241 output tokens, priced at $0.941447. Graded questions 92, failed questions 0, direct LOCATE questions excluded 24.
