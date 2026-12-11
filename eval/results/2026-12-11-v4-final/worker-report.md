# DevTutor round 4 handoff

Branch `eval/retrieval-citation-benchmark`. Round 3 artifacts were kept byte-for-byte. Ranking and review tuning used dev questions. The held-out retrieval run used all 116 questions, and the single paid pass attempted all 92 Tutor-eligible questions.

## Held-out results

| Round | Hybrid-rerank R@5 / MRR | Hybrid p50 / p95 | Offline p50 / p95 | Corruptions detected | Reviewed citation error | Supported retained | Cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v2 baseline | 32.47% / 0.2874 | 9.96 / 18.93 s | 10.55 / 24.27 s | 1065/1278 | — | — | — |
| round 2 | 52.87% / 0.5323 | 8.45 / 14.49 s | 8.92 / 14.13 s | 1226/1278 | 12.94% | 68/100 (68.00%) | 64 |
| round 3 | 57.33% / 0.5582 | 4.39 / 7.01 s | 1.75 / 2.88 s | 1226/1278 | 4.35% | 44/89 (49.44%) | 37 |
| round 4 | 58.19% / 0.5618 | 5.36 / 10.17 s | 2.26 / 3.41 s | 1226/1278 | 6.67% | 69/98 (70.41%) | 56 |

The [four-round results](summary.md) include Recall@5, Recall@10, MRR, nDCG@10 and latency by task and arm, together with offline citation detection and live review tables. All seven retrieval arms were measured. Direct LOCATE queries bypass Tutor review. The offline citation outcomes are identical to round 3.

## Citation decisions

| Stage | Incorrect / all citations | Error rate | Questions with citations |
| --- | --- | --- | --- |
| before | 8/106 | 7.55% | 83 |
| after | 5/75 | 6.67% | 56 |

All three live targets fell short. Review retained 69/98 supported draft citations (70.41%, target 75%) and 56 questions had citations (target 65). Reviewed error was 6.67% (target 5%). It removed two erroneous citations and retained a supported fragment of one originally unsupported citation. Five erroneous claims survived unchanged. Among 29 supported removals, 27 were discarded before the checker and two received negative checker verdicts. [Occurrence attribution](review-removals.json).

The checker emits per-citation verdicts over verbatim fragments. The server only renders verified fragments and authorized citation IDs. No model rewrite is admitted. Its choice is categorical, so a threshold curve does not apply. The single unscored held-out question was rejected after the checker returned an out-of-range claim index. [Failure receipt](live-schema-failure.json).

The hard cap was USD 2.50. The final projection was USD 1.026854. The journal reconciled 420 paid requests, 807,476 input tokens, 42,275 output tokens and 0 cached input tokens to USD 1.018851, including USD 0.810897 on held-out questions. There were no uncertain charges.

## Comparison regression

| Arm | Round-3 R@5 | Round-3 both sides / 20 | Round-4 R@5 | Round-4 both sides / 20 |
| --- | --- | --- | --- | --- |
| hybrid_rrf_offline | 14.17% | 5 | 12.50% | 18 |
| hybrid_rrf | 13.33% | 7 | 22.50% | 20 |
| hybrid_rerank | 16.67% | 9 | 21.67% | 20 |

The bounded allocator had bypassed project grouping by consuming a global fused order. Per-project interleaving restored both sides and recovered the round-2 funded comparison recall. It reduced no-vector comparison recall. The three dev comparisons showed better balance for both funded arms, higher reranked recall and lower RRF recall. All 672 non-comparison rank lists held exactly. Reported latency rose during concurrent CI load, including the unchanged lexical arm.

## Human review

[Markdown excerpts](../../review/human-review-sample.md) and [fillable CSV](../../review/human-review-sample.csv) contain 30 questions, six per task and nine incidences per repository, with pinned source lines. The importer writes reviewer agreement in a separate dataset's provenance. A synthetic smoke annotation confirmed that labels remain byte-for-byte in structure. No human agreement has been recorded.

