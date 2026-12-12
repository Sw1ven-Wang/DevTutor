# Round 9 frozen holdout v3 evaluation

The official hybrid run measured Recall@5 56.07% → 67.65% (+11.58 [6.11, 17.13]) and MRR 0.6683 → 0.7889 (+0.1206 [0.0578, 0.1844]). Hybrid p95 was 23.047 → 1.319 (-21.728 [-22.353, -19.162]) seconds. Recall@5 had 47 gains, 85 ties and 18 losses.

## Freeze and execution

Freeze `6d1a4c4a8ceff95b3862b22b2f6389d4b3f53b63` was committed at 2026-12-12T03:20:21-05:00. Merge `27016ec38d26e4a1dc2a42e4ea72ad4266bff8f2` preserved the exact frozen bytes. The baseline `327c2cce3d3b8b235246570464c0013ecc3fc19f`, candidate `167192e29b3f2285faaac1c11e0dffda64156c0b`, common harness, flags and model pins were locked at 2026-12-12T11:35:47.198521+00:00 before index construction or measurement. The first index process started at 2026-12-12T11:35:47.270945+00:00. The authoring record contains earlier Git and anchor validation. The same author performed the two authoring passes. Independent human review of the gold data remains pending. [Frozen preregistration](../../datasets/holdout-v3-preregistration.md)

| Frozen input | SHA-256 |
| --- | --- |
| public-source-holdout-v3.json | 7b48a0dd234127e13b87e18291e0889f492866a2b434439008c636aab43b9711 |
| freshness-v3.json | 8992a29b5b98be8aebf65f2d5b85850a1e8e371c4dbbd4cab067c621883caca6 |

The task’s execution update to the preregistration specified separate vector checkpoints, seeded order, one reversed timing repetition and candidate-only live citations. The official quality pass ran candidate then baseline using a seed-42 shuffle. The timing repetition ran baseline then candidate. Both passes ran all seven arms in the frozen question order. Each retrieval process used Python 3.12.16, SQLite 3.54.1, FastEmbed 0.9.1, ONNX Runtime 1.32.0, one worker, one model thread and the same off-holdout warm-up. The evaluator ran on CPU 1 of the Intel(R) Core(TM) i9-14900K host. This round used a dummy configuration-key query and excerpt for model warm-up.

The baseline uses pinned BGE. The candidate uses pinned Jina and disables MiniLM in its local semantic hybrid path. The primary arm recorded 120 enabled rerank plans on the baseline and zero on the candidate. Both checkpoints use the same fixed 16-line fixture builder, 12,000-byte evidence limit and limit of 10 publications per project.

| Revision | Encoder | Weight revision | Dimensions | Publications and vectors | Index seconds | Peak RSS MiB |
| --- | --- | --- | --- | --- | --- | --- |
| base | BAAI/bge-small-en-v1.5 | aa8f8b060edb00e03bfdd08813a2949946c8ba55 | 384 | 1582 | 1196.94 | 576.4 |
| candidate | jinaai/jina-embeddings-v2-base-code | 516f4baf13dec4ddddda8631e019b5737c8bc250 | 768 | 1582 | 1675.08 | 1716.7 |

| Pass | Revision | Started UTC | Wall seconds | Peak RSS MiB | Load at start / end |
| --- | --- | --- | --- | --- | --- |
| quality | candidate | 2026-12-12T12:23:51.550529+00:00 | 1804.0 | 1215.7 | 1.22 / 1.11 |
| quality | base | 2026-12-12T12:53:55.922121+00:00 | 5122.0 | 1041.5 | 1.11 / 1.27 |
| timing | base | 2026-12-12T14:19:18.174101+00:00 | 4979.2 | 1042.0 | 1.25 / 1.37 |
| timing | candidate | 2026-12-12T15:42:17.637082+00:00 | 2212.2 | 1232.9 | 1.37 / 1.05 |

Retrieval intervals are candidate-minus-baseline paired percentile intervals from 10,000 seed-42 draws within tasks. Recall changes are in percentage points and latency changes in seconds. Query timings exclude indexing and grading. A failed retrieval counts as a miss, with its unavailable timing omitted from the latency estimate.

## Retrieval and timing

| Arm | R@5 | R@10 | MRR | nDCG@10 | p50 s | p95 s | Empty base → candidate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | 34.92% → 34.92% (+0.00 [0.00, 0.00]) | 46.03% → 46.03% (+0.00 [0.00, 0.00]) | 0.3763 → 0.3763 (+0.0000 [0.0000, 0.0000]) | 0.3227 → 0.3227 (+0.0000 [0.0000, 0.0000]) | 2.304 → 1.363 (-0.941 [-1.118, -0.809]) | 4.906 → 4.418 (-0.488 [-0.659, -0.263]) | 0 → 0 |
| symbol | 53.43% → 53.43% (+0.00 [0.00, 0.00]) | 57.70% → 57.70% (+0.00 [0.00, 0.00]) | 0.6475 → 0.6475 (+0.0000 [0.0000, 0.0000]) | 0.5125 → 0.5125 (+0.0000 [0.0000, 0.0000]) | 0.255 → 0.267 (+0.012 [0.010, 0.014]) | 0.277 → 0.302 (+0.025 [-0.024, 0.075]) | 2 → 2 |
| vector | 53.43% → 60.92% (+7.48 [1.13, 14.07]) | 63.14% → 73.17% (+10.02 [4.13, 16.14]) | 0.5195 → 0.6579 (+0.1385 [0.0691, 0.2068]) | 0.4593 → 0.5837 (+0.1244 [0.0727, 0.1769]) | 2.350 → 1.403 (-0.947 [-1.013, -0.615]) | 4.930 → 4.548 (-0.382 [-0.656, -0.215]) | 0 → 0 |
| product_offline | 39.95% → 44.62% (+4.67 [2.00, 8.00]) | 39.95% → 44.62% (+4.67 [2.00, 8.00]) | 0.4633 → 0.5100 (+0.0467 [0.0200, 0.0800]) | 0.3658 → 0.4125 (+0.0467 [0.0200, 0.0800]) | 3.266 → 1.935 (-1.330 [-2.232, -0.877]) | 11.210 → 9.827 (-1.382 [-2.007, -1.176]) | 9 → 2 |
| hybrid_rrf_offline | 46.93% → 51.60% (+4.67 [2.00, 8.00]) | 46.93% → 51.60% (+4.67 [2.00, 8.00]) | 0.5344 → 0.5700 (+0.0356 [0.0122, 0.0622]) | 0.4258 → 0.4642 (+0.0384 [0.0142, 0.0653]) | 3.359 → 2.149 (-1.210 [-2.350, -0.952]) | 11.018 → 9.261 (-1.758 [-2.061, -1.448]) | 9 → 2 |
| hybrid_rrf | 55.42% → 67.65% (+12.22 [6.61, 17.89]) | 55.42% → 67.65% (+12.22 [6.61, 17.89]) | 0.6550 → 0.7889 (+0.1339 [0.0700, 0.1983]) | 0.5200 → 0.6465 (+0.1265 [0.0738, 0.1801]) | 6.270 → 0.585 (-5.685 [-8.202, -5.486]) | 21.756 → 1.311 (-20.446 [-20.710, -17.574]) | 9 → 2 |
| hybrid_rerank | 56.07% → 67.65% (+11.58 [6.11, 17.13]) | 56.07% → 67.65% (+11.58 [6.11, 17.13]) | 0.6683 → 0.7889 (+0.1206 [0.0578, 0.1844]) | 0.5277 → 0.6465 (+0.1188 [0.0675, 0.1715]) | 7.586 → 0.645 (-6.941 [-8.866, -6.151]) | 23.047 → 1.319 (-21.728 [-22.353, -19.162]) | 9 → 2 |

