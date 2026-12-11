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
| product_offline | overall | 116 | 0.3247 | 0.3247 | 0.2874 | 0.2580 | 10551.5531 | 24270.1827 |
| product_offline | compare_projects | 20 | 0.1083 | 0.1083 | 0.1083 | 0.0796 | 22770.3996 | 29130.2373 |
| product_offline | explain_implementation | 24 | 0.2708 | 0.2708 | 0.2951 | 0.1832 | 12770.1776 | 16601.1195 |
| product_offline | explain_project_architecture | 24 | 0.3333 | 0.3333 | 0.2951 | 0.2884 | 8814.4451 | 14643.4564 |
| product_offline | locate_symbol | 24 | 0.3333 | 0.3333 | 0.2917 | 0.3026 | 7702.0372 | 10557.6168 |
| product_offline | teach_concept | 24 | 0.5417 | 0.5417 | 0.4167 | 0.4067 | 10397.8904 | 14896.5134 |

- `vector` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rrf` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rerank` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL; No configured RERANK_URL, RERANK_API_KEY and RERANK_MODEL.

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
