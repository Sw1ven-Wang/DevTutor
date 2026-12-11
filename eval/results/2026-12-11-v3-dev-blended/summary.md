# Public-source benchmark results

## Retrieval

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `dev`, 47 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hybrid_rerank | overall | 47 | 0.6046 | 0.6046 | 0.5355 | 0.4309 | 3877.4754 | 5500.7225 |
| hybrid_rerank | compare_projects | 3 | 0.1667 | 0.1667 | 0.1667 | 0.1290 | 7153.6644 | 7847.0605 |
| hybrid_rerank | explain_implementation | 11 | 0.5379 | 0.5379 | 0.5379 | 0.3256 | 2787.3510 | 3220.6913 |
| hybrid_rerank | explain_project_architecture | 11 | 0.6818 | 0.6818 | 0.6439 | 0.4391 | 4544.7823 | 4974.0031 |
| hybrid_rerank | locate_symbol | 11 | 0.7273 | 0.7273 | 0.7273 | 0.7273 | 2546.5206 | 2781.9688 |
| hybrid_rerank | teach_concept | 11 | 0.5909 | 0.5909 | 0.3333 | 0.3141 | 4531.8056 | 5121.9449 |