### Reversed-order timing repetition

| Arm | p50 s | p95 s | Changed rankings or scores base / candidate |
| --- | --- | --- | --- |
| lexical | 2.081 → 1.425 (-0.656 [-0.720, -0.617]) | 4.757 → 4.460 (-0.297 [-0.664, -0.158]) | 0 / 0 |
| symbol | 0.247 → 0.268 (+0.021 [0.019, 0.024]) | 0.305 → 0.295 (-0.010 [-0.030, 0.048]) | 0 / 0 |
| vector | 2.205 → 1.525 (-0.680 [-0.781, -0.454]) | 4.828 → 4.786 (-0.041 [-0.215, 0.045]) | 0 / 0 |
| product_offline | 3.212 → 2.986 (-0.226 [-1.240, 0.090]) | 11.145 → 14.150 (+3.005 [1.508, 4.309]) | 0 / 0 |
| hybrid_rrf_offline | 3.196 → 2.531 (-0.665 [-1.703, -0.340]) | 10.701 → 11.474 (+0.773 [0.280, 1.716]) | 0 / 0 |
| hybrid_rrf | 6.115 → 0.728 (-5.388 [-7.588, -5.085]) | 20.562 → 1.743 (-18.819 [-19.095, -16.807]) | 0 / 0 |
| hybrid_rerank | 7.697 → 0.919 (-6.779 [-8.075, -5.902]) | 22.775 → 1.745 (-21.030 [-21.407, -18.352]) | 0 / 0 |

### Task and wording slices

