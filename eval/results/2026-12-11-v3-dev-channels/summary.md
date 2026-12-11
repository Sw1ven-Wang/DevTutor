# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 47 | 0.4149 | 0.5532 | 0.3675 | 0.3462 | 1308.3233 | 2202.9062 |
| lexical | compare_projects | 3 | 0.1111 | 0.1111 | 0.3428 | 0.1564 | 1666.2268 | 1822.0101 |
| lexical | explain_implementation | 11 | 0.1061 | 0.2424 | 0.1760 | 0.1243 | 1326.4221 | 1884.6528 |
| lexical | explain_project_architecture | 11 | 0.4091 | 0.6818 | 0.3166 | 0.3031 | 1161.5939 | 2314.2513 |
| lexical | locate_symbol | 11 | 0.5455 | 0.7273 | 0.4533 | 0.5069 | 1308.3233 | 1959.6202 |
| lexical | teach_concept | 11 | 0.6818 | 0.6818 | 0.5308 | 0.5024 | 1271.9869 | 2002.4485 |
| symbol | overall | 47 | 0.5035 | 0.6472 | 0.4659 | 0.4261 | 325.7706 | 422.6110 |
| symbol | compare_projects | 3 | 0.1667 | 0.1667 | 0.3333 | 0.2044 | 306.5366 | 399.3124 |
| symbol | explain_implementation | 11 | 0.2879 | 0.5833 | 0.3520 | 0.3020 | 308.3400 | 376.1560 |
| symbol | explain_project_architecture | 11 | 0.3636 | 0.5000 | 0.4205 | 0.3285 | 353.8668 | 412.4804 |
| symbol | locate_symbol | 11 | 0.8182 | 0.8182 | 0.7646 | 0.7727 | 335.5072 | 426.5775 |
| symbol | teach_concept | 11 | 0.6364 | 0.8182 | 0.3626 | 0.3618 | 302.6709 | 430.9416 |
| vector | overall | 47 | 0.6684 | 0.7394 | 0.5113 | 0.4478 | 1501.6568 | 2145.5972 |
| vector | compare_projects | 3 | 0.3333 | 0.5000 | 0.6742 | 0.4816 | 2552.5170 | 2947.9549 |
| vector | explain_implementation | 11 | 0.7197 | 0.7500 | 0.5682 | 0.4303 | 1596.0592 | 1992.5352 |
| vector | explain_project_architecture | 11 | 0.6818 | 0.7273 | 0.6775 | 0.4747 | 1378.3907 | 1792.0920 |
| vector | locate_symbol | 11 | 0.7273 | 0.8182 | 0.4357 | 0.5282 | 1240.9029 | 1833.1917 |
| vector | teach_concept | 11 | 0.6364 | 0.7273 | 0.3193 | 0.3489 | 1549.0699 | 1987.7063 |
