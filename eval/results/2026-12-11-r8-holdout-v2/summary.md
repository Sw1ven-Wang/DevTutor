# Round 8 frozen holdout-v2 evaluation

Freeze 155720163ecc7de092b0b4bb2234669c9b11e603 at 2026-12-12 03:01:38 UTC. Merge 8a2413011f20d03fa74df5fb9df0b4db6b732b7a preserved that commit as its second parent. Both frozen digests passed before the first invocation at 04:13:25 UTC. The author performed the preregistered semantic review. Independent human review remained pending at freeze.

| Frozen file | SHA-256 |
| --- | --- |
| public-source-holdout-v2.json | 863ca406464703168d80eeae1bf193b90baa883f935ec961bc4076ab67035a99 |
| freshness-v2.json | 3168241e03fac9ab8fc032bd8edbbfcc4ddf4899cc2eb52f9570ed5a341b50cc |

Baseline f0952973af7d4d65447023fe65af07cc47740480. Candidate 327c2cce3d3b8b235246570464c0013ecc3fc19f. The official paired execution window after the operator confirmation was 2026-12-12T04:36:45Z through 2026-12-12T07:08:31Z. Timing repetitions and paid live citations were subsequently skipped by coordinator decision.

The initial attempts returned LICENSE_REVIEW for the pinned golang-lru snapshots under MPL-2.0. Harness commit 50886cee3d3c8576489d721cf0ec9806fec058df set rights_confirmed only for repositories outside the product allowlist in the private evaluation workspace. The frozen input uses this confirmation for golru (hashicorp/golang-lru) alone. Both worktrees used the same harness. The license allowlist, product code, and frozen files were unchanged.

The shared read-only checkpoint indexed 1427 publications. Python 3.12, FastEmbed 0.9.1, ONNX Runtime 1.32.0 and SQLite ran on one logical CPU of an Intel Core i9-14900K. Each retrieval process used one worker, one numerical thread, and the same dummy-text model warm-up before headline timing. The model revisions were aa8f8b060edb00e03bfdd08813a2949946c8ba55 for BGE and a09144355adeed5f58c8ed011d209bf8ee5a1fec for MiniLM.

The SQLite backup initially required WAL sidecars to open inside the sealed directory. The checkpoint was converted to DELETE journal mode, verified, and sealed before either revision scored a query.

| Repository | Indexed publications |
| --- | --- |
| pydotenv | 213 |
| godotenv | 77 |
| cachetools | 406 |
| golru | 229 |
| pysemver | 266 |
| gosemver | 236 |

Per-question holdout-v2 results have since been inspected for failure analysis. The set becomes development data after this publication.

## Publication outcomes

Retrieval score order is Recall@5, Recall@10, MRR and nDCG@10 for the four-value rows. The two-value task rows show Recall@5 and MRR. Timing rows show p50 and p95 seconds.

| Frozen holdout-v2 outcome | N | Before | After | Δ / 95% interval |
| --- | --- | --- | --- | --- |
| Hybrid rerank | 150 | 39.78% / 39.78% / 0.4428 / 0.3640 | 44.49% / 44.49% / 0.5061 / 0.4164 | +4.71 [1.06, 8.45] / +4.71 [1.06, 8.45] / +0.0633 [0.0278, 0.1011] / +0.0525 [0.0243, 0.0828] |
| Hybrid locate_symbol | 30 | 76.67% / 0.7667 | 76.67% / 0.7667 | +0.00 [0.00, 0.00] / +0.0000 [0.0000, 0.0000] |
| Hybrid teach_concept | 30 | 26.33% / 0.2694 | 30.11% / 0.3972 | +3.78 [-6.89, 14.44] / +0.1278 [0.0278, 0.2444] |
| Hybrid explain_project_architecture | 30 | 41.50% / 0.4639 | 45.00% / 0.5139 | +3.50 [-0.67, 9.17] / +0.0500 [0.0000, 0.1167] |
| Hybrid explain_implementation | 30 | 44.67% / 0.4861 | 54.39% / 0.5444 | +9.72 [-3.33, 23.61] / +0.0583 [-0.0472, 0.1667] |
| Hybrid compare_projects | 30 | 9.71% / 0.2278 | 16.27% / 0.3083 | +6.56 [1.94, 12.39] / +0.0806 [-0.0083, 0.1833] |
| Hybrid rerank timing | 150 | 9.013 / 22.451 | 6.807 / 18.572 | -2.206 [-2.736, -1.857] / -3.879 [-4.236, -2.306] |
| Product offline | 150 | 35.30% / 35.30% / 0.3900 / 0.3234 | 35.30% / 35.30% / 0.3900 / 0.3234 | +0.00 [0.00, 0.00] / +0.00 [0.00, 0.00] / +0.0000 [0.0000, 0.0000] / +0.0000 [0.0000, 0.0000] |
| Product offline timing | 150 | 3.877 / 11.035 | 3.172 / 8.583 | -0.705 [-1.160, -0.630] / -2.452 [-2.625, -2.264] |
| Offline corruptions detected / available | All | 2439/2537 (96.14%) | 2439/2537 (96.14%) | +0 detections |
| Unavailable corruption controls | All | 1 | 1 | +0 |
| Correct controls rejected / controls | All | 0/423 (0.00%) | 0/423 (0.00%) | +0 rejections |
| Live eligible / scored / failed / skipped | 120 | Candidate only | 120 / 0 / 0 / 120 | Coordinator decision |
| Draft errors / draft citations | Scored | Candidate only | Skipped | Coordinator decision |
| Reviewed errors / reviewed citations | Scored | Candidate only | Skipped | Coordinator decision |
| Supported draft citations retained | Scored | Candidate only | Skipped | Coordinator decision |
| Draft cited questions | Scored | Candidate only | Skipped | Coordinator decision |
| Reviewed cited questions | Scored | Candidate only | Skipped | Coordinator decision |
| Live calls / input tokens / output tokens / USD | All | Candidate only | 0 / 0 / 0 / 0.00 | Coordinator decision |

