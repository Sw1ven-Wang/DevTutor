# Public-source benchmark results

## Retrieval

Dataset SHA-256 `542969e0aeb8a593c3ec4db0d20718279806078da7c1bdd88ac5697011a98cb2`

Split `test`, 44 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 44 | 0.4205 | 0.5189 | 0.4484 | 0.4043 | 716.3539 | 778.7729 |
| lexical | compare_projects | 2 | 0.1667 | 0.1667 | 0.5067 | 0.2346 | 927.4258 | 953.6678 |
| lexical | explain_implementation | 9 | 0.1852 | 0.1852 | 0.4199 | 0.2213 | 711.1878 | 741.1073 |
| lexical | explain_project_architecture | 12 | 0.3333 | 0.4444 | 0.4124 | 0.3724 | 711.9790 | 764.6949 |
| lexical | locate_symbol | 9 | 0.6667 | 0.8889 | 0.5079 | 0.5947 | 717.7288 | 741.3177 |
| lexical | teach_concept | 12 | 0.5417 | 0.6250 | 0.4515 | 0.4589 | 721.3608 | 768.3087 |
| symbol | overall | 44 | 0.4886 | 0.5568 | 0.4563 | 0.4198 | 196.1784 | 240.8142 |
| symbol | compare_projects | 2 | 0.1667 | 0.1667 | 0.1250 | 0.0908 | 196.1784 | 196.2272 |
| symbol | explain_implementation | 9 | 0.4630 | 0.5741 | 0.4296 | 0.3223 | 196.4358 | 232.2568 |
| symbol | explain_project_architecture | 12 | 0.2500 | 0.3333 | 0.2782 | 0.2451 | 196.9640 | 238.5848 |
| symbol | locate_symbol | 9 | 0.8889 | 0.8889 | 0.8249 | 0.8333 | 194.7477 | 211.6431 |
| symbol | teach_concept | 12 | 0.5000 | 0.5833 | 0.4330 | 0.4122 | 196.3398 | 236.8158 |
| product_offline | overall | 44 | 0.3902 | 0.3902 | 0.3712 | 0.3493 | 6751.0771 | 7287.7523 |
| product_offline | compare_projects | 2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 11656.9274 | 11679.8705 |
| product_offline | explain_implementation | 9 | 0.1852 | 0.1852 | 0.2963 | 0.1804 | 6819.6661 | 7201.9050 |
| product_offline | explain_project_architecture | 12 | 0.3333 | 0.3333 | 0.3333 | 0.3266 | 6751.0771 | 7243.8681 |
| product_offline | locate_symbol | 9 | 0.4444 | 0.4444 | 0.4444 | 0.4444 | 6367.4448 | 6928.6209 |
| product_offline | teach_concept | 12 | 0.6250 | 0.6250 | 0.4722 | 0.4854 | 6766.0158 | 7098.2658 |

- `vector` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rrf` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rerank` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL; No configured RERANK_URL, RERANK_API_KEY and RERANK_MODEL.

## Citations

Dataset SHA-256 `542969e0aeb8a593c3ec4db0d20718279806078da7c1bdd88ac5697011a98cb2`

Split `test`, 44 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 350 | 0 | 70 | 70 | 1.0000 | 0.8333 | 0.0000 |
| wrong_file | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 0 | 0 | 70 | 70 | — | 0.0000 | 0.0000 |
| different_commit | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |

Live citation evaluation skipped. Tutor and checker require OPENAI_BASE_URL, OPENAI_API_KEY and MODEL_NAME or configured role model names.
