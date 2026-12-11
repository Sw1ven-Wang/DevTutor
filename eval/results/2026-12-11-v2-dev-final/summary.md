# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| product_offline | overall | 47 | 0.4043 | 0.4043 | 0.3067 | 0.2767 | 14275.9669 | 21152.4784 |
| product_offline | compare_projects | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 26835.1526 | 31675.7814 |
| product_offline | explain_implementation | 11 | 0.3182 | 0.3182 | 0.2955 | 0.1975 | 14630.0223 | 17503.6003 |
| product_offline | explain_project_architecture | 11 | 0.4091 | 0.4091 | 0.2576 | 0.2025 | 13170.0651 | 16449.8984 |
| product_offline | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 13396.2612 | 18010.2668 |
| product_offline | teach_concept | 11 | 0.5455 | 0.5455 | 0.3712 | 0.3795 | 13183.8613 | 15939.2818 |
| hybrid_rrf_offline | overall | 47 | 0.5691 | 0.5691 | 0.4770 | 0.4158 | 10926.4179 | 16444.8977 |
| hybrid_rrf_offline | compare_projects | 3 | 0.1667 | 0.1667 | 0.0833 | 0.0880 | 23654.0118 | 24793.4113 |
| hybrid_rrf_offline | explain_implementation | 11 | 0.4318 | 0.4318 | 0.4394 | 0.2899 | 9752.8975 | 13173.2827 |
| hybrid_rrf_offline | explain_project_architecture | 11 | 0.5455 | 0.5455 | 0.4242 | 0.3434 | 10778.1318 | 14854.2137 |
| hybrid_rrf_offline | locate_symbol | 11 | 0.7273 | 0.7273 | 0.6818 | 0.6937 | 10975.7228 | 13386.2736 |
| hybrid_rrf_offline | teach_concept | 11 | 0.6818 | 0.6818 | 0.4697 | 0.4256 | 11182.5733 | 16252.5687 |

## Citations

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 483 | 0 | 21 | 84 | 1.0000 | 0.9583 | 0.0000 |
| wrong_file | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 63 | 0 | 21 | 84 | 1.0000 | 0.7500 | 0.0000 |
| different_commit | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |

Live citation evaluation skipped. Live evaluation is restricted to the test split.
