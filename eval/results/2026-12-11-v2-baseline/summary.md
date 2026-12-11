# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 116 | 0.3836 | 0.4928 | 0.3663 | 0.3316 | 861.6211 | 1134.1447 |
| lexical | compare_projects | 20 | 0.1917 | 0.1917 | 0.2803 | 0.1566 | 1002.8493 | 1230.9066 |
| lexical | explain_implementation | 24 | 0.2778 | 0.3750 | 0.3671 | 0.2464 | 831.9739 | 909.1950 |
| lexical | explain_project_architecture | 24 | 0.3542 | 0.5347 | 0.4060 | 0.3821 | 847.1567 | 943.2657 |
| lexical | locate_symbol | 24 | 0.6250 | 0.7500 | 0.4253 | 0.4984 | 853.5476 | 950.4544 |
| lexical | teach_concept | 24 | 0.4375 | 0.5625 | 0.3382 | 0.3455 | 853.0727 | 994.9798 |
| symbol | overall | 116 | 0.4698 | 0.5489 | 0.4452 | 0.3964 | 223.7391 | 281.0111 |
| symbol | compare_projects | 20 | 0.1250 | 0.1250 | 0.1180 | 0.0835 | 226.8643 | 234.7443 |
| symbol | explain_implementation | 24 | 0.5417 | 0.6736 | 0.5407 | 0.3812 | 222.1224 | 278.0824 |
| symbol | explain_project_architecture | 24 | 0.2708 | 0.3542 | 0.3117 | 0.2663 | 231.6482 | 281.7947 |
| symbol | locate_symbol | 24 | 0.7917 | 0.8750 | 0.7391 | 0.7643 | 218.8911 | 223.8261 |
| symbol | teach_concept | 24 | 0.5625 | 0.6458 | 0.4621 | 0.4347 | 224.4330 | 370.6907 |
| vector | overall | 116 | 0.5747 | 0.6710 | 0.4711 | 0.4481 | 1155.5690 | 2189.4287 |
| vector | compare_projects | 20 | 0.1333 | 0.2583 | 0.2298 | 0.1640 | 1939.3659 | 2682.5250 |
| vector | explain_implementation | 24 | 0.5486 | 0.6875 | 0.5274 | 0.4230 | 1227.2819 | 1814.4912 |
| vector | explain_project_architecture | 24 | 0.5556 | 0.6944 | 0.4274 | 0.4446 | 1098.3822 | 1760.8054 |
| vector | locate_symbol | 24 | 0.8333 | 0.8333 | 0.5931 | 0.6481 | 959.8637 | 1133.5925 |
| vector | teach_concept | 24 | 0.7292 | 0.8125 | 0.5376 | 0.5136 | 1143.7281 | 1739.9112 |
| product_offline | overall | 116 | 0.3247 | 0.3247 | 0.2874 | 0.2580 | 10551.5531 | 24270.1827 |
| product_offline | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 22770.3996 | 29130.2373 |
| product_offline | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 12770.1776 | 16601.1195 |
| product_offline | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 8814.4451 | 14643.4564 |
| product_offline | locate_symbol | 24 | 0.3333 | 0.3333 | 0.2917 | 0.3026 | 7702.0372 | 10557.6168 |
| product_offline | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 10397.8904 | 14896.5134 |
| hybrid_rrf | overall | 116 | 0.3247 | 0.3247 | 0.2874 | 0.2580 | 13386.1862 | 18558.1048 |
| hybrid_rrf | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 17419.2143 | 28008.0812 |
| hybrid_rrf | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 12310.0145 | 17387.0912 |
| hybrid_rrf | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 11630.7024 | 15566.8580 |
| hybrid_rrf | locate_symbol | 24 | 0.3333 | 0.3333 | 0.2917 | 0.3026 | 12824.3417 | 17352.9661 |
| hybrid_rrf | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 13883.3102 | 15914.7888 |
| hybrid_rerank | overall | 116 | 0.3247 | 0.3247 | 0.2874 | 0.2580 | 9959.7779 | 18932.7480 |
| hybrid_rerank | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 17096.9480 | 24159.8691 |
| hybrid_rerank | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 8399.3639 | 9638.0725 |
| hybrid_rerank | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 11511.6578 | 15760.9862 |
| hybrid_rerank | locate_symbol | 24 | 0.3333 | 0.3333 | 0.2917 | 0.3026 | 7967.4489 | 11981.9440 |
| hybrid_rerank | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 10640.2738 | 13512.7137 |

## Citations

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 1065 | 0 | 213 | 213 | 1.0000 | 0.8333 | 0.0000 |
| wrong_file | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 0 | 0 | 213 | 213 | — | 0.0000 | 0.0000 |
| different_commit | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |

Live citation evaluation skipped. Tutor and checker require OPENAI_BASE_URL, OPENAI_API_KEY and MODEL_NAME or configured role model names.
