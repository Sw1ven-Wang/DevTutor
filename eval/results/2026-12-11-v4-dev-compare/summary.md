# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 3 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hybrid_rrf | overall | 3 | 0.1667 | 0.1667 | 0.1111 | 0.1022 | 6050.0766 | 6364.8998 |
| hybrid_rrf | compare_projects | 3 | 0.1667 | 0.1667 | 0.1111 | 0.1022 | 6050.0766 | 6364.8998 |
| hybrid_rerank | overall | 3 | 0.3333 | 0.3333 | 0.1944 | 0.1902 | 7699.5508 | 8118.2298 |
| hybrid_rerank | compare_projects | 3 | 0.3333 | 0.3333 | 0.1944 | 0.1902 | 7699.5508 | 8118.2298 |
