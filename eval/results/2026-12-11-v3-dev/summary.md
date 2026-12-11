# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| product_offline | overall | 47 | 0.4043 | 0.4043 | 0.3067 | 0.2767 | 2952.1475 | 4546.2302 |
| product_offline | compare_projects | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 5546.5574 | 7626.0123 |
| product_offline | explain_implementation | 11 | 0.3182 | 0.3182 | 0.2955 | 0.1975 | 3079.8358 | 4137.2849 |
| product_offline | explain_project_architecture | 11 | 0.4091 | 0.4091 | 0.2576 | 0.2025 | 2535.8501 | 3490.4764 |
| product_offline | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 2815.2680 | 3381.5408 |
| product_offline | teach_concept | 11 | 0.5455 | 0.5455 | 0.3712 | 0.3795 | 3081.8459 | 4540.5805 |
| hybrid_rerank | overall | 47 | 0.4504 | 0.4504 | 0.4043 | 0.3289 | 8213.9668 | 13081.9237 |
| hybrid_rerank | compare_projects | 3 | 0.3333 | 0.3333 | 0.4167 | 0.2924 | 16226.8579 | 18978.8547 |
| hybrid_rerank | explain_implementation | 11 | 0.2424 | 0.2424 | 0.3939 | 0.2116 | 7009.7200 | 10148.0109 |
| hybrid_rerank | explain_project_architecture | 11 | 0.5000 | 0.5000 | 0.3939 | 0.2894 | 12300.8504 | 12977.0783 |
| hybrid_rerank | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 5550.3056 | 6688.4292 |
| hybrid_rerank | teach_concept | 11 | 0.6364 | 0.6364 | 0.4394 | 0.4217 | 9141.4357 | 10020.5822 |
| hybrid_rrf | overall | 47 | 0.3227 | 0.3227 | 0.3262 | 0.2527 | 5915.7534 | 10624.1361 |
| hybrid_rrf | compare_projects | 3 | 0.1667 | 0.1667 | 0.0833 | 0.0880 | 7635.6846 | 15873.6787 |
| hybrid_rrf | explain_implementation | 11 | 0.2424 | 0.2424 | 0.3939 | 0.2116 | 5759.1056 | 7094.4109 |
| hybrid_rrf | explain_project_architecture | 11 | 0.4091 | 0.4091 | 0.4091 | 0.2710 | 5196.1637 | 8039.4769 |
| hybrid_rrf | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 6966.2964 | 11373.0502 |
| hybrid_rrf | teach_concept | 11 | 0.2273 | 0.2273 | 0.1818 | 0.1705 | 4908.6245 | 8943.1247 |