| Arm | Slice | n | R@5 | MRR | Empty base → candidate |
| --- | --- | --- | --- | --- | --- |
| lexical | Paraphrased | 60 | 28.91% → 28.91% (+0.00 [0.00, 0.00]) | 0.3690 → 0.3690 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | Named | 90 | 38.92% → 38.92% (+0.00 [0.00, 0.00]) | 0.3811 → 0.3811 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | Named excluding LOCATE | 60 | 31.71% → 31.71% (+0.00 [0.00, 0.00]) | 0.3611 → 0.3611 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | compare_projects | 30 | 21.47% → 21.47% (+0.00 [0.00, 0.00]) | 0.3907 → 0.3907 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | explain_implementation | 30 | 42.22% → 42.22% (+0.00 [0.00, 0.00]) | 0.3027 → 0.3027 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | explain_project_architecture | 30 | 27.00% → 27.00% (+0.00 [0.00, 0.00]) | 0.3049 → 0.3049 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | locate_symbol | 30 | 53.33% → 53.33% (+0.00 [0.00, 0.00]) | 0.4212 → 0.4212 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | teach_concept | 30 | 30.56% → 30.56% (+0.00 [0.00, 0.00]) | 0.4620 → 0.4620 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | Paraphrased | 60 | 25.02% → 25.02% (+0.00 [0.00, 0.00]) | 0.2601 → 0.2601 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| symbol | Named | 90 | 72.37% → 72.37% (+0.00 [0.00, 0.00]) | 0.9057 → 0.9057 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| symbol | Named excluding LOCATE | 60 | 61.88% → 61.88% (+0.00 [0.00, 0.00]) | 0.8975 → 0.8975 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | compare_projects | 30 | 26.09% → 26.09% (+0.00 [0.00, 0.00]) | 0.4700 → 0.4700 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | explain_implementation | 30 | 62.22% → 62.22% (+0.00 [0.00, 0.00]) | 0.6642 → 0.6642 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | explain_project_architecture | 30 | 41.33% → 41.33% (+0.00 [0.00, 0.00]) | 0.6622 → 0.6622 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| symbol | locate_symbol | 30 | 93.33% → 93.33% (+0.00 [0.00, 0.00]) | 0.9222 → 0.9222 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| symbol | teach_concept | 30 | 44.17% → 44.17% (+0.00 [0.00, 0.00]) | 0.5188 → 0.5188 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| vector | Paraphrased | 60 | 48.92% → 48.88% (-0.04 [-8.70, 8.60]) | 0.5744 → 0.6370 (+0.0626 [-0.0410, 0.1646]) | 0 → 0 |
| vector | Named | 90 | 56.45% → 68.95% (+12.50 [3.87, 21.54]) | 0.4828 → 0.6719 (+0.1891 [0.1005, 0.2786]) | 0 → 0 |
| vector | Named excluding LOCATE | 60 | 53.00% → 55.09% (+2.08 [-8.14, 12.39]) | 0.5737 → 0.6127 (+0.0390 [-0.0736, 0.1512]) | 0 → 0 |
| vector | compare_projects | 30 | 28.95% → 29.21% (+0.26 [-9.34, 10.10]) | 0.5500 → 0.5569 (+0.0070 [-0.1490, 0.1667]) | 0 → 0 |
| vector | explain_implementation | 30 | 71.11% → 78.06% (+6.94 [-9.72, 24.44]) | 0.6847 → 0.6312 (-0.0535 [-0.2266, 0.1261]) | 0 → 0 |
| vector | explain_project_architecture | 30 | 51.28% → 46.50% (-4.78 [-14.50, 4.89]) | 0.6246 → 0.7290 (+0.1044 [-0.0389, 0.2440]) | 0 → 0 |
| vector | locate_symbol | 30 | 63.33% → 96.67% (+33.33 [16.67, 50.00]) | 0.3011 → 0.7903 (+0.4892 [0.3381, 0.6382]) | 0 → 0 |
| vector | teach_concept | 30 | 52.50% → 54.17% (+1.67 [-15.56, 18.61]) | 0.4370 → 0.5822 (+0.1453 [-0.0001, 0.2916]) | 0 → 0 |
| product_offline | Paraphrased | 60 | 28.34% → 28.34% (+0.00 [0.00, 0.00]) | 0.4000 → 0.4000 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | Named | 90 | 47.69% → 55.47% (+7.78 [3.33, 13.33]) | 0.5056 → 0.5833 (+0.0778 [0.0333, 0.1333]) | 9 → 2 |
| product_offline | Named excluding LOCATE | 60 | 36.53% → 36.53% (+0.00 [0.00, 0.00]) | 0.4292 → 0.4292 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| product_offline | compare_projects | 30 | 21.08% → 21.08% (+0.00 [0.00, 0.00]) | 0.4583 → 0.4583 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | explain_implementation | 30 | 43.06% → 43.06% (+0.00 [0.00, 0.00]) | 0.3611 → 0.3611 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | explain_project_architecture | 30 | 29.50% → 29.50% (+0.00 [0.00, 0.00]) | 0.4167 → 0.4167 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | locate_symbol | 30 | 70.00% → 93.33% (+23.33 [10.00, 40.00]) | 0.6583 → 0.8917 (+0.2333 [0.1000, 0.4000]) | 8 → 1 |
| product_offline | teach_concept | 30 | 36.11% → 36.11% (+0.00 [0.00, 0.00]) | 0.4222 → 0.4222 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| hybrid_rrf_offline | Paraphrased | 60 | 27.59% → 27.59% (+0.00 [0.00, 0.00]) | 0.3583 → 0.3583 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | Named | 90 | 59.83% → 67.61% (+7.78 [3.33, 13.33]) | 0.6519 → 0.7111 (+0.0593 [0.0204, 0.1037]) | 9 → 2 |
| hybrid_rrf_offline | Named excluding LOCATE | 60 | 54.74% → 54.74% (+0.00 [0.00, 0.00]) | 0.6639 → 0.6639 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| hybrid_rrf_offline | compare_projects | 30 | 24.28% → 24.28% (+0.00 [0.00, 0.00]) | 0.4694 → 0.4694 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | explain_implementation | 30 | 63.33% → 63.33% (+0.00 [0.00, 0.00]) | 0.5139 → 0.5139 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | explain_project_architecture | 30 | 32.61% → 32.61% (+0.00 [0.00, 0.00]) | 0.5861 → 0.5861 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | locate_symbol | 30 | 70.00% → 93.33% (+23.33 [10.00, 40.00]) | 0.6278 → 0.8056 (+0.1778 [0.0611, 0.3111]) | 8 → 1 |
| hybrid_rrf_offline | teach_concept | 30 | 44.44% → 44.44% (+0.00 [0.00, 0.00]) | 0.4750 → 0.4750 (+0.0000 [0.0000, 0.0000]) | 1 → 1 |
| hybrid_rrf | Paraphrased | 60 | 42.08% → 55.98% (+13.90 [4.93, 22.73]) | 0.5236 → 0.7000 (+0.1764 [0.0597, 0.2903]) | 0 → 0 |
| hybrid_rrf | Named | 90 | 64.32% → 75.42% (+11.10 [4.20, 18.24]) | 0.7426 → 0.8481 (+0.1056 [0.0315, 0.1815]) | 9 → 2 |
| hybrid_rrf | Named excluding LOCATE | 60 | 61.48% → 66.47% (+4.99 [-2.13, 12.47]) | 0.7847 → 0.8264 (+0.0417 [-0.0389, 0.1236]) | 1 → 1 |
| hybrid_rrf | compare_projects | 30 | 33.06% → 40.57% (+7.51 [-0.22, 14.75]) | 0.6000 → 0.7444 (+0.1444 [-0.0028, 0.2973]) | 0 → 0 |
| hybrid_rrf | explain_implementation | 30 | 74.17% → 83.89% (+9.72 [-4.44, 23.89]) | 0.7444 → 0.8167 (+0.0722 [-0.0972, 0.2361]) | 0 → 0 |
| hybrid_rrf | explain_project_architecture | 30 | 47.94% → 55.17% (+7.22 [-3.33, 18.06]) | 0.7444 → 0.7917 (+0.0472 [-0.0722, 0.1722]) | 0 → 0 |
| hybrid_rrf | locate_symbol | 30 | 70.00% → 93.33% (+23.33 [10.00, 40.00]) | 0.6583 → 0.8917 (+0.2333 [0.1000, 0.4000]) | 8 → 1 |
| hybrid_rrf | teach_concept | 30 | 51.94% → 65.28% (+13.33 [-0.28, 27.50]) | 0.5278 → 0.7000 (+0.1722 [0.0444, 0.3111]) | 1 → 1 |
| hybrid_rerank | Paraphrased | 60 | 45.85% → 55.98% (+10.14 [1.19, 19.00]) | 0.5458 → 0.7000 (+0.1542 [0.0417, 0.2653]) | 0 → 0 |
| hybrid_rerank | Named | 90 | 62.88% → 75.42% (+12.54 [5.83, 19.64]) | 0.7500 → 0.8481 (+0.0981 [0.0250, 0.1722]) | 9 → 2 |
| hybrid_rerank | Named excluding LOCATE | 60 | 59.33% → 66.47% (+7.14 [0.18, 14.52]) | 0.7958 → 0.8264 (+0.0306 [-0.0486, 0.1097]) | 1 → 1 |
| hybrid_rerank | compare_projects | 30 | 33.90% → 40.57% (+6.67 [-0.77, 13.65]) | 0.5917 → 0.7444 (+0.1528 [0.0028, 0.3028]) | 0 → 0 |
| hybrid_rerank | explain_implementation | 30 | 73.06% → 83.89% (+10.83 [-3.61, 25.00]) | 0.7639 → 0.8167 (+0.0528 [-0.1111, 0.2139]) | 0 → 0 |
| hybrid_rerank | explain_project_architecture | 30 | 46.17% → 55.17% (+9.00 [-1.00, 19.83]) | 0.7778 → 0.7917 (+0.0139 [-0.1056, 0.1444]) | 0 → 0 |
| hybrid_rerank | locate_symbol | 30 | 70.00% → 93.33% (+23.33 [10.00, 40.00]) | 0.6583 → 0.8917 (+0.2333 [0.1000, 0.4000]) | 8 → 1 |
| hybrid_rerank | teach_concept | 30 | 57.22% → 65.28% (+8.06 [-4.44, 21.67]) | 0.5500 → 0.7000 (+0.1500 [0.0333, 0.2750]) | 1 → 1 |

The candidate recovered all seven baseline-empty LOCATE questions. Two prompts ask which file defines a symbol, three ask which file declares one and two ask which file implements one.

### Repository, pair and omission slices for the primary arm

