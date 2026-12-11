# DevTutor round 5 handoff

Branch `eval/retrieval-citation-benchmark`. All earlier run directories and datasets remain frozen.

## Freeze and provenance

Commit `021c606` froze the dataset and digest before the product fixes and first measurement. The sample has 50 questions and 95 validated anchors. It contains ten questions per task. Each repository appears on 20 single-project questions and all ten comparisons. Questions and reference spans were authored by an AI agent and checked against pinned Git source. Human review remains pending.

| Repository | Language | Pinned commit |
| --- | --- | --- |
| tartley/colorama | python | `3de9f013df4b470069d03d250224062e8cf15c49` |
| muesli/termenv | go | `2e6fa35162bb1c735367736319813b2dc01a77a4` |

SHA-256 `7c8323b104b258c95d7c068f7e0ce9f446b0b839399e5d938880a490656678aa`.

## Measurements

| Round-5 dataset | Retrieval N | Hybrid rerank R@5 / MRR | Hybrid p50 / p95 | Offline p50 / p95 | Corruptions detected | Reviewed citation error | Supported retained | Reviewed cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fresh holdout | 50 | 49.50% / 0.5633 | 5.88 / 11.19 s | 4.44 / 8.27 s | 564/569 (99.12%) | 1/67 (1.49%) | 66/72 (91.67%) | 37 |
| V2 continuity | 116 | 58.19% / 0.5618 | 4.23 / 6.69 s | 2.46 / 4.72 s | 1226/1278 (95.93%) | 7/113 (6.19%) | 104/112 (92.86%) | 73 |

| Dataset / round | Task | Scored | Draft errors | Reviewed errors | Supported retained | Draft cited questions | Reviewed cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fresh holdout | overall | 40 | 3/75 (4.00%) | 1/67 (1.49%) | 66/72 (91.67%) | 40 | 37 |
| V2 continuity | overall | 92 | 11/123 (8.94%) | 7/113 (6.19%) | 104/112 (92.86%) | 82 | 73 |

The v2 test split is development-contaminated after round 2 for live citation metrics. Final code ran once on each selected live test question. Development used the v2 dev split. Direct LOCATE has no Tutor calls, so the 10 fresh and 24 v2 LOCATE queries have retrieval results and offline checks only.

- **Fresh holdout.** Offline detection was 564/569. False rejection was 2/95. Unavailable corruption cases totaled 1. Live selected 40/40 Tutor questions. 40 were scored. The checker made 0 repair calls.

- **V2 continuity.** Offline detection was 1226/1278. False rejection was 0/213. Unavailable corruption cases totaled 0. Live selected 92/92 Tutor questions. 92 were scored. The checker made 0 repair calls.

V2 ranked output matched round 4 on 812/812 arm/question pairs. Offline v2 case rows matched. Timing runs shared this host with tests and fixture preparation. [Five-round comparison](summary.md)

The fresh no-vector hybrid led Recall@5 by a small margin over hybrid rerank. The reranker had higher MRR. Fresh and v2 retrieval use different repositories, so the difference is a transfer result rather than a matched regression.

V2 kept more supported citations and more questions cited than round 4. The reviewed error rate remained above the 5% target. The new holdout scored under 5%, with no failed questions. Neither paid test set needed a schema-repair call. The regression tests cover invalid indices and the bounded retry.

## Spend

| Phase | Requests | Input tokens | Cached input tokens | Output tokens | Recorded USD |
| --- | --- | --- | --- | --- | --- |
| V2 dev projection sample | 49 | 89153 | 0 | 4315 | 0.110728 |
| holdout | 239 | 401393 | 0 | 23058 | 0.516683 |
| v2 | 411 | 740242 | 0 | 40241 | 0.941447 |
| Total | 699 | 1230788 | 0 | 67614 | 1.568858 |

Provider usage receipts reconciled against the journal. The full projection was USD 1.328736. The round-wide maximum was USD 2.00. Both test sets fit the projection. Uncertain usage was false. The transport reported budget exhaustion as false.

## Verification

The related offline controller ended `passed` with 356 selected cases and outcomes `{'passed': 356}`. Separately, adapter and context contract tests passed 77 cases. Ruff check and format check passed. Mypy reported no issues in 218 source files. Round 5 ran the related suites.

The initial related run exposed a stale default scripted provider branch for the old checker schema. The fixture correction had no measured product code changes. The Tutor display contract expectation changed to require the per-entry schema instructions with explicit zero-based indices. Legacy test fixtures still emit the prior shape when a persisted older contract asks for it.

## Limits and open defects

