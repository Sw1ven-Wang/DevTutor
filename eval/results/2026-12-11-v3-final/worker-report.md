# DevTutor retrieval and citation evaluation, round 3

Branch `eval/retrieval-citation-benchmark`. The round-2 result directory was unchanged. The validation command verified 297 anchors across 163 questions. The split has 47 dev questions and 116 held-out questions. The test split contains 24 questions per single-project task and 20 comparisons. Semantic label review is pending.

## Held-out retrieval

The run evaluated 116 questions per arm. Values progress from v2 baseline to round 2 to round 3.

| Arm | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- |
| lexical | 0.3836 → 0.3836 → 0.3836 | 0.4928 → 0.4928 → 0.4928 | 0.3663 → 0.3663 → 0.3663 | 0.3316 → 0.3316 → 0.3316 | 861.6211 → 960.3563 → 843.6681 | 1134.1447 → 1342.6043 → 1098.4849 |
| symbol | 0.4698 → 0.4698 → 0.4698 | 0.5489 → 0.5489 → 0.5489 | 0.4452 → 0.4452 → 0.4452 | 0.3964 → 0.3964 → 0.3964 | 223.7391 → 243.3790 → 225.3527 | 281.0111 → 378.2165 → 264.0022 |
| vector | 0.5747 → 0.5747 → 0.5747 | 0.6710 → 0.6710 → 0.6710 | 0.4711 → 0.4711 → 0.4711 | 0.4481 → 0.4481 → 0.4481 | 1155.5690 → 1124.3038 → 991.8521 | 2189.4287 → 1806.9216 → 1333.3536 |
| product_offline | 0.3247 → 0.4282 → 0.4626 | 0.3247 → 0.4282 → 0.4626 | 0.2874 → 0.3908 → 0.4296 | 0.2580 → 0.3615 → 0.3992 | 10551.5531 → 8919.6782 → 1753.1452 | 24270.1827 → 14132.4611 → 2882.3857 |
| hybrid_rrf_offline | — → 0.5316 → 0.5316 | — → 0.5316 → 0.5316 | — → 0.4691 → 0.4691 | — → 0.4275 → 0.4275 | — → 8016.7479 → 1750.2595 | — → 14500.5044 → 3003.1821 |
| hybrid_rrf | 0.3247 → 0.5057 → 0.5575 | 0.3247 → 0.5057 → 0.5575 | 0.2874 → 0.4655 → 0.5295 | 0.2580 → 0.4146 → 0.4741 | 13386.1862 → 7843.4882 → 3189.4442 | 18558.1048 → 12861.4694 → 5814.5241 |
| hybrid_rerank | 0.3247 → 0.5287 → 0.5733 | 0.3247 → 0.5287 → 0.5733 | 0.2874 → 0.5323 → 0.5582 | 0.2580 → 0.4507 → 0.4906 | 9959.7779 → 8454.1729 → 4388.7697 | 18932.7480 → 14486.6998 → 7008.1056 |

Offline product p50 was 1753.15 ms and p95 was 2882.39 ms. The 2-second p50 target was met and the 4-second p95 target was met. These are SQLite fixture measurements. Hybrid-rerank Recall@5 on dev improved from 43.97% to 60.46%, short of vector-only at 66.84%. Comparison recall declined on the three-question dev subset under the selected blend. [All per-task results and skipped arms](summary.md). [Development table](dev-comparison.md).

All seven round-3 retrieval arms were measured. Live scoring excluded the 24 direct LOCATE questions because they bypass Tutor review.

### Recall@5 regressions from round 2

| Arm | Task | Round 2 | Round 3 |
| --- | --- | --- | --- |
| hybrid_rrf | compare_projects | 0.2250 | 0.1333 |
| hybrid_rerank | compare_projects | 0.2167 | 0.1667 |

## Profiling

The cProfile table uses cumulative seconds, with nested measurements that overlap. The timed dev runs compared full ranked offline evidence across 47 questions and preserved every ordered result before the explicit LOCATE ranking change. Each pure optimization was also checked on the five profiled dev queries within its ranking configuration.

