# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 116 | 0.3836 | 0.4928 | 0.3663 | 0.3316 | 3034.8878 | 4219.9966 |
| lexical | compare_projects | 20 | 0.1917 | 0.1917 | 0.2803 | 0.1566 | 1467.9041 | 4396.3604 |
| lexical | explain_implementation | 24 | 0.2778 | 0.3750 | 0.3671 | 0.2464 | 1470.6797 | 3888.4355 |
| lexical | explain_project_architecture | 24 | 0.3542 | 0.5347 | 0.4060 | 0.3821 | 2417.8491 | 3864.6290 |
| lexical | locate_symbol | 24 | 0.6250 | 0.7500 | 0.4253 | 0.4984 | 3473.7406 | 4254.8145 |
| lexical | teach_concept | 24 | 0.4375 | 0.5625 | 0.3382 | 0.3455 | 3529.6179 | 4200.2023 |
| symbol | overall | 116 | 0.4698 | 0.5489 | 0.4452 | 0.3964 | 276.5727 | 460.6238 |
| symbol | compare_projects | 20 | 0.1250 | 0.1250 | 0.1180 | 0.0835 | 268.7645 | 346.5564 |
| symbol | explain_implementation | 24 | 0.5417 | 0.6736 | 0.5407 | 0.3812 | 263.4134 | 312.7450 |
| symbol | explain_project_architecture | 24 | 0.2708 | 0.3542 | 0.3117 | 0.2663 | 267.6486 | 514.3518 |
| symbol | locate_symbol | 24 | 0.7917 | 0.8750 | 0.7391 | 0.7643 | 305.9129 | 368.6211 |
| symbol | teach_concept | 24 | 0.5625 | 0.6458 | 0.4621 | 0.4347 | 308.7360 | 535.6427 |
| vector | overall | 116 | 0.5747 | 0.6710 | 0.4711 | 0.4481 | 1189.0784 | 1718.5987 |
| vector | compare_projects | 20 | 0.1333 | 0.2583 | 0.2298 | 0.1640 | 1249.2496 | 1777.8228 |
| vector | explain_implementation | 24 | 0.5486 | 0.6875 | 0.5274 | 0.4230 | 1231.3954 | 1666.6377 |
| vector | explain_project_architecture | 24 | 0.5556 | 0.6944 | 0.4274 | 0.4446 | 1142.5078 | 1983.0617 |
| vector | locate_symbol | 24 | 0.8333 | 0.8333 | 0.5931 | 0.6481 | 1097.9194 | 1486.5317 |
| vector | teach_concept | 24 | 0.7292 | 0.8125 | 0.5376 | 0.5136 | 1183.6709 | 1319.4764 |
| product_offline | overall | 116 | 0.4626 | 0.4626 | 0.4296 | 0.3992 | 2264.9722 | 3412.6894 |
| product_offline | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 3241.2662 | 4198.3180 |
| product_offline | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 1837.1208 | 3000.0582 |
| product_offline | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 2323.3441 | 2856.7094 |
| product_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 1884.8856 | 2567.6274 |
| product_offline | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 2063.5173 | 2875.7855 |
| hybrid_rrf_offline | overall | 116 | 0.5287 | 0.5287 | 0.4698 | 0.4276 | 1989.1801 | 4022.0984 |
| hybrid_rrf_offline | compare_projects | 20 | 0.1250 | 0.1250 | 0.1417 | 0.0989 | 3862.1756 | 4787.9155 |
| hybrid_rrf_offline | explain_implementation | 24 | 0.5347 | 0.5347 | 0.5417 | 0.3857 | 1972.9989 | 2916.2537 |
| hybrid_rrf_offline | explain_project_architecture | 24 | 0.3125 | 0.3125 | 0.3056 | 0.2729 | 1933.9966 | 2425.9680 |
| hybrid_rrf_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.8576 | 0.8939 | 1849.6274 | 2212.2552 |
| hybrid_rrf_offline | teach_concept | 24 | 0.6042 | 0.6042 | 0.4479 | 0.4319 | 1932.2120 | 3067.4833 |
| hybrid_rrf | overall | 116 | 0.5733 | 0.5733 | 0.5338 | 0.4851 | 4063.6258 | 6342.3549 |
| hybrid_rrf | compare_projects | 20 | 0.2250 | 0.2250 | 0.2333 | 0.1942 | 5549.6121 | 8417.4120 |
| hybrid_rrf | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 3729.3861 | 5274.4827 |
| hybrid_rrf | explain_project_architecture | 24 | 0.4444 | 0.4444 | 0.3472 | 0.3446 | 4362.9694 | 6082.7859 |
| hybrid_rrf | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 3094.8871 | 5066.4211 |
| hybrid_rrf | teach_concept | 24 | 0.6458 | 0.6458 | 0.5451 | 0.5033 | 3863.3259 | 5824.8971 |
| hybrid_rerank | overall | 116 | 0.5819 | 0.5819 | 0.5618 | 0.4955 | 5358.5245 | 10173.0050 |
| hybrid_rerank | compare_projects | 20 | 0.2167 | 0.2167 | 0.2458 | 0.1850 | 9142.3084 | 11000.9785 |
| hybrid_rerank | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 3683.9884 | 5437.6606 |
| hybrid_rerank | explain_project_architecture | 24 | 0.5556 | 0.5556 | 0.4444 | 0.4176 | 5970.1900 | 9909.7543 |
| hybrid_rerank | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 3154.2019 | 3987.8581 |
| hybrid_rerank | teach_concept | 24 | 0.5833 | 0.5833 | 0.5729 | 0.4882 | 5856.9851 | 9613.4762 |
