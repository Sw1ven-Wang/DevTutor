# Round 8 frozen holdout-v2 evaluation

Freeze commit 155720163ecc7de092b0b4bb2234669c9b11e603 at 2026-12-12 03:01:38 UTC. Merge commit 8a2413011f20d03fa74df5fb9df0b4db6b732b7a preserves the freeze as its second parent. Both SHA-256 checks passed against the freeze blobs before the first evaluator invocation at 2026-12-12 04:13:25 UTC. The freeze records Git-only validation and source inspection. Its semantic review was a second pass by the author, with independent human review pending.

| Frozen file | SHA-256 |
| --- | --- |
| public-source-holdout-v2.json | 863ca406464703168d80eeae1bf193b90baa883f935ec961bc4076ab67035a99 |
| freshness-v2.json | 3168241e03fac9ab8fc032bd8edbbfcc4ddf4899cc2eb52f9570ed5a341b50cc |

Baseline f0952973af7d4d65447023fe65af07cc47740480. Candidate 327c2cce3d3b8b235246570464c0013ecc3fc19f. The common live driver at c63b2df8e314ea7e173482ae8976cbcf76320f74 adds the one-dataset argument and keeps the existing judge, settings and journal. Product files match the locked revisions.

Python 3.12.16, SQLite, FastEmbed 0.9.1, ONNX Runtime 1.32.0, Intel Core i9-14900K. Runs were sequential on logical CPU 1 with one worker, one numerical thread, and identical dummy-text model warm-up outside the retrieval timer. Seed 42 put the candidate first in the paired quality attempts. Source and model pins were shared. The recorded attempt window was 04:13:25–04:15:08 UTC.

## Source admission defect

The frozen golang-lru snapshots are marked MPL-2.0. Both revisions' product source policy returns LICENSE_REVIEW when the evaluation importer submits those snapshots without a rights confirmation. The importer uses the frozen license as supplied. An isolated admission check returned LICENSE_REVIEW for both golang-lru pins on both revisions and admitted both pins for each other repository.

This stops corpus construction before index materialization and stops the offline citation evaluator before generating controls. The same import is required for candidate live citation evaluation. The blocked quality attempts produced no retrieval scores, so timing repetitions, paired intervals, and retrieval coverage diagnostics are unavailable. The benchmark and source policy stayed fixed.

## Publication outcomes

| Frozen holdout-v2 outcome | N | Before | After | Δ / 95% interval |
| --- | --- | --- | --- | --- |
| Hybrid rerank Recall@5 / Recall@10 / MRR / nDCG@10 | 150 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid locate_symbol Recall@5 / MRR | 30 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid teach_concept Recall@5 / MRR | 30 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid explain_project_architecture Recall@5 / MRR | 30 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid explain_implementation Recall@5 / MRR | 30 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid compare_projects Recall@5 / MRR | 30 | Blocked at source import | Blocked at source import | Blocked at source import |
| Hybrid rerank p50 / p95 seconds | 150 | Blocked at source import | Blocked at source import | Blocked at source import |
| Product offline Recall@5 / Recall@10 / MRR / nDCG@10 | 150 | Blocked at source import | Blocked at source import | Blocked at source import |
| Product offline p50 / p95 seconds | 150 | Blocked at source import | Blocked at source import | Blocked at source import |
| Corruptions detected / available and unavailable | All | Blocked at source import | Blocked at source import | Blocked at source import |
| Correct controls rejected / controls | All | Blocked at source import | Blocked at source import | Blocked at source import |
| Live eligible / scored / failed / unattempted | 120 | Candidate only | 120 / 0 / 0 / 120 | Candidate only |
| Draft errors / draft citations | Scored | Candidate only | Blocked at source import | Candidate only |
| Reviewed errors / reviewed citations | Scored | Candidate only | Blocked at source import | Candidate only |
| Supported draft citations retained / supported draft | Scored | Candidate only | Blocked at source import | Candidate only |
| Draft and reviewed cited questions / scored | Scored | Candidate only | Blocked at source import | Candidate only |
| Live calls / input tokens / output tokens / USD | All attempted | Candidate only | 0 / 0 / 0 / 0.00 | Candidate only |

The USD 2.00 cap was unused. The source admission failure stopped the plan before paid calibration, projection, or grading. All 120 eligible candidate questions are unattempted, including 30 per non-LOCATE task.

### Retrieval arms and tasks

Blocked denotes unavailable before, after and delta values. The predeclared 10,000-draw, seed-42 within-task bootstrap likewise requires paired scores.

| Arm | Task | N | R@5 | R@10 | MRR | nDCG@10 | p50 | p95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| lexical | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| lexical | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| lexical | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| lexical | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| lexical | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| symbol | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| vector | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| product_offline | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf_offline | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rrf | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | Overall | 150 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | locate_symbol | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | teach_concept | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | explain_project_architecture | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | explain_implementation | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |
| hybrid_rerank | compare_projects | 30 | Blocked | Blocked | Blocked | Blocked | Blocked | Blocked |

### Offline citation corruptions

| Type | Detected | Available | Unavailable count |
| --- | --- | --- | --- |
| wrong_file | Blocked at source import | Blocked at source import | Blocked at source import |
| shifted_range | Blocked at source import | Blocked at source import | Blocked at source import |
| out_of_range | Blocked at source import | Blocked at source import | Blocked at source import |
| absent_quote | Blocked at source import | Blocked at source import | Blocked at source import |
| unrelated_lines | Blocked at source import | Blocked at source import | Blocked at source import |
| different_commit | Blocked at source import | Blocked at source import | Blocked at source import |

### Candidate live counts

| Task | Eligible | Scored | Failed | Unattempted | Draft / reviewed / retention |
| --- | --- | --- | --- | --- | --- |
| teach_concept | 30 | 0 | 0 | 30 | Blocked at source import |
| explain_project_architecture | 30 | 0 | 0 | 30 | Blocked at source import |
| explain_implementation | 30 | 0 | 0 | 30 | Blocked at source import |
| compare_projects | 30 | 0 | 0 | 30 | Blocked at source import |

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

## Raw evidence

- [Baseline freshness records](freshness-base.json.gz)

- [Candidate freshness records](freshness-candidate.json.gz)

- [Run metadata and source admission checks](run-metadata.json)
