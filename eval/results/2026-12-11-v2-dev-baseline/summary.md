# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 47 | 0.4149 | 0.5532 | 0.3675 | 0.3462 | 844.0343 | 1091.9150 |
| lexical | compare_projects | 3 | 0.1111 | 0.1111 | 0.3428 | 0.1564 | 1144.3547 | 1159.5546 |
| lexical | explain_implementation | 11 | 0.1061 | 0.2424 | 0.1760 | 0.1243 | 829.4993 | 885.6764 |
| lexical | explain_project_architecture | 11 | 0.4091 | 0.6818 | 0.3166 | 0.3031 | 819.0194 | 961.5627 |
| lexical | locate_symbol | 11 | 0.5455 | 0.7273 | 0.4533 | 0.5069 | 875.1224 | 1084.1390 |
| lexical | teach_concept | 11 | 0.6818 | 0.6818 | 0.5308 | 0.5024 | 844.0343 | 885.6673 |
| symbol | overall | 47 | 0.5035 | 0.6472 | 0.4659 | 0.4261 | 214.3391 | 228.9165 |
| symbol | compare_projects | 3 | 0.1667 | 0.1667 | 0.3333 | 0.2044 | 217.8021 | 219.1082 |
| symbol | explain_implementation | 11 | 0.2879 | 0.5833 | 0.3520 | 0.3020 | 214.7171 | 243.6544 |
| symbol | explain_project_architecture | 11 | 0.3636 | 0.5000 | 0.4205 | 0.3285 | 213.5535 | 245.9793 |
| symbol | locate_symbol | 11 | 0.8182 | 0.8182 | 0.7646 | 0.7727 | 214.4224 | 219.4656 |
| symbol | teach_concept | 11 | 0.6364 | 0.8182 | 0.3626 | 0.3618 | 213.4032 | 226.4711 |
| product_offline | overall | 47 | 0.3617 | 0.3617 | 0.2642 | 0.2342 | 7637.1785 | 11603.6897 |
| product_offline | compare_projects | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 14919.5345 | 16243.7924 |
| product_offline | explain_implementation | 11 | 0.3182 | 0.3182 | 0.2955 | 0.1975 | 7883.9606 | 8996.7675 |
| product_offline | explain_project_architecture | 11 | 0.4091 | 0.4091 | 0.2576 | 0.2025 | 7590.8281 | 8204.7789 |
| product_offline | locate_symbol | 11 | 0.2727 | 0.2727 | 0.2045 | 0.2210 | 7297.7433 | 7819.5387 |
| product_offline | teach_concept | 11 | 0.5455 | 0.5455 | 0.3712 | 0.3795 | 7627.4219 | 11539.0519 |

- `vector` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rrf` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rerank` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL; No configured RERANK_URL, RERANK_API_KEY and RERANK_MODEL.

## Citations

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 420 | 0 | 84 | 84 | 1.0000 | 0.8333 | 0.0000 |
| wrong_file | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 0 | 0 | 84 | 84 | — | 0.0000 | 0.0000 |
| different_commit | 84 | 0 | 0 | 84 | 1.0000 | 1.0000 | 0.0000 |

Live citation evaluation skipped. Live evaluation is restricted to the test split.