| Task | Query | Pack validation s | Pool scan s | Object checks s | Closure checks s |
| --- | --- | --- | --- | --- | --- |
| locate_symbol | hooks-01 | 9.81 → 4.19 | 2.26 → 2.59 | 5.74 → 0.91 | 4.31 → 2.04 |
| teach_concept | hooks-07 | 10.06 → 5.28 | 2.38 → 2.10 | 6.14 → 1.91 | 4.43 → 2.55 |
| explain_project_architecture | hooks-12 | 10.26 → 3.88 | 2.33 → 1.57 | 6.22 → 1.37 | 4.49 → 1.76 |
| explain_implementation | hooks-16 | 10.40 → 3.64 | 2.38 → 1.97 | 6.41 → 1.24 | 4.55 → 2.05 |
| compare_projects | hooks+its-01 | 20.88 → 5.49 | 3.80 → 2.69 | 11.90 → 1.69 | 8.81 → 3.03 |

The profiles were captured under differing concurrent load. [All profile stages and matched ordered IDs](profile-comparison.md).

## Citation review

| Round | Disposition | Draft grade | Reviewed grade | Count |
| --- | --- | --- | --- | --- |
| Round 2 | removed | correct | missing | 23 |
| Round 2 | removed | error | missing | 4 |
| Round 2 | rewritten | correct | correct | 22 |
| Round 2 | rewritten | correct | error | 9 |
| Round 2 | rewritten | error | correct | 6 |
| Round 2 | rewritten | error | error | 1 |
| Round 2 | unchanged | correct | correct | 46 |
| Round 2 | unchanged | error | error | 1 |
| Round 3 | removed | correct | missing | 45 |
| Round 3 | removed | error | missing | 7 |
| Round 3 | unchanged | correct | correct | 44 |
| Round 3 | unchanged | error | error | 2 |

| Round | Draft errors | Draft questions with citations | Reviewed errors | Reviewed questions with citations |
| --- | --- | --- | --- | --- |
| Round 2 | 12/112 (10.71%) | 83 | 11/85 (12.94%) | 64 |
| Round 3 | 9/98 (9.18%) | 81 | 2/46 (4.35%) | 37 |

Round 2 could replace an unsupported draft with an exact stored fact without checking the emitted wording against the cited lines and question at commit `c69d382`, `src/careerforge/services/answer_relevance.py:430`. Ten of eleven final error claims copied their quotes verbatim. The disjoint-term advisory at line 273 did not flag any of the final errors or removed citations. Evidence budget truncation came before both stages. The archived output did not record per-block checker verdicts, so the audit cannot attribute all removals to a specific checker decision. [Complete occurrence audit](../2026-12-11-v3-review-audit/review-audit.md).

Round 3 asks the checker to inspect the actual draft with verified citation paths, commit, lines, quotes and lexical advisory. It dropped 7 erroneous citations and did not introduce a new citation error by rewriting. It also dropped 45 supported citations. The offline raw checks matched round 2. The unrelated-line advisory flagged 161 of 213 corruptions and zero of 213 correct literal controls.

The hard USD 3.00 cap covered both dev calibrations and the single held-out pass. The journal recorded 303 paid requests, 617,393 input tokens including 0 cached and 34,326 output tokens. Recorded round-3 spend was USD 0.789023 against a projection of USD 0.742501. USD 0.729093 was held-out usage. All 92 questions selected by the projection were graded with 0 failures. There were no uncertain reservations.

## Verification

| Executed suite | Passed | Failed | Skipped |
| --- | --- | --- | --- |
| Main related suite | 379 | 2 | 0 |
| Supplementary contract suites | 135 | 3 | 0 |
| Final answer-completion rerun | 37 | 0 | 0 |
| Final Tutor graph rerun | 19 | 0 | 0 |

The latest run for each file passed all 481 distinct tests across 18 test modules. The broader runs initially collected older assertions for citation fallback behavior. The subsequent file runs verified the new review behavior while preserving the historical contracts.

Ruff check and format check passed on all changed Python files. Mypy reported no errors across 217 source files.

## Remaining issues

- `src/careerforge/services/retrieval.py:189` limits reranking to architecture, comparison, and concept tasks. Implementation queries in the hybrid-rerank arm still use fused search.