### Question-level degradations

Hybrid rerank gained 25 gold spans and lost 7. Recall@5 declined on 5 questions and MRR declined on 6. Hybrid RRF gained 22 spans and lost 6, with Recall@5 declines on 2 questions and an MRR decline on 1.

| Question with lower hybrid-rerank recall | Baseline Recall@5 | Candidate Recall@5 |
| --- | --- | --- |
| pydotenv-c03 | 40.00% | 20.00% |
| cachetools-i04 | 100.00% | 0.00% |
| golru-c04 | 100.00% | 0.00% |
| golru-a05 | 40.00% | 20.00% |
| pysemver-i04 | 25.00% | 0.00% |

## Retrieval arms and tasks

Each cell shows baseline → candidate followed by candidate minus baseline and its paired 95% interval. Recall deltas are percentage points. Timing deltas are seconds. Score deltas use the existing rank scorer's units. The percentile bootstrap uses 10,000 paired question resamples within task with seed 42.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 s | p95 s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | Overall | 150 | 19.29% → 19.29% (+0.00 [0.00, 0.00]) | 28.36% → 28.36% (+0.00 [0.00, 0.00]) | 0.2217 → 0.2217 (+0.0000 [0.0000, 0.0000]) | 0.1826 → 0.1826 (+0.0000 [0.0000, 0.0000]) | 1.866 → 1.908 (+0.043 [-0.001, 0.081]) | 2.942 → 3.045 (+0.102 [-0.005, 0.128]) |
| lexical | locate_symbol | 30 | 40.00% → 40.00% (+0.00 [0.00, 0.00]) | 46.67% → 46.67% (+0.00 [0.00, 0.00]) | 0.2800 → 0.2800 (+0.0000 [0.0000, 0.0000]) | 0.3100 → 0.3100 (+0.0000 [0.0000, 0.0000]) | 1.824 → 1.831 (+0.007 [-0.019, 0.092]) | 2.470 → 2.519 (+0.049 [-0.028, 0.158]) |
| lexical | teach_concept | 30 | 14.44% → 14.44% (+0.00 [0.00, 0.00]) | 25.56% → 25.56% (+0.00 [0.00, 0.00]) | 0.2392 → 0.2392 (+0.0000 [0.0000, 0.0000]) | 0.1648 → 0.1648 (+0.0000 [0.0000, 0.0000]) | 1.843 → 1.842 (-0.001 [-0.050, 0.050]) | 2.448 → 2.502 (+0.054 [0.017, 0.087]) |
| lexical | explain_project_architecture | 30 | 23.17% → 23.17% (+0.00 [0.00, 0.00]) | 38.28% → 38.28% (+0.00 [0.00, 0.00]) | 0.2514 → 0.2514 (+0.0000 [0.0000, 0.0000]) | 0.2278 → 0.2278 (+0.0000 [0.0000, 0.0000]) | 1.823 → 1.846 (+0.023 [-0.039, 0.108]) | 2.494 → 2.545 (+0.051 [-0.066, 0.179]) |
| lexical | explain_implementation | 30 | 12.50% → 12.50% (+0.00 [0.00, 0.00]) | 20.83% → 20.83% (+0.00 [0.00, 0.00]) | 0.1982 → 0.1982 (+0.0000 [0.0000, 0.0000]) | 0.1385 → 0.1385 (+0.0000 [0.0000, 0.0000]) | 1.816 → 1.834 (+0.018 [-0.035, 0.045]) | 2.631 → 2.525 (-0.106 [-0.242, 0.064]) |
| lexical | compare_projects | 30 | 6.35% → 6.35% (+0.00 [0.00, 0.00]) | 10.46% → 10.46% (+0.00 [0.00, 0.00]) | 0.1398 → 0.1398 (+0.0000 [0.0000, 0.0000]) | 0.0718 → 0.0718 (+0.0000 [0.0000, 0.0000]) | 2.759 → 2.774 (+0.015 [-0.024, 0.096]) | 3.060 → 3.100 (+0.040 [-0.011, 0.188]) |
| symbol | Overall | 150 | 41.28% → 41.28% (+0.00 [0.00, 0.00]) | 44.68% → 44.68% (+0.00 [0.00, 0.00]) | 0.4770 → 0.4770 (+0.0000 [0.0000, 0.0000]) | 0.3941 → 0.3941 (+0.0000 [0.0000, 0.0000]) | 0.247 → 0.252 (+0.005 [0.003, 0.006]) | 0.272 → 0.262 (-0.010 [-0.032, 0.040]) |
| symbol | locate_symbol | 30 | 96.67% → 96.67% (+0.00 [0.00, 0.00]) | 96.67% → 96.67% (+0.00 [0.00, 0.00]) | 0.9667 → 0.9667 (+0.0000 [0.0000, 0.0000]) | 0.9667 → 0.9667 (+0.0000 [0.0000, 0.0000]) | 0.244 → 0.250 (+0.006 [0.005, 0.010]) | 0.252 → 0.257 (+0.005 [0.002, 0.009]) |
| symbol | teach_concept | 30 | 22.22% → 22.22% (+0.00 [0.00, 0.00]) | 26.11% → 26.11% (+0.00 [0.00, 0.00]) | 0.2287 → 0.2287 (+0.0000 [0.0000, 0.0000]) | 0.1798 → 0.1798 (+0.0000 [0.0000, 0.0000]) | 0.247 → 0.250 (+0.003 [0.001, 0.006]) | 0.272 → 0.261 (-0.011 [-0.058, 0.041]) |
| symbol | explain_project_architecture | 30 | 30.56% → 30.56% (+0.00 [0.00, 0.00]) | 33.61% → 33.61% (+0.00 [0.00, 0.00]) | 0.4751 → 0.4751 (+0.0000 [0.0000, 0.0000]) | 0.3283 → 0.3283 (+0.0000 [0.0000, 0.0000]) | 0.245 → 0.252 (+0.007 [0.003, 0.010]) | 0.274 → 0.260 (-0.015 [-0.051, 0.012]) |
| symbol | explain_implementation | 30 | 39.44% → 39.44% (+0.00 [0.00, 0.00]) | 46.11% → 46.11% (+0.00 [0.00, 0.00]) | 0.4034 → 0.4034 (+0.0000 [0.0000, 0.0000]) | 0.3105 → 0.3105 (+0.0000 [0.0000, 0.0000]) | 0.246 → 0.252 (+0.006 [0.001, 0.010]) | 0.254 → 0.291 (+0.037 [-0.008, 0.067]) |
| symbol | compare_projects | 30 | 17.53% → 17.53% (+0.00 [0.00, 0.00]) | 20.92% → 20.92% (+0.00 [0.00, 0.00]) | 0.3110 → 0.3110 (+0.0000 [0.0000, 0.0000]) | 0.1852 → 0.1852 (+0.0000 [0.0000, 0.0000]) | 0.256 → 0.255 (-0.001 [-0.003, 0.002]) | 0.270 → 0.294 (+0.024 [-0.066, 0.057]) |
| vector | Overall | 150 | 38.70% → 38.70% (+0.00 [0.00, 0.00]) | 51.04% → 51.04% (+0.00 [0.00, 0.00]) | 0.3674 → 0.3674 (+0.0000 [0.0000, 0.0000]) | 0.3402 → 0.3402 (+0.0000 [0.0000, 0.0000]) | 1.955 → 1.973 (+0.017 [-0.022, 0.055]) | 3.082 → 3.154 (+0.072 [0.015, 0.192]) |
| vector | locate_symbol | 30 | 60.00% → 60.00% (+0.00 [0.00, 0.00]) | 70.00% → 70.00% (+0.00 [0.00, 0.00]) | 0.3754 → 0.3754 (+0.0000 [0.0000, 0.0000]) | 0.4405 → 0.4405 (+0.0000 [0.0000, 0.0000]) | 1.866 → 1.898 (+0.032 [-0.031, 0.097]) | 2.504 → 2.494 (-0.010 [-0.065, 0.152]) |
| vector | teach_concept | 30 | 29.00% → 29.00% (+0.00 [0.00, 0.00]) | 46.89% → 46.89% (+0.00 [0.00, 0.00]) | 0.2725 → 0.2725 (+0.0000 [0.0000, 0.0000]) | 0.2826 → 0.2826 (+0.0000 [0.0000, 0.0000]) | 1.899 → 1.887 (-0.012 [-0.087, 0.085]) | 2.506 → 2.625 (+0.119 [0.026, 0.188]) |
| vector | explain_project_architecture | 30 | 42.67% → 42.67% (+0.00 [0.00, 0.00]) | 51.78% → 51.78% (+0.00 [0.00, 0.00]) | 0.4206 → 0.4206 (+0.0000 [0.0000, 0.0000]) | 0.3636 → 0.3636 (+0.0000 [0.0000, 0.0000]) | 1.886 → 1.924 (+0.037 [-0.033, 0.121]) | 2.556 → 2.567 (+0.011 [-0.102, 0.098]) |
| vector | explain_implementation | 30 | 49.11% → 49.11% (+0.00 [0.00, 0.00]) | 64.94% → 64.94% (+0.00 [0.00, 0.00]) | 0.4950 → 0.4950 (+0.0000 [0.0000, 0.0000]) | 0.4493 → 0.4493 (+0.0000 [0.0000, 0.0000]) | 1.845 → 1.913 (+0.068 [-0.057, 0.111]) | 2.497 → 2.589 (+0.092 [0.003, 0.180]) |
| vector | compare_projects | 30 | 12.72% → 12.72% (+0.00 [0.00, 0.00]) | 21.58% → 21.58% (+0.00 [0.00, 0.00]) | 0.2737 → 0.2737 (+0.0000 [0.0000, 0.0000]) | 0.1652 → 0.1652 (+0.0000 [0.0000, 0.0000]) | 2.868 → 2.919 (+0.050 [-0.054, 0.262]) | 3.252 → 3.313 (+0.061 [-0.058, 0.272]) |
| product_offline | Overall | 150 | 35.30% → 35.30% (+0.00 [0.00, 0.00]) | 35.30% → 35.30% (+0.00 [0.00, 0.00]) | 0.3900 → 0.3900 (+0.0000 [0.0000, 0.0000]) | 0.3234 → 0.3234 (+0.0000 [0.0000, 0.0000]) | 3.877 → 3.172 (-0.705 [-1.160, -0.630]) | 11.035 → 8.583 (-2.452 [-2.625, -2.264]) |
| product_offline | locate_symbol | 30 | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 3.232 → 2.843 (-0.388 [-1.017, -0.294]) | 6.022 → 4.884 (-1.138 [-1.228, -0.958]) |
| product_offline | teach_concept | 30 | 33.83% → 33.83% (+0.00 [0.00, 0.00]) | 33.83% → 33.83% (+0.00 [0.00, 0.00]) | 0.3750 → 0.3750 (+0.0000 [0.0000, 0.0000]) | 0.2833 → 0.2833 (+0.0000 [0.0000, 0.0000]) | 3.670 → 3.123 (-0.547 [-1.211, -0.507]) | 6.834 → 5.135 (-1.699 [-1.902, -1.445]) |
| product_offline | explain_project_architecture | 30 | 34.72% → 34.72% (+0.00 [0.00, 0.00]) | 34.72% → 34.72% (+0.00 [0.00, 0.00]) | 0.3639 → 0.3639 (+0.0000 [0.0000, 0.0000]) | 0.2769 → 0.2769 (+0.0000 [0.0000, 0.0000]) | 3.710 → 3.051 (-0.658 [-1.163, -0.561]) | 6.827 → 5.113 (-1.713 [-1.975, -1.646]) |
| product_offline | explain_implementation | 30 | 25.28% → 25.28% (+0.00 [0.00, 0.00]) | 25.28% → 25.28% (+0.00 [0.00, 0.00]) | 0.2889 → 0.2889 (+0.0000 [0.0000, 0.0000]) | 0.2239 → 0.2239 (+0.0000 [0.0000, 0.0000]) | 3.824 → 3.091 (-0.733 [-1.481, -0.598]) | 6.815 → 5.053 (-1.761 [-1.878, -1.584]) |
| product_offline | compare_projects | 30 | 6.02% → 6.02% (+0.00 [0.00, 0.00]) | 6.02% → 6.02% (+0.00 [0.00, 0.00]) | 0.1556 → 0.1556 (+0.0000 [0.0000, 0.0000]) | 0.0660 → 0.0660 (+0.0000 [0.0000, 0.0000]) | 9.146 → 6.620 (-2.526 [-2.652, -1.570]) | 11.274 → 9.002 (-2.272 [-2.671, -1.624]) |
| hybrid_rrf_offline | Overall | 150 | 31.64% → 31.64% (+0.00 [0.00, 0.00]) | 31.64% → 31.64% (+0.00 [0.00, 0.00]) | 0.3578 → 0.3578 (+0.0000 [0.0000, 0.0000]) | 0.3001 → 0.3001 (+0.0000 [0.0000, 0.0000]) | 3.848 → 3.154 (-0.695 [-1.190, -0.599]) | 11.057 → 7.574 (-3.483 [-3.603, -2.674]) |
| hybrid_rrf_offline | locate_symbol | 30 | 63.33% → 63.33% (+0.00 [0.00, 0.00]) | 63.33% → 63.33% (+0.00 [0.00, 0.00]) | 0.5833 → 0.5833 (+0.0000 [0.0000, 0.0000]) | 0.5964 → 0.5964 (+0.0000 [0.0000, 0.0000]) | 3.272 → 2.854 (-0.419 [-0.856, -0.282]) | 6.132 → 4.824 (-1.309 [-1.416, -0.972]) |
| hybrid_rrf_offline | teach_concept | 30 | 20.00% → 20.00% (+0.00 [0.00, 0.00]) | 20.00% → 20.00% (+0.00 [0.00, 0.00]) | 0.2167 → 0.2167 (+0.0000 [0.0000, 0.0000]) | 0.1887 → 0.1887 (+0.0000 [0.0000, 0.0000]) | 3.716 → 3.057 (-0.659 [-1.231, -0.567]) | 6.876 → 5.303 (-1.573 [-1.898, 0.053]) |
| hybrid_rrf_offline | explain_project_architecture | 30 | 34.83% → 34.83% (+0.00 [0.00, 0.00]) | 34.83% → 34.83% (+0.00 [0.00, 0.00]) | 0.4500 → 0.4500 (+0.0000 [0.0000, 0.0000]) | 0.3258 → 0.3258 (+0.0000 [0.0000, 0.0000]) | 3.694 → 3.067 (-0.627 [-1.139, -0.538]) | 7.129 → 5.188 (-1.941 [-2.085, -1.764]) |
| hybrid_rrf_offline | explain_implementation | 30 | 29.39% → 29.39% (+0.00 [0.00, 0.00]) | 29.39% → 29.39% (+0.00 [0.00, 0.00]) | 0.3056 → 0.3056 (+0.0000 [0.0000, 0.0000]) | 0.2658 → 0.2658 (+0.0000 [0.0000, 0.0000]) | 3.686 → 3.083 (-0.603 [-1.291, -0.534]) | 7.029 → 5.134 (-1.895 [-2.081, -1.683]) |
| hybrid_rrf_offline | compare_projects | 30 | 10.65% → 10.65% (+0.00 [0.00, 0.00]) | 10.65% → 10.65% (+0.00 [0.00, 0.00]) | 0.2333 → 0.2333 (+0.0000 [0.0000, 0.0000]) | 0.1237 → 0.1237 (+0.0000 [0.0000, 0.0000]) | 9.118 → 5.716 (-3.402 [-3.516, -2.134]) | 11.450 → 7.931 (-3.519 [-4.230, -3.096]) |
| hybrid_rrf | Overall | 150 | 38.89% → 44.01% (+5.13 [2.50, 8.11]) | 38.89% → 44.01% (+5.13 [2.50, 8.11]) | 0.4189 → 0.4906 (+0.0717 [0.0400, 0.1067]) | 0.3510 → 0.4085 (+0.0575 [0.0320, 0.0855]) | 7.243 → 5.432 (-1.811 [-2.954, -1.610]) | 20.773 → 14.706 (-6.067 [-6.362, -5.144]) |
| hybrid_rrf | locate_symbol | 30 | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 6.360 → 5.175 (-1.184 [-2.345, -1.089]) | 11.979 → 8.390 (-3.589 [-4.411, -3.199]) |
| hybrid_rrf | teach_concept | 30 | 25.67% → 33.44% (+7.78 [1.11, 16.67]) | 25.67% → 33.44% (+7.78 [1.11, 16.67]) | 0.2528 → 0.3917 (+0.1389 [0.0333, 0.2667]) | 0.2013 → 0.2914 (+0.0901 [0.0204, 0.1823]) | 6.889 → 5.364 (-1.526 [-2.786, -1.283]) | 12.967 → 8.916 (-4.051 [-4.204, -3.782]) |
| hybrid_rrf | explain_project_architecture | 30 | 36.28% → 38.94% (+2.67 [-2.17, 8.33]) | 36.28% → 38.94% (+2.67 [-2.17, 8.33]) | 0.3750 → 0.4528 (+0.0778 [0.0167, 0.1500]) | 0.2910 → 0.3484 (+0.0574 [0.0021, 0.1223]) | 6.949 → 5.169 (-1.780 [-2.844, -1.500]) | 13.085 → 8.906 (-4.179 [-4.817, -3.375]) |
| hybrid_rrf | explain_implementation | 30 | 44.67% → 55.22% (+10.56 [2.22, 21.11]) | 44.67% → 55.22% (+10.56 [2.22, 21.11]) | 0.4861 → 0.5667 (+0.0806 [0.0194, 0.1639]) | 0.3866 → 0.4658 (+0.0792 [0.0168, 0.1629]) | 6.932 → 5.134 (-1.798 [-2.861, -1.487]) | 12.741 → 8.525 (-4.216 [-4.323, -3.933]) |
| hybrid_rrf | compare_projects | 30 | 11.15% → 15.79% (+4.64 [1.11, 8.89]) | 11.15% → 15.79% (+4.64 [1.11, 8.89]) | 0.2139 → 0.2750 (+0.0611 [-0.0111, 0.1389]) | 0.1095 → 0.1702 (+0.0606 [0.0156, 0.1159]) | 16.828 → 11.671 (-5.157 [-5.731, -3.756]) | 21.454 → 15.529 (-5.925 [-6.489, -5.325]) |
| hybrid_rerank | Overall | 150 | 39.78% → 44.49% (+4.71 [1.06, 8.45]) | 39.78% → 44.49% (+4.71 [1.06, 8.45]) | 0.4428 → 0.5061 (+0.0633 [0.0278, 0.1011]) | 0.3640 → 0.4164 (+0.0525 [0.0243, 0.0828]) | 9.013 → 6.807 (-2.206 [-2.736, -1.857]) | 22.451 → 18.572 (-3.879 [-4.236, -2.306]) |
| hybrid_rerank | locate_symbol | 30 | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 76.67% → 76.67% (+0.00 [0.00, 0.00]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 0.7667 → 0.7667 (+0.0000 [0.0000, 0.0000]) | 6.499 → 5.669 (-0.830 [-1.672, -0.781]) | 12.240 → 8.574 (-3.666 [-3.863, -2.328]) |
| hybrid_rerank | teach_concept | 30 | 26.33% → 30.11% (+3.78 [-6.89, 14.44]) | 26.33% → 30.11% (+3.78 [-6.89, 14.44]) | 0.2694 → 0.3972 (+0.1278 [0.0278, 0.2444]) | 0.2113 → 0.2797 (+0.0684 [-0.0120, 0.1633]) | 9.368 → 6.365 (-3.003 [-3.968, -2.376]) | 15.117 → 9.160 (-5.957 [-6.177, -4.673]) |
| hybrid_rerank | explain_project_architecture | 30 | 41.50% → 45.00% (+3.50 [-0.67, 9.17]) | 41.50% → 45.00% (+3.50 [-0.67, 9.17]) | 0.4639 → 0.5139 (+0.0500 [0.0000, 0.1167]) | 0.3497 → 0.3956 (+0.0459 [0.0052, 0.0958]) | 8.852 → 7.325 (-1.527 [-2.738, -1.017]) | 14.904 → 11.573 (-3.331 [-3.898, -2.875]) |
| hybrid_rerank | explain_implementation | 30 | 44.67% → 54.39% (+9.72 [-3.33, 23.61]) | 44.67% → 54.39% (+9.72 [-3.33, 23.61]) | 0.4861 → 0.5444 (+0.0583 [-0.0472, 0.1667]) | 0.3866 → 0.4588 (+0.0721 [-0.0165, 0.1710]) | 7.004 → 6.310 (-0.694 [-1.714, -0.339]) | 13.282 → 9.905 (-3.378 [-3.557, -2.540]) |
| hybrid_rerank | compare_projects | 30 | 9.71% → 16.27% (+6.56 [1.94, 12.39]) | 9.71% → 16.27% (+6.56 [1.94, 12.39]) | 0.2278 → 0.3083 (+0.0806 [-0.0083, 0.1833]) | 0.1056 → 0.1814 (+0.0758 [0.0233, 0.1432]) | 19.939 → 15.744 (-4.195 [-4.657, -2.308]) | 22.803 → 19.165 (-3.638 [-4.131, -3.211]) |

## Offline citation controls

| Corruption | Before detected/available / unavailable | After |
| --- | --- | --- |
| wrong_file | 423/423 / 0 | 423/423 / 0 |
| shifted_range | 423/423 / 0 | 423/423 / 0 |
| out_of_range | 423/423 / 0 | 423/423 / 0 |
| absent_quote | 423/423 / 0 | 423/423 / 0 |
| unrelated_lines | 324/422 / 1 | 324/422 / 1 |
| different_commit | 423/423 / 0 | 423/423 / 0 |

## Live citations

The coordinator skipped the candidate-only live evaluation. All 120 eligible questions were skipped, including 30 for each eligible task. The dry run and paid pass were cancelled before launch. Paid calls and spend were zero.

| Task | Eligible | Scored | Failed | Skipped |
| --- | --- | --- | --- | --- |
| teach_concept | 30 | 0 | 0 | 30 |
| explain_project_architecture | 30 | 0 | 0 | 30 |
| explain_implementation | 30 | 0 | 0 | 30 |
| compare_projects | 30 | 0 | 0 | 30 |

## Freshness-v2

Both revisions evaluated 1,800 units on 60 descendant commits. The frozen oracle marked 343 units affected. Content mapping eliminated ten false positives and recovered seven additional exact shifted mappings. All ten decision changes come from the same python-semver question across its ten targets. Omitting python-semver removes the measured precision and work-saved gains. Line overlap also recovered all affected units with zero false positives on this fixture.

| Strategy | TP/FP/FN/TN before | After | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| File | 343/1164/0/293 | 343/1164/0/293 | 22.76% → 22.76% | 100.00% → 100.00% | 37.08% → 37.08% |
| Line overlap | 343/0/0/1457 | 343/0/0/1457 | 100.00% → 100.00% | 100.00% → 100.00% | 100.00% → 100.00% |
| Content | 343/10/0/1447 | 343/0/0/1457 | 97.17% → 100.00% | 100.00% → 100.00% | 98.56% → 100.00% |

| Strategy | False rejection rate | Reverify units | Work saved |
| --- | --- | --- | --- |
| File | 79.89% → 79.89% | 1507 → 1507 | 16.28% → 16.28% |
| Line overlap | 0.00% → 0.00% | 343 → 343 | 80.94% → 80.94% |
| Content | 0.69% → 0.00% | 353 → 343 | 80.39% → 80.94% |

| Outcome | N | Before | After | Δ |
| --- | --- | --- | --- | --- |
| Exact remaps / intact shifted spans | 1706 | 1699/1706 | 1706/1706 | +7 |
| p50 / p95 ms per commit | 60 | 37.70 / 70.99 | 35.71 / 77.98 | -1.98 / +6.99 |

Freshness p95 increased by 6.99 ms on the single paired pass.

### By repository

| Repository | Units | Strategy | TP/FP/FN/TN before | After | Precision | Recall | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cachetools | 300 | File | 15/230/0/55 | 15/230/0/55 | 6.12% → 6.12% | 100.00% → 100.00% | 18.33% → 18.33% |
| cachetools | 300 | Line overlap | 15/0/0/285 | 15/0/0/285 | 100.00% → 100.00% | 100.00% → 100.00% | 95.00% → 95.00% |
| cachetools | 300 | Content | 15/0/0/285 | 15/0/0/285 | 100.00% → 100.00% | 100.00% → 100.00% | 95.00% → 95.00% |
| godotenv | 300 | File | 75/177/0/48 | 75/177/0/48 | 29.76% → 29.76% | 100.00% → 100.00% | 16.00% → 16.00% |
| godotenv | 300 | Line overlap | 75/0/0/225 | 75/0/0/225 | 100.00% → 100.00% | 100.00% → 100.00% | 75.00% → 75.00% |
| godotenv | 300 | Content | 75/0/0/225 | 75/0/0/225 | 100.00% → 100.00% | 100.00% → 100.00% | 75.00% → 75.00% |
| golru | 300 | File | 30/194/0/76 | 30/194/0/76 | 13.39% → 13.39% | 100.00% → 100.00% | 25.33% → 25.33% |
| golru | 300 | Line overlap | 30/0/0/270 | 30/0/0/270 | 100.00% → 100.00% | 100.00% → 100.00% | 90.00% → 90.00% |
| golru | 300 | Content | 30/0/0/270 | 30/0/0/270 | 100.00% → 100.00% | 100.00% → 100.00% | 90.00% → 90.00% |
| gosemver | 300 | File | 110/162/0/28 | 110/162/0/28 | 40.44% → 40.44% | 100.00% → 100.00% | 9.33% → 9.33% |
| gosemver | 300 | Line overlap | 110/0/0/190 | 110/0/0/190 | 100.00% → 100.00% | 100.00% → 100.00% | 63.33% → 63.33% |
| gosemver | 300 | Content | 110/0/0/190 | 110/0/0/190 | 100.00% → 100.00% | 100.00% → 100.00% | 63.33% → 63.33% |
| pydotenv | 300 | File | 60/194/0/46 | 60/194/0/46 | 23.62% → 23.62% | 100.00% → 100.00% | 15.33% → 15.33% |
| pydotenv | 300 | Line overlap | 60/0/0/240 | 60/0/0/240 | 100.00% → 100.00% | 100.00% → 100.00% | 80.00% → 80.00% |
| pydotenv | 300 | Content | 60/0/0/240 | 60/0/0/240 | 100.00% → 100.00% | 100.00% → 100.00% | 80.00% → 80.00% |
| pysemver | 300 | File | 53/207/0/40 | 53/207/0/40 | 20.38% → 20.38% | 100.00% → 100.00% | 13.33% → 13.33% |
| pysemver | 300 | Line overlap | 53/0/0/247 | 53/0/0/247 | 100.00% → 100.00% | 100.00% → 100.00% | 82.33% → 82.33% |
| pysemver | 300 | Content | 53/10/0/237 | 53/0/0/247 | 84.13% → 100.00% | 100.00% → 100.00% | 79.00% → 82.33% |

### Leave one repository out

Each stratum drops the named repository's units, including its own side of comparisons.

| Omitted repository | Units | Strategy | TP/FP/FN/TN before | After | Precision | Recall | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cachetools | 1500 | File | 328/934/0/238 | 328/934/0/238 | 25.99% → 25.99% | 100.00% → 100.00% | 15.87% → 15.87% |
| cachetools | 1500 | Line overlap | 328/0/0/1172 | 328/0/0/1172 | 100.00% → 100.00% | 100.00% → 100.00% | 78.13% → 78.13% |
| cachetools | 1500 | Content | 328/10/0/1162 | 328/0/0/1172 | 97.04% → 100.00% | 100.00% → 100.00% | 77.47% → 78.13% |
| godotenv | 1500 | File | 268/987/0/245 | 268/987/0/245 | 21.35% → 21.35% | 100.00% → 100.00% | 16.33% → 16.33% |
| godotenv | 1500 | Line overlap | 268/0/0/1232 | 268/0/0/1232 | 100.00% → 100.00% | 100.00% → 100.00% | 82.13% → 82.13% |
| godotenv | 1500 | Content | 268/10/0/1222 | 268/0/0/1232 | 96.40% → 100.00% | 100.00% → 100.00% | 81.47% → 82.13% |
| golru | 1500 | File | 313/970/0/217 | 313/970/0/217 | 24.40% → 24.40% | 100.00% → 100.00% | 14.47% → 14.47% |
| golru | 1500 | Line overlap | 313/0/0/1187 | 313/0/0/1187 | 100.00% → 100.00% | 100.00% → 100.00% | 79.13% → 79.13% |
| golru | 1500 | Content | 313/10/0/1177 | 313/0/0/1187 | 96.90% → 100.00% | 100.00% → 100.00% | 78.47% → 79.13% |
| gosemver | 1500 | File | 233/1002/0/265 | 233/1002/0/265 | 18.87% → 18.87% | 100.00% → 100.00% | 17.67% → 17.67% |
| gosemver | 1500 | Line overlap | 233/0/0/1267 | 233/0/0/1267 | 100.00% → 100.00% | 100.00% → 100.00% | 84.47% → 84.47% |
| gosemver | 1500 | Content | 233/10/0/1257 | 233/0/0/1267 | 95.88% → 100.00% | 100.00% → 100.00% | 83.80% → 84.47% |
| pydotenv | 1500 | File | 283/970/0/247 | 283/970/0/247 | 22.59% → 22.59% | 100.00% → 100.00% | 16.47% → 16.47% |
| pydotenv | 1500 | Line overlap | 283/0/0/1217 | 283/0/0/1217 | 100.00% → 100.00% | 100.00% → 100.00% | 81.13% → 81.13% |
| pydotenv | 1500 | Content | 283/10/0/1207 | 283/0/0/1217 | 96.59% → 100.00% | 100.00% → 100.00% | 80.47% → 81.13% |
| pysemver | 1500 | File | 290/957/0/253 | 290/957/0/253 | 23.26% → 23.26% | 100.00% → 100.00% | 16.87% → 16.87% |
| pysemver | 1500 | Line overlap | 290/0/0/1210 | 290/0/0/1210 | 100.00% → 100.00% | 100.00% → 100.00% | 80.67% → 80.67% |
| pysemver | 1500 | Content | 290/0/0/1210 | 290/0/0/1210 | 100.00% → 100.00% | 100.00% → 100.00% | 80.67% → 80.67% |

### Changed unit decisions

| Unit | Path | Prior mapping | Candidate mapping | Candidate lines |
| --- | --- | --- | --- | --- |
| pysemver:9ef41316dbe85f7d0fae6e396c45a1bbf69ebb29:pysemver-c02 | src/semver/version.py | deleted | unchanged | 233–235 |
| pysemver:15a42d0d5efaa04526e87cf5b0d485ca7883864e:pysemver-c02 | src/semver/version.py | deleted | unchanged | 233–235 |
| pysemver:f3c7138120d7f49e190bd7c555c6e7eb155b482d:pysemver-c02 | src/semver/version.py | deleted | unchanged | 233–235 |
| pysemver:b6e83e3e40d3a7570386e8d694ae8011477a55c1:pysemver-c02 | src/semver/version.py | deleted | remapped | 235–237 |
| pysemver:b630316d69260cf10caaf7dec86db70137254161:pysemver-c02 | src/semver/version.py | deleted | remapped | 248–250 |
| pysemver:49a14e0872c877ae20fdcaa207a25975173ad14b:pysemver-c02 | src/semver/version.py | deleted | remapped | 248–250 |
| pysemver:fbf1e8f21c050256579de9199e53b6807e49014a:pysemver-c02 | src/semver/version.py | deleted | remapped | 289–291 |
| pysemver:5b3305f29844931e4b04a32485a367650ad15305:pysemver-c02 | src/semver/version.py | deleted | remapped | 289–291 |
| pysemver:4766e5e96e18dd58c9a171cf44e6dba8a718f229:pysemver-c02 | src/semver/version.py | deleted | remapped | 289–291 |
| pysemver:5e3598e1663ddb153633fa8aa9f6ecd50b2ddc3a:pysemver-c02 | src/semver/version.py | deleted | remapped | 289–291 |

## Retrieval diagnostics

| Project pair | Questions | Hybrid R@5 | Hybrid MRR |
| --- | --- | --- | --- |
| pydotenv/godotenv | 50 | 49.91% → 55.38% (+5.47 [0.40, 11.47]) | 0.5467 → 0.6283 (+0.0817 [0.0133, 0.1583]) |
| cachetools/golru | 50 | 37.03% → 38.45% (+1.42 [-6.18, 9.15]) | 0.3917 → 0.4350 (+0.0433 [-0.0017, 0.0983]) |
| pysemver/gosemver | 50 | 32.38% → 39.63% (+7.25 [2.33, 12.92]) | 0.3900 → 0.4550 (+0.0650 [0.0000, 0.1300]) |

| Repository | Questions including comparisons | Hybrid R@5 |
| --- | --- | --- |
| pydotenv | 30 | 43.18% → 45.63% (+2.44 [-1.33, 7.11]) |
| godotenv | 30 | 45.18% → 54.96% (+9.78 [2.00, 18.44]) |
| cachetools | 30 | 31.89% → 30.47% (-1.42 [-8.75, 3.83]) |
| golru | 30 | 32.83% → 38.53% (+5.69 [-5.11, 16.39]) |
| pysemver | 30 | 25.42% → 31.11% (+5.69 [0.28, 12.08]) |
| gosemver | 30 | 30.08% → 38.00% (+7.92 [2.22, 15.42]) |

| Arm | Revision | Comparison gold on both sides | Zero/partial/full | Returned units | Mean selected fixture bytes |
| --- | --- | --- | --- | --- | --- |
| product_offline | base | 0/30 | 71/42/37 | 579 | 10691 |
| product_offline | candidate | 0/30 | 71/42/37 | 579 | 10691 |
| hybrid_rerank | base | 1/30 | 64/45/41 | 578 | 10856 |
| hybrid_rerank | candidate | 6/30 | 54/52/44 | 576 | 10840 |

| Arm | Revision | Overlap hits with literal anchor in shared lines |
| --- | --- | --- |
| product_offline | base | 59/88 |
| product_offline | candidate | 59/88 |
| hybrid_rerank | base | 64/108 |
| hybrid_rerank | candidate | 72/126 |

The anchor indication is a supplementary check computed from the pinned source lines.

The official runs did not collect SQL counts. No separate sample was available.

## Single-run timing

The official paired quality run supplies the timings. The coordinator stopped the first timing repetition and skipped the second. The interrupted run supplies no published timings. Detailed per-task timings and per-question values from the official pair are preserved separately.

| Pass | Revision | Arm | Status | p50 seconds | p95 seconds |
| --- | --- | --- | --- | --- | --- |
| quality | base | lexical | measured | 1.866 | 2.942 |
| quality | base | symbol | measured | 0.247 | 0.272 |
| quality | base | vector | measured | 1.955 | 3.082 |
| quality | base | product_offline | measured | 3.877 | 11.035 |
| quality | base | hybrid_rrf_offline | measured | 3.848 | 11.057 |
| quality | base | hybrid_rrf | measured | 7.243 | 20.773 |
| quality | base | hybrid_rerank | measured | 9.013 | 22.451 |
| quality | candidate | lexical | measured | 1.908 | 3.045 |
| quality | candidate | symbol | measured | 0.252 | 0.262 |
| quality | candidate | vector | measured | 1.973 | 3.154 |
| quality | candidate | product_offline | measured | 3.172 | 8.583 |
| quality | candidate | hybrid_rrf_offline | measured | 3.154 | 7.574 |
| quality | candidate | hybrid_rrf | measured | 5.432 | 14.706 |
| quality | candidate | hybrid_rerank | measured | 6.807 | 18.572 |

## Evidence

[Run metadata](run-metadata.json) records the checkpoint hashes, admission confirmation, attempt windows, process measurements and frozen inputs.

| Process | Peak RSS MiB |
| --- | --- |
| base-citations | 139.5 |
| candidate-citations | 139.5 |
| index | 533.3 |
| quality-base-retrieval | 1086.4 |
| quality-candidate-retrieval | 1081.7 |
| timing1-base-retrieval | 454.6 |

- [citations-base.json.gz](citations-base.json.gz)
- [citations-candidate.json.gz](citations-candidate.json.gz)
- [freshness-base.json.gz](freshness-base.json.gz)
- [freshness-candidate.json.gz](freshness-candidate.json.gz)
- [retrieval-base.json.gz](retrieval-base.json.gz)
- [retrieval-candidate.json.gz](retrieval-candidate.json.gz)

[Timing results by task](timing-by-task.md)
