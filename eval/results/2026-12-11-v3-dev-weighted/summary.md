# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hybrid_rerank | overall | 47 | 0.5018 | 0.5018 | 0.4255 | 0.3547 | 8559.5935 | 14246.2501 |
| hybrid_rerank | compare_projects | 3 | 0.3333 | 0.3333 | 0.4167 | 0.2924 | 13870.1100 | 14040.2234 |
| hybrid_rerank | explain_implementation | 11 | 0.4621 | 0.4621 | 0.5303 | 0.3423 | 5838.5452 | 10750.6208 |
| hybrid_rerank | explain_project_architecture | 11 | 0.5000 | 0.5000 | 0.3485 | 0.2689 | 9264.2185 | 14875.6624 |
| hybrid_rerank | locate_symbol | 11 | 0.4545 | 0.4545 | 0.3864 | 0.4028 | 6148.2405 | 10814.8452 |
| hybrid_rerank | teach_concept | 11 | 0.6364 | 0.6364 | 0.4394 | 0.4217 | 11644.2005 | 18108.4199 |