| Arm | Slice | n | R@5 | MRR | Empty base → candidate |
| --- | --- | --- | --- | --- | --- |
| hybrid_rerank | tenacity alone | 20 | 71.67% → 80.42% (+8.75 [-1.25, 21.25]) | 0.7250 → 0.7500 (+0.0250 [-0.1083, 0.1667]) | 1 → 0 |
| hybrid_rerank | backoff alone | 20 | 72.50% → 86.67% (+14.17 [-1.67, 31.67]) | 0.8042 → 0.9417 (+0.1375 [0.0083, 0.2875]) | 1 → 0 |
| hybrid_rerank | tomli alone | 20 | 66.67% → 70.83% (+4.17 [-11.67, 20.00]) | 0.7208 → 0.8250 (+0.1042 [-0.0375, 0.2500]) | 2 → 1 |
| hybrid_rerank | gotoml alone | 20 | 42.08% → 67.08% (+25.00 [8.75, 42.92]) | 0.4917 → 0.7125 (+0.2208 [0.0625, 0.4000]) | 1 → 0 |
| hybrid_rerank | humanize alone | 20 | 50.58% → 60.75% (+10.17 [-6.25, 29.08]) | 0.6167 → 0.7208 (+0.1042 [-0.1083, 0.3250]) | 1 → 0 |
| hybrid_rerank | gohumanize alone | 20 | 66.17% → 80.75% (+14.58 [0.00, 29.58]) | 0.7667 → 0.8500 (+0.0833 [-0.0583, 0.2333]) | 3 → 1 |
| hybrid_rerank | backoff/tenacity | 10 | 30.33% → 40.58% (+10.25 [-1.25, 20.75]) | 0.5167 → 0.7500 (+0.2333 [-0.0667, 0.5167]) | 0 → 0 |
| hybrid_rerank | gohumanize/humanize | 10 | 40.10% → 51.02% (+10.93 [-1.67, 21.83]) | 0.7583 → 0.9500 (+0.1917 [-0.0500, 0.4250]) | 0 → 0 |
| hybrid_rerank | gotoml/tomli | 10 | 31.26% → 30.10% (-1.17 [-15.00, 11.00]) | 0.5000 → 0.5333 (+0.0333 [-0.1917, 0.2583]) | 0 → 0 |
| hybrid_rerank | tenacity including comparisons | 30 | 57.89% → 67.14% (+9.25 [1.50, 18.00]) | 0.6556 → 0.7500 (+0.0944 [-0.0444, 0.2278]) | 1 → 0 |
| hybrid_rerank | backoff including comparisons | 30 | 58.44% → 71.31% (+12.86 [1.61, 25.36]) | 0.7083 → 0.8778 (+0.1694 [0.0389, 0.3083]) | 1 → 0 |
| hybrid_rerank | tomli including comparisons | 30 | 54.87% → 57.25% (+2.39 [-8.83, 13.61]) | 0.6472 → 0.7278 (+0.0806 [-0.0389, 0.2000]) | 2 → 1 |
| hybrid_rerank | gotoml including comparisons | 30 | 38.48% → 54.75% (+16.28 [4.33, 29.17]) | 0.4944 → 0.6528 (+0.1583 [0.0278, 0.3028]) | 1 → 0 |
| hybrid_rerank | humanize including comparisons | 30 | 47.09% → 57.51% (+10.42 [-1.25, 23.53]) | 0.6639 → 0.7972 (+0.1333 [-0.0278, 0.3000]) | 1 → 0 |
| hybrid_rerank | gohumanize including comparisons | 30 | 57.48% → 70.84% (+13.37 [2.98, 24.03]) | 0.7639 → 0.8833 (+0.1194 [-0.0056, 0.2444]) | 3 → 1 |
| hybrid_rerank | Exclude tenacity and its comparisons | 120 | 55.61% → 67.77% (+12.16 [5.67, 18.78]) | 0.6715 → 0.7986 (+0.1271 [0.0563, 0.1993]) | 8 → 2 |
| hybrid_rerank | Exclude backoff and its comparisons | 120 | 55.47% → 66.73% (+11.26 [5.17, 17.50]) | 0.6583 → 0.7667 (+0.1083 [0.0382, 0.1812]) | 8 → 2 |
| hybrid_rerank | Exclude tomli and its comparisons | 120 | 56.37% → 70.25% (+13.88 [7.70, 20.15]) | 0.6736 → 0.8042 (+0.1306 [0.0597, 0.2035]) | 7 → 1 |
| hybrid_rerank | Exclude gotoml and its comparisons | 120 | 60.47% → 70.87% (+10.40 [4.39, 16.42]) | 0.7118 → 0.8229 (+0.1111 [0.0403, 0.1826]) | 8 → 2 |
| hybrid_rerank | Exclude humanize and its comparisons | 120 | 58.31% → 70.18% (+11.87 [5.88, 17.96]) | 0.6694 → 0.7868 (+0.1174 [0.0500, 0.1854]) | 8 → 2 |
| hybrid_rerank | Exclude gohumanize and its comparisons | 120 | 55.72% → 66.85% (+11.13 [4.83, 17.51]) | 0.6444 → 0.7653 (+0.1208 [0.0486, 0.1944]) | 6 → 1 |
| hybrid_rerank | 1 gold spans | 53 | 73.58% → 88.68% (+15.09 [5.66, 26.42]) | 0.6116 → 0.8097 (+0.1981 [0.0833, 0.3113]) | 9 → 2 |
| hybrid_rerank | 2 gold spans | 26 | 57.69% → 76.92% (+19.23 [3.85, 34.62]) | 0.6699 → 0.7692 (+0.0994 [-0.0577, 0.2532]) | 0 → 0 |
| hybrid_rerank | 3 gold spans | 27 | 51.85% → 58.02% (+6.17 [-3.70, 17.28]) | 0.7716 → 0.8148 (+0.0432 [-0.0494, 0.1481]) | 0 → 0 |
| hybrid_rerank | 4 gold spans | 20 | 45.00% → 48.75% (+3.75 [-8.75, 16.25]) | 0.7083 → 0.7625 (+0.0542 [-0.0958, 0.1917]) | 0 → 0 |
| hybrid_rerank | 5 gold spans | 9 | 37.78% → 44.44% (+6.67 [-2.22, 17.78]) | 0.6667 → 0.7037 (+0.0370 [-0.2500, 0.3333]) | 0 → 0 |
| hybrid_rerank | 6 gold spans | 9 | 24.07% → 33.33% (+9.26 [0.00, 20.37]) | 0.5741 → 0.8333 (+0.2593 [0.0556, 0.5185]) | 0 → 0 |
| hybrid_rerank | 7 gold spans | 4 | 32.14% → 35.71% (+3.57 [0.00, 10.71]) | 0.8125 → 0.7083 (-0.1042 [-0.3750, 0.0625]) | 0 → 0 |
| hybrid_rerank | 8 gold spans | 2 | 12.50% → 31.25% (+18.75 [12.50, 25.00]) | 0.5000 → 0.7500 (+0.2500 [0.0000, 0.5000]) | 0 → 0 |

Across the three comparison pairs, the R@5 change ranged from -1.17 to +10.93 points. Both projects appeared among the top five on 13/30 → 19/30 comparisons. Macro full containment was 25.59% → 31.06%. All gold spans appeared in the top five on 54/150 → 72/150 questions.

### Repository and pair slices for the other arms