## Full offline suite

| Shard | Selected | Initial passes | Initial failures | Skipped | Runner status |
| --- | --- | --- | --- | --- | --- |
| 1 | 1046 | 1045 | 0 | 1 | passed |
| 2 | 1046 | 1045 | 1 | 0 | failed |
| 3 | 1046 | 1044 | 1 | 1 | failed |
| 4 | 1046 | 1042 | 2 | 2 | failed |

The shards covered 4184 distinct offline tests. The workflow's production, live and sandbox markers excluded 76 tests. Targeted confirmations passed 4 of 4 initial failures, leaving 0 unresolved. [Raw shard counts and failure evidence](ci-summary.json).

Effective results after recorded confirmations were 4182 passed, 0 failed and 2 skipped. The two SDK tests passed after installing the frozen npm dependencies. Two compatibility tests self-skipped because their legacy source and external replay harnesses were unavailable. Ruff check, Ruff format check, mypy and JavaScript syntax validation passed.

The Desk case timed out at 120 seconds and the loopback CLI subprocess timed out at 15 seconds. A session budget case hit SQLite contention at BEGIN IMMEDIATE. All three passed out of the four-shard load. The historical error-code assertion also failed on the round-3 baseline and passed after the expectation correction.

### Changed expectations

- `test_both_current_tutors_receive_same_exact_consumer_contract` expected a whole-block semantic prompt. New Tutor runs submit numbered claims and a per-citation response schema.

- `test_gap_delivery_recovery_preserves_question_verdict_and_unpaid_wait` expected a global negative support flag. The durable review receipt now records the negative verdict for each citation.

- `test_real_guard_failure_is_system_event_not_source_correction` expected the historical lexical high-risk code. The active checker rejects the unsupported assertion independently, while the trace remains a verified system event.

## Remaining defects

- `src/careerforge/services/answer_relevance.py:462` rejects a structurally invalid draft before citation-level review. The audit attributed 27 supported removals to that earlier stage.

- `src/careerforge/services/citation_claim_review.py:64` validates positional indices by rejecting the entire response when one is invalid. A live checker returned index 2 for two fragments and one question was unscored.

- `scripts/eval_live_citations.py:86` uses one independent model judge. The human sample has not been annotated, so semantic agreement remains unknown.

## Commits

```text
25f1b43 Interleave reviewed comparison evidence before allocating the byte budget
074caaf Create a stratified human evidence review pack and annotation importer
73d6982 Admit only individually verified citation and draft-claim pairs
d17d5dd Journal per-citation verdicts and score supported citation retention
0afceca Generate four-round benchmark comparisons from frozen runs
9679e43 Document round-four calibration and report retention by task
1c5d6b2 Rebuild the combined summary from both raw evaluation artifacts
9d86104 Expect the independent rejection reason in verified guard feedback
53c8323 Record measured round-four citation outcomes and reconciled spend
52714e2 Record the held-out comparison recovery and four-round results
c66b86f Attribute each removed citation using the recorded checker trace
```

A final results commit adds this handoff and the shard evidence.

## Commands

The runs used Python 3.12.16 from `/tmp/devtutor-final/bin/python`. The retrieval checkpoint was the same indexed v2 corpus used in round 3. Round 3 source was extracted at `64e1455` into `/tmp/devtutor-r4-r3-src/src` for the three-query dev baseline.

