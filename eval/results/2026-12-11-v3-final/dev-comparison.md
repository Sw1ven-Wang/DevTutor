# Frozen development results

The first table reports Recall@5 by task and retrieval arm.

| Task | N | Original hybrid | Vector candidates kept | Weighted hybrid | Blended rerank and exact LOCATE | Lexical | Symbol | Vector |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 47 | 0.4397 | 0.4504 | 0.5018 | 0.6046 | 0.4149 | 0.5035 | 0.6684 |
| compare_projects | 3 | 0.3333 | 0.3333 | 0.3333 | 0.1667 | 0.1111 | 0.1667 | 0.3333 |
| explain_implementation | 11 | 0.2424 | 0.2424 | 0.4621 | 0.5379 | 0.1061 | 0.2879 | 0.7197 |
| explain_project_architecture | 11 | 0.5000 | 0.5000 | 0.5000 | 0.6818 | 0.4091 | 0.3636 | 0.6818 |
| locate_symbol | 11 | 0.4545 | 0.4545 | 0.4545 | 0.7273 | 0.5455 | 0.8182 | 0.7273 |
| teach_concept | 11 | 0.5909 | 0.6364 | 0.6364 | 0.5909 | 0.6818 | 0.6364 | 0.6364 |

The complete ordered offline evidence lists matched on all 47 development questions before exact LOCATE ordering.

| Measured dev arm | Before | After |
| --- | --- | --- |
| Offline p50 (ms) | 8083.5551 | 2952.1475 |
| Offline p95 (ms) | 12407.2115 | 4546.2302 |
| Exact LOCATE Recall@5 | 0.4545 | 0.7273 |

Each variant used independent cold queries on the same indexed fixture. Concurrent machine load differed.