| Arm | Slice | n | R@5 | MRR | Empty base → candidate |
| --- | --- | --- | --- | --- | --- |
| lexical | tenacity alone | 20 | 27.50% → 27.50% (+0.00 [0.00, 0.00]) | 0.2144 → 0.2144 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | backoff alone | 20 | 48.75% → 48.75% (+0.00 [0.00, 0.00]) | 0.4858 → 0.4858 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | tomli alone | 20 | 35.83% → 35.83% (+0.00 [0.00, 0.00]) | 0.4578 → 0.4578 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | gotoml alone | 20 | 34.17% → 34.17% (+0.00 [0.00, 0.00]) | 0.3098 → 0.3098 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | humanize alone | 20 | 27.00% → 27.00% (+0.00 [0.00, 0.00]) | 0.2591 → 0.2591 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | gohumanize alone | 20 | 56.42% → 56.42% (+0.00 [0.00, 0.00]) | 0.5091 → 0.5091 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | backoff/tenacity | 10 | 12.58% → 12.58% (+0.00 [0.00, 0.00]) | 0.2957 → 0.2957 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | gohumanize/humanize | 10 | 31.07% → 31.07% (+0.00 [0.00, 0.00]) | 0.4625 → 0.4625 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| lexical | gotoml/tomli | 10 | 20.76% → 20.76% (+0.00 [0.00, 0.00]) | 0.4140 → 0.4140 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | tenacity alone | 20 | 66.67% → 66.67% (+0.00 [0.00, 0.00]) | 0.7042 → 0.7042 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | backoff alone | 20 | 52.92% → 52.92% (+0.00 [0.00, 0.00]) | 0.6983 → 0.6983 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | tomli alone | 20 | 75.00% → 75.00% (+0.00 [0.00, 0.00]) | 0.7625 → 0.7625 (+0.0000 [0.0000, 0.0000]) | 2 → 2 |
| symbol | gotoml alone | 20 | 42.92% → 42.92% (+0.00 [0.00, 0.00]) | 0.5208 → 0.5208 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | humanize alone | 20 | 57.83% → 57.83% (+0.00 [0.00, 0.00]) | 0.7688 → 0.7688 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | gohumanize alone | 20 | 66.25% → 66.25% (+0.00 [0.00, 0.00]) | 0.6967 → 0.6967 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | backoff/tenacity | 10 | 12.25% → 12.25% (+0.00 [0.00, 0.00]) | 0.4143 → 0.4143 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | gohumanize/humanize | 10 | 43.93% → 43.93% (+0.00 [0.00, 0.00]) | 0.5841 → 0.5841 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| symbol | gotoml/tomli | 10 | 22.08% → 22.08% (+0.00 [0.00, 0.00]) | 0.4117 → 0.4117 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| vector | tenacity alone | 20 | 63.33% → 72.92% (+9.58 [-4.17, 25.42]) | 0.5165 → 0.5645 (+0.0480 [-0.0808, 0.1785]) | 0 → 0 |
| vector | backoff alone | 20 | 61.25% → 65.42% (+4.17 [-13.33, 21.67]) | 0.5567 → 0.7625 (+0.2058 [0.0187, 0.3838]) | 0 → 0 |
| vector | tomli alone | 20 | 71.25% → 80.83% (+9.58 [-7.92, 27.50]) | 0.5343 → 0.8183 (+0.2841 [0.0999, 0.4682]) | 0 → 0 |
| vector | gotoml alone | 20 | 25.83% → 59.17% (+33.33 [16.25, 50.42]) | 0.2497 → 0.6241 (+0.3743 [0.2071, 0.5490]) | 0 → 0 |
| vector | humanize alone | 20 | 68.25% → 56.25% (-12.00 [-24.08, 0.08]) | 0.6156 → 0.6130 (-0.0026 [-0.1818, 0.1715]) | 0 → 0 |
| vector | gohumanize alone | 20 | 67.42% → 78.50% (+11.08 [-7.67, 30.25]) | 0.5982 → 0.7167 (+0.1185 [-0.0336, 0.2741]) | 0 → 0 |
| vector | backoff/tenacity | 10 | 21.58% → 26.58% (+5.00 [-3.50, 13.50]) | 0.4158 → 0.6224 (+0.2066 [0.0350, 0.3999]) | 0 → 0 |
| vector | gohumanize/humanize | 10 | 38.76% → 36.38% (-2.38 [-21.91, 18.57]) | 0.7225 → 0.5733 (-0.1492 [-0.5000, 0.2341]) | 0 → 0 |
| vector | gotoml/tomli | 10 | 26.51% → 24.67% (-1.85 [-19.75, 18.24]) | 0.5115 → 0.4751 (-0.0365 [-0.2051, 0.1751]) | 0 → 0 |
| product_offline | tenacity alone | 20 | 40.00% → 45.00% (+5.00 [0.00, 15.00]) | 0.3750 → 0.4250 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| product_offline | backoff alone | 20 | 52.08% → 57.08% (+5.00 [0.00, 15.00]) | 0.5833 → 0.6333 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| product_offline | tomli alone | 20 | 50.00% → 55.00% (+5.00 [0.00, 15.00]) | 0.5542 → 0.6042 (+0.0500 [0.0000, 0.1500]) | 2 → 1 |
| product_offline | gotoml alone | 20 | 34.17% → 39.17% (+5.00 [0.00, 15.00]) | 0.3125 → 0.3625 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| product_offline | humanize alone | 20 | 50.08% → 55.08% (+5.00 [0.00, 15.00]) | 0.4542 → 0.5042 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| product_offline | gohumanize alone | 20 | 41.67% → 51.67% (+10.00 [0.00, 20.00]) | 0.5083 → 0.6083 (+0.1000 [0.0000, 0.2000]) | 3 → 1 |
| product_offline | backoff/tenacity | 10 | 15.08% → 15.08% (+0.00 [0.00, 0.00]) | 0.3833 → 0.3833 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | gohumanize/humanize | 10 | 34.50% → 34.50% (+0.00 [0.00, 0.00]) | 0.7417 → 0.7417 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| product_offline | gotoml/tomli | 10 | 13.67% → 13.67% (+0.00 [0.00, 0.00]) | 0.2500 → 0.2500 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | tenacity alone | 20 | 53.33% → 58.33% (+5.00 [0.00, 15.00]) | 0.4750 → 0.5000 (+0.0250 [0.0000, 0.0750]) | 1 → 0 |
| hybrid_rrf_offline | backoff alone | 20 | 47.92% → 52.92% (+5.00 [0.00, 15.00]) | 0.6250 → 0.6750 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| hybrid_rrf_offline | tomli alone | 20 | 56.67% → 61.67% (+5.00 [0.00, 15.00]) | 0.7250 → 0.7750 (+0.0500 [0.0000, 0.1500]) | 2 → 1 |
| hybrid_rrf_offline | gotoml alone | 20 | 54.58% → 59.58% (+5.00 [0.00, 15.00]) | 0.5750 → 0.6250 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| hybrid_rrf_offline | humanize alone | 20 | 47.67% → 52.67% (+5.00 [0.00, 15.00]) | 0.4250 → 0.4750 (+0.0500 [0.0000, 0.1500]) | 1 → 0 |
| hybrid_rrf_offline | gohumanize alone | 20 | 55.42% → 65.42% (+10.00 [0.00, 20.00]) | 0.4792 → 0.5208 (+0.0417 [0.0000, 0.0917]) | 3 → 1 |
| hybrid_rrf_offline | backoff/tenacity | 10 | 15.58% → 15.58% (+0.00 [0.00, 0.00]) | 0.4000 → 0.4000 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | gohumanize/humanize | 10 | 37.60% → 37.60% (+0.00 [0.00, 0.00]) | 0.6750 → 0.6750 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf_offline | gotoml/tomli | 10 | 19.67% → 19.67% (+0.00 [0.00, 0.00]) | 0.3333 → 0.3333 (+0.0000 [0.0000, 0.0000]) | 0 → 0 |
| hybrid_rrf | tenacity alone | 20 | 73.33% → 80.42% (+7.08 [-3.33, 20.00]) | 0.6875 → 0.7500 (+0.0625 [-0.0792, 0.2125]) | 1 → 0 |
| hybrid_rrf | backoff alone | 20 | 69.58% → 86.67% (+17.08 [0.83, 35.00]) | 0.7542 → 0.9417 (+0.1875 [0.0542, 0.3458]) | 1 → 0 |
| hybrid_rrf | tomli alone | 20 | 60.83% → 70.83% (+10.00 [-7.50, 27.50]) | 0.7042 → 0.8250 (+0.1208 [-0.0292, 0.2709]) | 2 → 1 |
| hybrid_rrf | gotoml alone | 20 | 45.00% → 67.08% (+22.08 [6.24, 39.17]) | 0.4917 → 0.7125 (+0.2208 [0.0708, 0.3833]) | 1 → 0 |
| hybrid_rrf | humanize alone | 20 | 52.83% → 60.75% (+7.92 [-8.75, 26.67]) | 0.6083 → 0.7208 (+0.1125 [-0.1000, 0.3417]) | 1 → 0 |
| hybrid_rrf | gohumanize alone | 20 | 64.50% → 80.75% (+16.25 [1.67, 31.25]) | 0.7667 → 0.8500 (+0.0833 [-0.0583, 0.2333]) | 3 → 1 |
| hybrid_rrf | backoff/tenacity | 10 | 28.33% → 40.58% (+12.25 [0.99, 22.50]) | 0.5167 → 0.7500 (+0.2333 [-0.0667, 0.5167]) | 0 → 0 |
| hybrid_rrf | gohumanize/humanize | 10 | 39.76% → 51.02% (+11.26 [-2.67, 23.60]) | 0.7833 → 0.9500 (+0.1667 [-0.0833, 0.4333]) | 0 → 0 |
| hybrid_rrf | gotoml/tomli | 10 | 31.08% → 30.10% (-0.99 [-14.89, 10.77]) | 0.5000 → 0.5333 (+0.0333 [-0.1917, 0.2500]) | 0 → 0 |