- `src/careerforge/services/retrieval.py:1515` still rebuilds the authorized pool when funded calls or intervening commits prevent SQLite cold-pool reuse. The funded path retains two publication scans.

- `src/careerforge/services/answer_relevance.py:92` still describes the historical lexical high-risk guard in Tutor generation guidance. The newer funded checker receives the full citation contract and applies its own semantic verdict.

- `src/careerforge/services/answer_relevance.py:503` uses a gap when any semantic condition fails. The test grader counted 45 supported drafts whose citations did not survive review.

- `scripts/eval_live_citations.py:52` grades semantic support with one stage-blind model. The evaluation has no human adjudication or independent model agreement estimate.

## Commits and changed files

```text
55733c5 Audit round-two citation decisions at occurrence level
25ad4a6 Enforce configurable paid evaluation ceilings before dispatch
250b360 Memoize verified source manifests within each transaction
608dd30 Deduplicate authority reads inside SQLite publication scans
a5eb6d8 Reuse cold unfunded publication scans under a SQLite freshness fence
30056c0 Admit only citation-supported Tutor drafts on new funded runs
8bb5bd1 Preserve vector-ranked facts through bounded evidence selection
6254e63 Normalize retrieval queries from one authorized taxonomy scan
121c836 Profile frozen dev queries and reuse the indexed fixture for experiments
43c1180 Resume a reconciled dev-only calibration against the same budget
f3c351d Send quantified drafts to the exact-source checker before discarding them
4081e3f Generate three-round comparisons and restrict tuning options to development
a713dde Keep explicit symbol citations ahead of incidental LOCATE text matches
a1454c4 Exercise strict and historical checker paths in the existing contract suites
a2c410c Reuse verified ORM identities during a bounded publication scan
c87c439 Explicitly guard a missing turn in answer replay
4802854 Keep the fused semantic rank as a prior during reranking
6f1ff28 Record the matched development benchmarks and calibration evidence
c13b3ec Verify the extended checker prompt for both funded Tutor routes
c781b51 Verify rejected drafts leave an evidence gap without completion credit
7005c77 Verify recovery preserves a citation-free evidence gap
27f8522 Record the reconciled live citation and offline verification results
```

The last results commit bundles the generated tables and this handoff. The changed code, documentation and test files are listed below. Round-3 raw outputs and summaries are under `eval/results/2026-12-11-v3-*`.

```text
M	eval/README.md
M	scripts/eval_api_budget.py
M	scripts/eval_citations.py
M	scripts/eval_live_citations.py
A	scripts/eval_profile.py
M	scripts/eval_report.py
M	scripts/eval_retrieval.py
A	scripts/eval_review_audit.py
A	scripts/eval_round3_report.py
M	src/careerforge/services/answer_relevance.py
M	src/careerforge/services/answers.py
M	src/careerforge/services/bounded_evidence.py
M	src/careerforge/services/conversations.py
M	src/careerforge/services/dependencies.py
M	src/careerforge/services/privacy.py
M	src/careerforge/services/retrieval.py
M	src/careerforge/services/security.py
M	src/careerforge/services/sources.py
M	src/careerforge/services/taxonomy.py
M	tests/test_answer_completion_v166.py
M	tests/test_bounded_fact_evidence_v166.py
M	tests/test_checker_evidence_v166.py
M	tests/test_eval_api_budget.py
M	tests/test_learning_tutor_graph_m4.py
M	tests/test_ordinary_checker_v166.py
A	tests/test_publication_validation_snapshot.py
M	tests/test_retrieval_intent_mechanisms_v161.py
M	tests/test_retrieval_v16.py
A	tests/test_source_manifest_cache.py
M	tests/test_tutor_display_contract_v166.py
M	tests/test_tutor_question_coverage.py
```

## Reproduction commands

The benchmark used the existing Python 3.12 environment at `/tmp/devtutor-final/bin/python` and the CPU model revisions pinned in `eval/README.md`. The working directory was the repository root. The checkpoint held only the indexed corpus and was copied before each run.