- The independent live grader marked the Colorama constructor citation in `new-compare-projects-05` unsupported. The cited excerpt does contain the default and the explanatory comment that the rendered claim describes. The measured result retains the grader decision pending independent human adjudication.

- `src/careerforge/services/sources.py:920` produces a canonical interval without trailing blank lines. Two valid holdout span controls therefore failed the harness's exact locator comparison, even though the text and anchors were present.

- `src/careerforge/services/answer_relevance.py:500` requires one authorized fact match per draft block. Ambiguous multi-fact blocks still become a gap because the product has no authoritative per-claim fact mapping.

- `scripts/eval_live_citations.py:163` uses a single model to grade support. Holdout labels and semantic judgments still need independent human review.

## Commits

```text
021c606 Freeze the new Colorama and termenv evaluation holdout
c0d9f5a Review valid draft claims despite malformed block metadata
8728738 Isolate invalid citation verdicts and record one scoped repair
3103434 Handle unavailable citation corruptions on short source files
24228e8 Share one projected paid cap across both final evaluation sets
ab566d6 Keep the benchmark index task leased during snapshot preparation
125966e Document the frozen holdout and generate the five-round report
1400a5c Check exact ranking continuity in the final evaluation report
10ab103 Use the batch checker protocol in default scripted Tutor tests
```

The final measurement commit contains this handoff and the generated reports.

## Commands

The runs used Python 3.12.16 in `/tmp/devtutor-final/bin/python`; commands below alias that path as `py`.

```bash
py=/tmp/devtutor-final/bin/python
sha256sum -c eval/datasets/public-source-holdout-v1.sha256
"$py" -m scripts.eval_dataset --dataset eval/datasets/public-source-holdout-v1.json

CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 "$py" -m scripts.eval_profile --checkpoint /tmp/devtutor-v5-holdout-index --dataset eval/datasets/public-source-holdout-v1.json --output eval/results/2026-12-11-v5-holdout --split test --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 "$py" -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v5-v2 --split test --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank

"$py" -m scripts.eval_citations --dataset eval/datasets/public-source-holdout-v1.json --output eval/results/2026-12-11-v5-holdout
"$py" -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v5-v2
"$py" -m scripts.eval_round5_live --output eval/results/2026-12-11-v5-paid --holdout-output eval/results/2026-12-11-v5-holdout --v2-output eval/results/2026-12-11-v5-v2 --dry-only
"$py" -m scripts.eval_round5_live --output eval/results/2026-12-11-v5-paid --holdout-output eval/results/2026-12-11-v5-holdout --v2-output eval/results/2026-12-11-v5-v2 --resume

"$py" -m scripts.eval_round5_report --v2-runs eval/results/2026-12-11-v2-baseline eval/results/2026-12-11-v2-final eval/results/2026-12-11-v3-final eval/results/2026-12-11-v4-final eval/results/2026-12-11-v5-v2 --holdout eval/results/2026-12-11-v5-holdout --paid eval/results/2026-12-11-v5-paid --output eval/results/2026-12-11-v5-final --readme eval/README.md
git diff --name-only 2c3e163 -- '*.py' | xargs "$py" -m ruff check
git diff --name-only 2c3e163 -- '*.py' | xargs "$py" -m ruff format --check
"$py" -m mypy src
```

The first offline holdout attempt stopped because the corruption generator required a fully disjoint shifted range even on a short file. The corrected harness can shift within the file and records unavailable cases. The first retrieval attempt lost the lease during embedding setup before running any query. The retry kept the index task leased. These recovery steps did not alter labels, metrics, retrieval configuration or the paid test selection.

Tests ran from an isolated archive whose product source matches the measured revision.

```bash
export PYTHONPATH=/tmp/devtutor-r5-verified-checkout/src
"$py" scripts/run_tests.py --workers 2 --timeout 3600 --label r5-related --output-dir /tmp/devtutor-r5-ci-verified tests/test_citation_claim_review.py tests/test_citation_structural_precheck.py tests/test_tutor_display_contract_v166.py tests/test_checker_evidence_v166.py tests/test_ordinary_checker_v166.py tests/test_desk_checker_successor.py tests/test_learning_tutor_graph_m4.py tests/test_session_tutor_budget_v166.py tests/test_tutor_question_coverage.py tests/test_evolution_replay_v16.py tests/test_evolution_feedback_v16.py tests/test_typed_replay_contract_binding_v166.py tests/test_retrieval_v16.py tests/test_quote_correction_v164.py tests/test_eval_api_budget.py tests/test_eval_citation_corruptions.py
"$py" -m pytest -q -m 'not production and not live and not sandbox' tests/test_adapters.py tests/test_context_once_contract.py
```