## Degradations and defects

The primary arm lost Recall@5 on 18 questions and MRR on 19. The largest losses are listed below.

| Question | Task | R@5 base → candidate | MRR base → candidate |
| --- | --- | --- | --- |
| tomli-i05 | explain_implementation | 100.00% → 0.00% | 1.000 → 0.000 |
| humanize-i02 | explain_implementation | 50.00% → 0.00% | 1.000 → 0.000 |
| humanize-i01 | explain_implementation | 100.00% → 50.00% | 1.000 → 0.333 |
| tomls-x07 | compare_projects | 50.00% → 0.00% | 0.500 → 0.000 |
| gotoml-c05 | teach_concept | 50.00% → 0.00% | 0.250 → 0.000 |
| backoff-c05 | teach_concept | 100.00% → 50.00% | 1.000 → 1.000 |
| gohumanize-c05 | teach_concept | 100.00% → 50.00% | 0.333 → 0.500 |
| humanize-a02 | explain_project_architecture | 100.00% → 66.67% | 1.000 → 1.000 |
| readable-x04 | compare_projects | 100.00% → 66.67% | 1.000 → 1.000 |
| backoff-a02 | explain_project_architecture | 66.67% → 33.33% | 1.000 → 1.000 |
| backoff-a04 | explain_project_architecture | 66.67% → 33.33% | 0.500 → 0.500 |
| humanize-c02 | teach_concept | 66.67% → 33.33% | 1.000 → 1.000 |
| tomli-a01 | explain_project_architecture | 66.67% → 33.33% | 1.000 → 1.000 |
| tenacity-a02 | explain_project_architecture | 50.00% → 25.00% | 1.000 → 0.500 |
| humanize-i04 | explain_implementation | 75.00% → 50.00% | 1.000 → 1.000 |
| retries-x10 | compare_projects | 50.00% → 25.00% | 0.333 → 1.000 |
| tomls-x03 | compare_projects | 20.00% → 0.00% | 0.250 → 0.000 |
| tomli-a05 | explain_project_architecture | 33.33% → 16.67% | 0.333 → 0.500 |
| gohumanize-a04 | explain_project_architecture | 40.00% → 40.00% | 1.000 → 0.500 |
| gohumanize-a05 | explain_project_architecture | 100.00% → 100.00% | 1.000 → 0.500 |

Both revisions returned empty results on `gohumanize-l05`, which asks for the Go definition of `english.PluralWord` at `english/words.go:29`, and `tomli-c01`, which asks about passing an open text file to `load`. The candidate's lexical, symbol and vector arms each found the Go definition in their top five. Its symbol and vector arms each found the relevant `src/tomli/_parser.py:137–146` evidence in their top five. All four candidate product retrieval arms returned empty results on both questions.

Both revisions missed the definition on `tomli-l05`. The candidate's first publication shows the use of `RE_NUMBER` in `src/tomli/_parser.py:737–752`. The requested definition is in `src/tomli/_re.py:26`, outside the returned top five.

The navigation code explains the two empty results. The path grammar treats `open` in “already-open text file” as a navigation verb and can attach `to` as the path. Retrieval then flags a conflict with the teaching task. The qualified Go fallback recognizes exact stored qualified names and receiver methods. `english.PluralWord` is a package-qualified top-level function, which falls outside those cases.

TOML comparison Recall@5 declined from 31.26% to 30.10% (−1.17 pp, paired 95% interval −15.00 to +11.00 pp). Overall comparison Recall@5 improved from 33.90% to 40.57%, with a paired interval that includes zero. Both projects appeared in the top five on 13/30 → 19/30 comparisons.

The largest Recall@5 loss was `tomli-i05`, a question about line continuation in a multiline basic string. Baseline rank 1 overlaps the gold interval at `src/tomli/_parser.py:564–582`. The four candidate results came from other intervals of that file. On the multiline literal string comparison `tomls-x07`, the baseline recovered one span on each side and the candidate recovered none.

The candidate index took 1,675.08 seconds versus 1,196.94 seconds. Its build process peaked at 1,716.7 MiB RSS versus 576.4 MiB. The candidate's official offline product and offline RRF p95s were 9.827 and 9.261 seconds.

## Offline citation detection

The official full-snapshot citation setup failed on both revisions with `FILE_LIMIT` before any controls were scored. The frozen Go TOML E commit exposes 1,080 importable files and the product accepts 1,000. The table below reports a paired diagnostic with the same scorer and six corruption types. For that one E snapshot, the diagnostic imported the six exact frozen Git blobs referenced by gold citations. It retained the commit SHA, every original source window and all other snapshots.