```bash
/tmp/devtutor-final/bin/python -m scripts.eval_dataset --dataset eval/datasets/public-source-v2.json
/tmp/devtutor-final/bin/python -m scripts.eval_review_audit --input eval/results/2026-12-11-v2-final/citations.json --output eval/results/2026-12-11-v3-review-audit

CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-before --profile --arms product_offline hybrid_rerank lexical symbol vector
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-manifest --profile
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-authority --profile
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-final --profile
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev --profile --arms product_offline hybrid_rerank hybrid_rrf
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-channels --arms lexical symbol vector
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-locate --task locate_symbol --arms product_offline
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-exact-locate --task locate_symbol --arms product_offline
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-weighted --weights 1 0.25 3 --arms hybrid_rerank
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-blended --weights 0.25 0.05 3 --rerank-prior-weight 2 --arms hybrid_rerank
PYTHONPATH=/tmp/devtutor-v3-preobjects/src CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-preobjects --profile
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-profile-objects --profile

/tmp/devtutor-final/bin/python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v3-final --live-openai --strict-review --max-microdollars 3000000
/tmp/devtutor-final/bin/python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v3-final --live-openai --strict-review --max-microdollars 3000000 --resume-dry-run eval/results/2026-12-11-v3-live-dev/first-projection.json
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-test-retrieval --split test --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank
/tmp/devtutor-final/bin/python -m scripts.eval_round3_report --baseline eval/results/2026-12-11-v2-baseline --round2 eval/results/2026-12-11-v2-final --final eval/results/2026-12-11-v3-final --retrieval eval/results/2026-12-11-v3-test-retrieval --profiles eval/results/2026-12-11-v3-profile-{before,manifest,authority,final}/profile.json eval/results/2026-12-11-v3-dev/profile.json --post-ranking-profiles eval/results/2026-12-11-v3-profile-{preobjects,objects}/profile.json --dev eval/results/2026-12-11-v3-{profile-before,dev,dev-weighted,dev-blended} --dev-locate eval/results/2026-12-11-v3-dev-exact-locate
```

The first paid invocation was paused and stopped after its four dev questions and before its first held-out request. The second invocation reconciled the existing journal and ran the four dev questions under the tuned contract before the held-out pass. The pre-retention profile loaded the archived `a1454c4` source from `/tmp/devtutor-v3-preobjects/src`. The weighting experiments used the experimental settings before promotion to the defaults at `4802854`.

The final-code offline check and verification suites used the commands below. The broader suites ran before their last test-only expectation updates, so the verification table records the original counts and the latest per-file verdicts separately.

```bash
/tmp/devtutor-final/bin/python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v3-offline-final-check
nice -n 10 /tmp/devtutor-final/bin/python -m pytest -q tests/test_retrieval_v16.py tests/test_quote_correction_v164.py tests/test_checker_evidence_v166.py tests/test_retrieval_intent_mechanisms_v161.py tests/test_bounded_fact_evidence_v166.py tests/test_taxonomy_governance_v16.py tests/test_ordinary_checker_v166.py tests/test_source_manifest_cache.py tests/test_publication_validation_snapshot.py tests/test_eval_api_budget.py tests/test_atomic_streaming_v16.py tests/test_tutor_display_contract_v166.py tests/test_tutor_question_coverage.py --junitxml=/tmp/devtutor-v3-final-tests.xml
nice -n 10 /tmp/devtutor-final/bin/python -m pytest -q tests/test_tutor_display_contract_v166.py tests/test_answer_completion_v166.py tests/test_gap_schedule_v166.py tests/test_review2_evidence_retry.py tests/test_learning_tutor_graph_m4.py tests/test_retrieval_guard.py --junitxml=/tmp/devtutor-v3-extra-tests.xml
nice -n 10 /tmp/devtutor-final/bin/python -m pytest -q tests/test_answer_completion_v166.py --junitxml=/tmp/devtutor-v3-completion-tests.xml
nice -n 10 /tmp/devtutor-final/bin/python -m pytest -q tests/test_learning_tutor_graph_m4.py --junitxml=/tmp/devtutor-v3-graph-tests.xml
git diff --name-only c69d382 -- '*.py' | xargs /tmp/devtutor-final/bin/python -m ruff check
git diff --name-only c69d382 -- '*.py' | xargs /tmp/devtutor-final/bin/python -m ruff format --check
/tmp/devtutor-final/bin/python -m mypy src
```
