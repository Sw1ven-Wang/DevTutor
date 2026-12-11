# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| product_offline | overall | 47 | 0.4043 | 0.4043 | 0.3067 | 0.2767 | 8083.5551 | 12407.2115 |
| product_offline | compare_projects | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 16042.0018 | 17368.1076 |
| product_offline | explain_implementation | 11 | 0.3182 | 0.3182 | 0.2955 | 0.1975 | 7822.8003 | 8976.4395 |
| product_offline | explain_project_architecture | 11 | 0.4091 | 0.4091 | 0.2576 | 0.2025 | 8041.1080 | 10577.8836 |
| product_offline | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 7970.4460 | 9559.4784 |
| product_offline | teach_concept | 11 | 0.5455 | 0.5455 | 0.3712 | 0.3795 | 8962.2292 | 11574.7468 |
| hybrid_rerank | overall | 47 | 0.4397 | 0.4397 | 0.4043 | 0.3233 | 14198.4632 | 27477.4962 |
| hybrid_rerank | compare_projects | 3 | 0.3333 | 0.3333 | 0.4167 | 0.2924 | 29533.5510 | 36706.0161 |
| hybrid_rerank | explain_implementation | 11 | 0.2424 | 0.2424 | 0.3939 | 0.2116 | 12066.8219 | 15139.1139 |
| hybrid_rerank | explain_project_architecture | 11 | 0.5000 | 0.5000 | 0.3939 | 0.2894 | 19441.7460 | 27002.1990 |
| hybrid_rerank | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 9473.1861 | 14789.2667 |
| hybrid_rerank | teach_concept | 11 | 0.5909 | 0.5909 | 0.4394 | 0.3977 | 15707.0150 | 20774.7790 |
| lexical | overall | 47 | 0.4149 | 0.5532 | 0.3675 | 0.3462 | 1375.8275 | 2348.6962 |
| lexical | compare_projects | 3 | 0.1111 | 0.1111 | 0.3428 | 0.1564 | 1820.6467 | 2157.5364 |
| lexical | explain_implementation | 11 | 0.1061 | 0.2424 | 0.1760 | 0.1243 | 1192.0135 | 2252.1551 |
| lexical | explain_project_architecture | 11 | 0.4091 | 0.6818 | 0.3166 | 0.3031 | 1171.8499 | 2283.2509 |
| lexical | locate_symbol | 11 | 0.5455 | 0.7273 | 0.4533 | 0.5069 | 1756.0087 | 2785.1308 |
| lexical | teach_concept | 11 | 0.6818 | 0.6818 | 0.5308 | 0.5024 | 1370.7263 | 2272.6247 |
| symbol | overall | 47 | 0.5035 | 0.6472 | 0.4659 | 0.4261 | 355.1100 | 522.2755 |
| symbol | compare_projects | 3 | 0.1667 | 0.1667 | 0.3333 | 0.2044 | 403.4399 | 478.8319 |
| symbol | explain_implementation | 11 | 0.2879 | 0.5833 | 0.3520 | 0.3020 | 397.1490 | 569.7892 |
| symbol | explain_project_architecture | 11 | 0.3636 | 0.5000 | 0.4205 | 0.3285 | 352.9498 | 490.1438 |
| symbol | locate_symbol | 11 | 0.8182 | 0.8182 | 0.7646 | 0.7727 | 355.1100 | 513.8115 |
| symbol | teach_concept | 11 | 0.6364 | 0.8182 | 0.3626 | 0.3618 | 350.7176 | 460.2029 |
| vector | overall | 47 | 0.6684 | 0.7394 | 0.5113 | 0.4478 | 1234.6626 | 1824.1107 |
| vector | compare_projects | 3 | 0.3333 | 0.5000 | 0.6742 | 0.4816 | 1195.2438 | 1801.8959 |
| vector | explain_implementation | 11 | 0.7197 | 0.7500 | 0.5682 | 0.4303 | 1207.4443 | 1696.9151 |
| vector | explain_project_architecture | 11 | 0.6818 | 0.7273 | 0.6775 | 0.4747 | 1320.5779 | 1629.7652 |
| vector | locate_symbol | 11 | 0.7273 | 0.8182 | 0.4357 | 0.5282 | 1302.5691 | 1830.0079 |
| vector | teach_concept | 11 | 0.6364 | 0.7273 | 0.3193 | 0.3489 | 1216.7798 | 1723.6386 |