| Revision | Corruption | Detected | Available | Unavailable | Detection | Flagged correct | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base | overall | 2371 | 2450 | 4 | 96.78% | 0/409 | 0.00% |
| base | wrong_file | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| base | shifted_range | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| base | out_of_range | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| base | absent_quote | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| base | unrelated_lines | 326 | 405 | 4 | 80.49% | 0/409 | 0.00% |
| base | different_commit | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| candidate | overall | 2371 | 2450 | 4 | 96.78% | 0/409 | 0.00% |
| candidate | wrong_file | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| candidate | shifted_range | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| candidate | out_of_range | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| candidate | absent_quote | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |
| candidate | unrelated_lines | 326 | 405 | 4 | 80.49% | 0/409 | 0.00% |
| candidate | different_commit | 409 | 409 | 0 | 100.00% | 0/409 | 0.00% |

Both revisions missed 79 of 405 available unrelated-line corruptions. Four more had no eligible unrelated line. Both accepted all 409 correct controls.

## Candidate-only live citations

The strict stage-blind citation harness uses `gpt-6.1-terra`, low reasoning and a 2,048-token completion cap. The 12 development calibration questions produced a full-run projection of USD 1.1617. The selection contained 120/120 eligible questions. The judge scored 120, recorded 0 failures and skipped 0 eligible questions (0 outside selection and 0 selected). The 30 LOCATE questions bypassed Tutor review. This harness uses the existing funded Tutor path with local retrieval models disabled.

| Candidate-only measure | Observed | 95% interval |
| --- | --- | --- |
| Draft citation error | 8/167 (4.79%) | 1.82% to 8.23% |
| Reviewed citation error | 2/153 (1.31%) | 0.00% to 3.40% |
| Reviewed minus draft error | -3.48 pp | -6.55 to -1.02 pp |
| Supported draft citations retained | 147/159 (92.45%) | 88.27% to 96.23% |
| Scored questions with draft citations | 100/120 (83.33%) | — |
| Scored questions with reviewed citations | 93/120 (77.50%) | 70.00% to 85.00% |

The 10,000 seed-42 bootstrap draws resample complete scored questions with their draft and reviewed citation occurrences kept together.

| Task | Eligible | Selected | Scored | Failed | Skipped | Draft errors | Reviewed errors | Supported retention | Reviewed cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compare_projects | 30 | 30 | 30 | 0 | 0 | 2/50 (4.00%) | 1/46 (2.17%) | 44/48 (91.67%) | 25 |
| explain_implementation | 30 | 30 | 30 | 0 | 0 | 2/33 (6.06%) | 0/28 (0.00%) | 27/31 (87.10%) | 22 |
| explain_project_architecture | 30 | 30 | 30 | 0 | 0 | 3/56 (5.36%) | 1/52 (1.92%) | 50/53 (94.34%) | 25 |
| teach_concept | 30 | 30 | 30 | 0 | 0 | 1/28 (3.57%) | 0/27 (0.00%) | 26/27 (96.30%) | 21 |

