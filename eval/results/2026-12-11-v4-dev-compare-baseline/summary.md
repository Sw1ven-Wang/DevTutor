# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 3 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hybrid_rrf | overall | 3 | 0.3333 | 0.3333 | 0.2500 | 0.2170 | 6430.2718 | 6534.4067 |
| hybrid_rrf | compare_projects | 3 | 0.3333 | 0.3333 | 0.2500 | 0.2170 | 6430.2718 | 6534.4067 |
| hybrid_rerank | overall | 3 | 0.1667 | 0.1667 | 0.1667 | 0.1290 | 7852.6268 | 7918.9761 |
| hybrid_rerank | compare_projects | 3 | 0.1667 | 0.1667 | 0.1667 | 0.1290 | 7852.6268 | 7918.9761 |
