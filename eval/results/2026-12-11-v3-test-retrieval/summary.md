# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 116 | 0.3836 | 0.4928 | 0.3663 | 0.3316 | 843.6681 | 1098.4849 |
| lexical | compare_projects | 20 | 0.1917 | 0.1917 | 0.2803 | 0.1566 | 1054.6777 | 1358.3117 |
| lexical | explain_implementation | 24 | 0.2778 | 0.3750 | 0.3671 | 0.2464 | 827.6665 | 906.8898 |
| lexical | explain_project_architecture | 24 | 0.3542 | 0.5347 | 0.4060 | 0.3821 | 836.6616 | 975.8322 |
| lexical | locate_symbol | 24 | 0.6250 | 0.7500 | 0.4253 | 0.4984 | 814.3294 | 918.6813 |
| lexical | teach_concept | 24 | 0.4375 | 0.5625 | 0.3382 | 0.3455 | 839.6246 | 897.4925 |
| symbol | overall | 116 | 0.4698 | 0.5489 | 0.4452 | 0.3964 | 225.3527 | 264.0022 |
| symbol | compare_projects | 20 | 0.1250 | 0.1250 | 0.1180 | 0.0835 | 227.3056 | 238.1597 |
| symbol | explain_implementation | 24 | 0.5417 | 0.6736 | 0.5407 | 0.3812 | 225.8533 | 245.0401 |
| symbol | explain_project_architecture | 24 | 0.2708 | 0.3542 | 0.3117 | 0.2663 | 224.2727 | 251.0784 |
| symbol | locate_symbol | 24 | 0.7917 | 0.8750 | 0.7391 | 0.7643 | 224.1631 | 277.3269 |
| symbol | teach_concept | 24 | 0.5625 | 0.6458 | 0.4621 | 0.4347 | 223.9136 | 267.4317 |
| vector | overall | 116 | 0.5747 | 0.6710 | 0.4711 | 0.4481 | 991.8521 | 1333.3536 |
| vector | compare_projects | 20 | 0.1333 | 0.2583 | 0.2298 | 0.1640 | 1164.5891 | 1370.2038 |
| vector | explain_implementation | 24 | 0.5486 | 0.6875 | 0.5274 | 0.4230 | 892.0132 | 1186.3436 |
| vector | explain_project_architecture | 24 | 0.5556 | 0.6944 | 0.4274 | 0.4446 | 971.1378 | 1245.6644 |
| vector | locate_symbol | 24 | 0.8333 | 0.8333 | 0.5931 | 0.6481 | 945.1809 | 1331.5441 |
| vector | teach_concept | 24 | 0.7292 | 0.8125 | 0.5376 | 0.5136 | 1020.5433 | 1445.0007 |
| product_offline | overall | 116 | 0.4626 | 0.4626 | 0.4296 | 0.3992 | 1753.1452 | 2882.3857 |
| product_offline | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 2627.5397 | 3334.7815 |
| product_offline | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 1685.3428 | 2073.7077 |
| product_offline | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 1713.5796 | 1933.5444 |
| product_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 1471.1682 | 2122.0653 |
| product_offline | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 1782.5505 | 1983.9369 |
| hybrid_rrf_offline | overall | 116 | 0.5316 | 0.5316 | 0.4691 | 0.4275 | 1750.2595 | 3003.1821 |
| hybrid_rrf_offline | compare_projects | 20 | 0.1417 | 0.1417 | 0.1375 | 0.0982 | 2688.0043 | 3352.5689 |
| hybrid_rrf_offline | explain_implementation | 24 | 0.5347 | 0.5347 | 0.5417 | 0.3857 | 1700.4120 | 1920.1899 |
| hybrid_rrf_offline | explain_project_architecture | 24 | 0.3125 | 0.3125 | 0.3056 | 0.2729 | 1710.5296 | 2399.5064 |
| hybrid_rrf_offline | locate_symbol | 24 | 1.0000 | 1.0000 | 0.8576 | 0.8939 | 1493.9302 | 1919.6759 |
| hybrid_rrf_offline | teach_concept | 24 | 0.6042 | 0.6042 | 0.4479 | 0.4319 | 1784.3689 | 2083.4973 |
| hybrid_rrf | overall | 116 | 0.5575 | 0.5575 | 0.5295 | 0.4741 | 3189.4442 | 5814.5241 |
| hybrid_rrf | compare_projects | 20 | 0.1333 | 0.1333 | 0.2083 | 0.1302 | 4991.3157 | 6226.5697 |
| hybrid_rrf | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 3167.1687 | 3918.7593 |
| hybrid_rrf | explain_project_architecture | 24 | 0.4444 | 0.4444 | 0.3472 | 0.3446 | 3155.9485 | 4435.1524 |
| hybrid_rrf | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 2887.9384 | 3364.9973 |
| hybrid_rrf | teach_concept | 24 | 0.6458 | 0.6458 | 0.5451 | 0.5033 | 3308.0712 | 3744.5507 |
| hybrid_rerank | overall | 116 | 0.5733 | 0.5733 | 0.5582 | 0.4906 | 4388.7697 | 7008.1056 |
| hybrid_rerank | compare_projects | 20 | 0.1667 | 0.1667 | 0.2250 | 0.1568 | 6761.9694 | 7751.7714 |
| hybrid_rerank | explain_implementation | 24 | 0.4931 | 0.4931 | 0.5139 | 0.3502 | 3081.3185 | 3838.6074 |
| hybrid_rerank | explain_project_architecture | 24 | 0.5556 | 0.5556 | 0.4444 | 0.4176 | 4853.6085 | 5470.8477 |
| hybrid_rerank | locate_symbol | 24 | 1.0000 | 1.0000 | 0.9792 | 0.9846 | 2773.7877 | 3150.9459 |
| hybrid_rerank | teach_concept | 24 | 0.5833 | 0.5833 | 0.5729 | 0.4882 | 4697.5789 | 5378.3860 |