```bash
PYTHONPATH=/tmp/devtutor-r4-r3-src/src CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v4-dev-compare-baseline --task compare_projects --arms hybrid_rrf hybrid_rerank
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v4-dev-compare --task compare_projects --arms hybrid_rrf hybrid_rerank
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 /tmp/devtutor-final/bin/python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v4-test-retrieval --split test --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank

/tmp/devtutor-final/bin/python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v4-final --live-openai --strict-review --citation-claims --dry-only --max-microdollars 2500000
cp eval/results/2026-12-11-v4-final/live-dry-run.json eval/results/2026-12-11-v4-live-dev/first-projection.json
/tmp/devtutor-final/bin/python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v4-final --live-openai --strict-review --citation-claims --max-microdollars 2500000 --resume-dry-run eval/results/2026-12-11-v4-live-dev/first-projection.json
/tmp/devtutor-final/bin/python -m scripts.eval_round4_report --runs eval/results/2026-12-11-v2-baseline eval/results/2026-12-11-v2-final eval/results/2026-12-11-v3-final eval/results/2026-12-11-v4-final --retrieval eval/results/2026-12-11-v4-test-retrieval --readme eval/README.md

/tmp/devtutor-final/bin/python -m scripts.eval_human_review
/tmp/devtutor-final/bin/python -m scripts.eval_human_review --apply /tmp/r4-review-smoke.csv --output-dataset /tmp/r4-annotated-smoke.json
git diff --name-only 64e1455 -- '*.py' | xargs /tmp/devtutor-final/bin/python -m ruff check
git diff --name-only 64e1455 -- '*.py' | xargs /tmp/devtutor-final/bin/python -m ruff format --check
/tmp/devtutor-final/bin/python -m mypy src
node --check src/careerforge/web/app.js
```

For the full test run, the controller's per-project lock required an isolated archived copy of the same `d17d5dd` source for each shard. The machine has three logical CPUs, so each shard used two xdist workers. Later changes were test expectations and reporting only. The first same-checkout attempt was stopped and replaced by shard 1 on its own stable archive. The recorded four shard invocations and early failure confirmation used the following commands from their respective archives.

```bash
PYTHONPATH=/tmp/devtutor-r4-archive-1/src /tmp/devtutor-final/bin/python scripts/run_tests.py --coverage --shard 1 4 --workers 2 --timeout 7200 --label r4-shard-1 --output-dir /tmp/devtutor-r4-ci-1-final
PYTHONPATH=/tmp/devtutor-r4-archive-2/src /tmp/devtutor-final/bin/python scripts/run_tests.py --coverage --shard 2 4 --workers 2 --timeout 7200 --label r4-shard-2 --output-dir /tmp/devtutor-r4-ci-2
PYTHONPATH=/tmp/devtutor-r4-archive-3/src /tmp/devtutor-final/bin/python scripts/run_tests.py --coverage --shard 3 4 --workers 2 --timeout 7200 --label r4-shard-3 --output-dir /tmp/devtutor-r4-ci-3
PYTHONPATH=/tmp/devtutor-r4-archive-4/src /tmp/devtutor-final/bin/python scripts/run_tests.py --coverage --shard 4 4 --workers 2 --timeout 7200 --label r4-shard-4 --output-dir /tmp/devtutor-r4-ci-4
PYTHONPATH=/tmp/devtutor-r4-confirm-early/src /tmp/devtutor-final/bin/python scripts/run_tests.py --timeout 600 --label r4-confirm-early --output-dir /tmp/devtutor-r4-ci-confirm-early 'tests/test_desk_projects.py::test_project_question_builds_reviews_and_answers_in_same_conversation[explain-False]' tests/test_api.py::test_real_loopback_cli_chat_sources_and_feedback tests/test_evolution_feedback_v16.py::test_real_guard_failure_is_system_event_not_source_correction
```

The late confirmation ran in the updated source archive with the same frozen Node dependencies as CI.

```bash
npm ci --prefix coding-agent --ignore-scripts --no-audit --no-fund
PYTHONPATH=/tmp/devtutor-r4-confirm-late/src /tmp/devtutor-final/bin/python scripts/run_tests.py --timeout 900 --label r4-confirm-late --output-dir /tmp/devtutor-r4-ci-confirm-late 'tests/test_session_tutor_budget_v166.py::test_last_fact_false_does_not_need_empty_complete_to_invent_completion[12-25]' tests/test_pi_runtime.py::test_installed_pi_sdk_reads_bounded_chunks_then_proposes_without_paid_inference
```