The journal recorded 609 billed calls, 1,116,573 input tokens (0 cached) and 63,478 output tokens. Reconciled spend was **USD 1.433963** across calibration and holdout. The total cap was USD 2.00. [Terra API rates](https://openai.com/index/introducing-gpt-6-1-terra/)

| Phase | Billed calls | Input tokens | Cached input | Output tokens | USD |
| --- | --- | --- | --- | --- | --- |
| Development calibration | 45 | 85597 | 0 | 4002 | 0.105607 |
| Candidate holdout | 564 | 1030976 | 0 | 59476 | 1.328356 |

## Freshness v3

Across 60 pinned descendants, the Git histogram oracle marked 93 of 1,800 units affected.

| Revision | Strategy | TP | FP | FN | TN | Precision | Recall | F1 | Flagged correct rate | Reverify | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | file | 93 | 1243 | 0 | 464 | 6.96% | 100.00% | 13.02% | 72.82% | 1336/1800 (74.22%) | 25.78% |
| base | line_overlap | 93 | 343 | 0 | 1364 | 21.33% | 100.00% | 35.16% | 20.09% | 436/1800 (24.22%) | 75.78% |
| base | content | 93 | 343 | 0 | 1364 | 21.33% | 100.00% | 35.16% | 20.09% | 436/1800 (24.22%) | 75.78% |
| candidate | file | 93 | 1243 | 0 | 464 | 6.96% | 100.00% | 13.02% | 72.82% | 1336/1800 (74.22%) | 25.78% |
| candidate | line_overlap | 93 | 343 | 0 | 1364 | 21.33% | 100.00% | 35.16% | 20.09% | 436/1800 (24.22%) | 75.78% |
| candidate | content | 93 | 343 | 0 | 1364 | 21.33% | 100.00% | 35.16% | 20.09% | 436/1800 (24.22%) | 75.78% |

| Revision | Exact shifted remaps | Commit p50 ms | Commit p95 ms |
| --- | --- | --- | --- |
| base | 1902/1902 | 37.47 | 127.08 |
| candidate | 1902/1902 | 43.04 | 140.19 |

All three strategies produced identical decisions across revisions. Content and line overlap also agreed on every unit, including 343 false positives each. Candidate detector p95 was 13.11 ms higher in the single paired run.

| Scope | Units | Affected | Strategy | Precision | Recall | Work saved | FP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| tenacity | 300 | 0 | file | 0.00% → 0.00% | — → — | 7.00% → 7.00% | 279 → 279 |
| tenacity | 300 | 0 | line_overlap | 0.00% → 0.00% | — → — | 68.33% → 68.33% | 95 → 95 |
| tenacity | 300 | 0 | content | 0.00% → 0.00% | — → — | 68.33% → 68.33% | 95 → 95 |
| backoff | 300 | 57 | file | 22.62% → 22.62% | 100.00% → 100.00% | 16.00% → 16.00% | 195 → 195 |
| backoff | 300 | 57 | line_overlap | 31.84% → 31.84% | 100.00% → 100.00% | 40.33% → 40.33% | 122 → 122 |
| backoff | 300 | 57 | content | 31.84% → 31.84% | 100.00% → 100.00% | 40.33% → 40.33% | 122 → 122 |
| tomli | 300 | 0 | file | 0.00% → 0.00% | — → — | 6.67% → 6.67% | 280 → 280 |
| tomli | 300 | 0 | line_overlap | 0.00% → 0.00% | — → — | 96.67% → 96.67% | 10 → 10 |
| tomli | 300 | 0 | content | 0.00% → 0.00% | — → — | 96.67% → 96.67% | 10 → 10 |
| gotoml | 300 | 18 | file | 7.00% → 7.00% | 100.00% → 100.00% | 14.33% → 14.33% | 239 → 239 |
| gotoml | 300 | 18 | line_overlap | 24.00% → 24.00% | 100.00% → 100.00% | 75.00% → 75.00% | 57 → 57 |
| gotoml | 300 | 18 | content | 24.00% → 24.00% | 100.00% → 100.00% | 75.00% → 75.00% | 57 → 57 |
| humanize | 300 | 11 | file | 9.40% → 9.40% | 100.00% → 100.00% | 61.00% → 61.00% | 106 → 106 |
| humanize | 300 | 11 | line_overlap | 52.38% → 52.38% | 100.00% → 100.00% | 93.00% → 93.00% | 10 → 10 |
| humanize | 300 | 11 | content | 52.38% → 52.38% | 100.00% → 100.00% | 93.00% → 93.00% | 10 → 10 |
| gohumanize | 300 | 7 | file | 4.64% → 4.64% | 100.00% → 100.00% | 49.67% → 49.67% | 144 → 144 |
| gohumanize | 300 | 7 | line_overlap | 12.50% → 12.50% | 100.00% → 100.00% | 81.33% → 81.33% | 49 → 49 |
| gohumanize | 300 | 7 | content | 12.50% → 12.50% | 100.00% → 100.00% | 81.33% → 81.33% | 49 → 49 |
| backoff/tenacity | 600 | 57 | file | 10.73% → 10.73% | 100.00% → 100.00% | 11.50% → 11.50% | 474 → 474 |
| backoff/tenacity | 600 | 57 | line_overlap | 20.80% → 20.80% | 100.00% → 100.00% | 54.33% → 54.33% | 217 → 217 |
| backoff/tenacity | 600 | 57 | content | 20.80% → 20.80% | 100.00% → 100.00% | 54.33% → 54.33% | 217 → 217 |
| gohumanize/humanize | 600 | 18 | file | 6.72% → 6.72% | 100.00% → 100.00% | 55.33% → 55.33% | 250 → 250 |
| gohumanize/humanize | 600 | 18 | line_overlap | 23.38% → 23.38% | 100.00% → 100.00% | 87.17% → 87.17% | 59 → 59 |
| gohumanize/humanize | 600 | 18 | content | 23.38% → 23.38% | 100.00% → 100.00% | 87.17% → 87.17% | 59 → 59 |
| gotoml/tomli | 600 | 18 | file | 3.35% → 3.35% | 100.00% → 100.00% | 10.50% → 10.50% | 519 → 519 |
| gotoml/tomli | 600 | 18 | line_overlap | 21.18% → 21.18% | 100.00% → 100.00% | 85.83% → 85.83% | 67 → 67 |
| gotoml/tomli | 600 | 18 | content | 21.18% → 21.18% | 100.00% → 100.00% | 85.83% → 85.83% | 67 → 67 |
| Exclude tenacity | 1500 | 93 | file | 8.80% → 8.80% | 100.00% → 100.00% | 29.53% → 29.53% | 964 → 964 |
| Exclude tenacity | 1500 | 93 | line_overlap | 27.27% → 27.27% | 100.00% → 100.00% | 77.27% → 77.27% | 248 → 248 |
| Exclude tenacity | 1500 | 93 | content | 27.27% → 27.27% | 100.00% → 100.00% | 77.27% → 77.27% | 248 → 248 |
| Exclude backoff | 1500 | 36 | file | 3.32% → 3.32% | 100.00% → 100.00% | 27.73% → 27.73% | 1048 → 1048 |
| Exclude backoff | 1500 | 36 | line_overlap | 14.01% → 14.01% | 100.00% → 100.00% | 82.87% → 82.87% | 221 → 221 |
| Exclude backoff | 1500 | 36 | content | 14.01% → 14.01% | 100.00% → 100.00% | 82.87% → 82.87% | 221 → 221 |
| Exclude tomli | 1500 | 93 | file | 8.81% → 8.81% | 100.00% → 100.00% | 29.60% → 29.60% | 963 → 963 |
| Exclude tomli | 1500 | 93 | line_overlap | 21.83% → 21.83% | 100.00% → 100.00% | 71.60% → 71.60% | 333 → 333 |
| Exclude tomli | 1500 | 93 | content | 21.83% → 21.83% | 100.00% → 100.00% | 71.60% → 71.60% | 333 → 333 |
| Exclude gotoml | 1500 | 75 | file | 6.95% → 6.95% | 100.00% → 100.00% | 28.07% → 28.07% | 1004 → 1004 |
| Exclude gotoml | 1500 | 75 | line_overlap | 20.78% → 20.78% | 100.00% → 100.00% | 75.93% → 75.93% | 286 → 286 |
| Exclude gotoml | 1500 | 75 | content | 20.78% → 20.78% | 100.00% → 100.00% | 75.93% → 75.93% | 286 → 286 |
| Exclude humanize | 1500 | 82 | file | 6.73% → 6.73% | 100.00% → 100.00% | 18.73% → 18.73% | 1137 → 1137 |
| Exclude humanize | 1500 | 82 | line_overlap | 19.76% → 19.76% | 100.00% → 100.00% | 72.33% → 72.33% | 333 → 333 |
| Exclude humanize | 1500 | 82 | content | 19.76% → 19.76% | 100.00% → 100.00% | 72.33% → 72.33% | 333 → 333 |
| Exclude gohumanize | 1500 | 86 | file | 7.26% → 7.26% | 100.00% → 100.00% | 21.00% → 21.00% | 1099 → 1099 |
| Exclude gohumanize | 1500 | 86 | line_overlap | 22.63% → 22.63% | 100.00% → 100.00% | 74.67% → 74.67% | 294 → 294 |
| Exclude gohumanize | 1500 | 86 | content | 22.63% → 22.63% | 100.00% → 100.00% | 74.67% → 74.67% | 294 → 294 |

| Strategy | Pair range metric | Baseline range | Candidate range | Paired change range, pp |
| --- | --- | --- | --- | --- |
| file | precision | 3.35% to 10.73% | 3.35% to 10.73% | +0.00 to +0.00 |
| file | recall | 100.00% to 100.00% | 100.00% to 100.00% | +0.00 to +0.00 |
| file | work_saved | 10.50% to 55.33% | 10.50% to 55.33% | +0.00 to +0.00 |
| line_overlap | precision | 20.80% to 23.38% | 20.80% to 23.38% | +0.00 to +0.00 |
| line_overlap | recall | 100.00% to 100.00% | 100.00% to 100.00% | +0.00 to +0.00 |
| line_overlap | work_saved | 54.33% to 87.17% | 54.33% to 87.17% | +0.00 to +0.00 |
| content | precision | 20.80% to 23.38% | 20.80% to 23.38% | +0.00 to +0.00 |
| content | recall | 100.00% to 100.00% | 100.00% to 100.00% | +0.00 to +0.00 |
| content | work_saved | 54.33% to 87.17% | 54.33% to 87.17% | +0.00 to +0.00 |

## Retained evidence and dataset retirement

The [run metadata](run-metadata.json) links the measurements to the clean revision worktrees, model pins, phase timings and artifact digests. The accompanying archives retain ranked spans, citation corruption controls, timing, freshness decisions and candidate grading and billing records.

Holdout v3 becomes development data with this publication. A subsequent independent headline requires a newly frozen set.
