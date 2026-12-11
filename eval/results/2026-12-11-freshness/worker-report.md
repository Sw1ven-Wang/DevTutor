# DevTutor round 6 handoff

Branch `eval/retrieval-citation-benchmark`. The evaluation manifest and digest were frozen in `22e91fa` before running the benchmark. Existing result directories and user acceptance files were preserved.

## Product behavior

The product resolves imported A and B snapshots in the caller's namespace, uses Git hunks to project locations, and validates exact citation bytes, file hashes and enclosing symbol identity where available. It persists the before/after records in the hashed maintenance plan. Unchanged publications stay active and expose a separate B location. Changed publications are suspended and enqueue the existing invalidation event in the same transaction. The mandatory dependency closure becomes unavailable immediately, and the retryable outbox traversal records affected answers and selection heads.

Submitting the same source pair returns the existing plan. The product serializes creation under the dependency topology lock. Optional funding admits a leased checker task and deterministic receipt keys keep replay from repeating a completed request. A verdict repair can only target invalid entries. Complete source deletion is classified locally. The API and CLI return both versions and the desk shows the status, locators, quotes and hunk ranges.

The old reviewed version and its receipts stay pinned. A B verification is an auditable maintenance version. The existing publication workflow still owns admission of a new retrievable B publication.

## Frozen history

Target manifest SHA-256 `9c1755ccfe15a0cb9bcfded451d37bdad900fde4a93b64a930f6d162f4d465f0`. All targets descend from the original pins. Git histories include real PR heads as well as mainline commits. This benchmark can cover proposed changes but does not claim that every sampled PR was merged.

| Repository | Targets | No cited file changed | Pairs | Affected | Unaffected |
| --- | --- | --- | --- | --- | --- |
| hooks | 5 | 1 | 240 | 0 | 240 |
| its | 5 | 1 | 235 | 3 | 232 |
| color | 5 | 1 | 285 | 1 | 284 |
| colorable | 5 | 0 | 170 | 9 | 161 |
| colorama | 5 | 0 | 150 | 2 | 148 |
| termenv | 5 | 1 | 150 | 2 | 148 |

The anchor is scored only at the histogram-diff projected span in B. A pair is affected when at least one cited gold anchor disappears. The file and line baselines use Git file changes and hunk intersections, respectively. The feature uses exact citation bytes and symbol identity. Its stronger byte requirement can flag claims whose shorter anchors survive.

A separate run starting from an empty history cache returned identical question/commit records and non-timing metrics. [Clean-cache repeat](reproduction.json)

## Strategy comparison

| Strategy | TP | FP | FN | TN | Precision | Recall | F1 | Reverify / all | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | 17 | 533 | 0 | 680 | 3.09% | 100.00% | 6.00% | 550/1230 | 55.28% |
| line_overlap | 17 | 24 | 0 | 1189 | 41.46% | 100.00% | 58.62% | 41/1230 | 96.67% |
| content | 17 | 27 | 0 | 1186 | 38.64% | 100.00% | 55.74% | 44/1230 | 96.42% |

Exact shifted-span remaps 230/232. The detector p50/p95 was 22.00/60.66 ms per commit, including symbol indexing, Git hunk computation and mapping. It excludes snapshot fetching, database invalidation propagation and paid re-verification. [Per-commit timings](summary.md)

The content mapper preserved recall against the independent anchor labels and incurred three additional false positives compared with line overlap. Its F1 was lower. Both missed exact remaps were from the same ItsDangerous refactor, where an implementation and two overloads share the same symbol name. The mapper declined to select one slot, even though the shifted source lines still belong to the implementation.

## Live re-verification and spend

The checker re-verified frozen literal excerpt units against B, with no new answers generated. The full-rebuild estimate prices one equivalent checker pass per test unit at the observed development cost per unit. It excludes analysis and indexing.

| Eligible | Selected | Settled | Still valid | Needs revision | Invalid | Errors |
| --- | --- | --- | --- | --- | --- | --- |
| 39 | 39 | 39 | 0 | 37 | 2 | 0 |

| Phase | Requests | Input tokens | Cached input tokens | Output tokens | Recorded USD |
| --- | --- | --- | --- | --- | --- |
| V2 dev | 5 | 4806 | 0 | 403 | 0.006821 |
| Affected test units | 34 | 31486 | 0 | 2766 | 0.045316 |
| Total | 39 | 36292 | 0 | 3169 | 0.052137 |

Projected affected pass including calibration USD 0.053204. Projected full rebuild equivalent USD 1.336916. Hard cap USD 1.50. Budget stop False. Uncertain usage False.

All request reservations and usage receipts reconciled. The scored units use literal excerpts from the existing labels, so the class mix measures that fixture and does not represent all prose knowledge or all production repositories.

## Exact locator regression

The repeated offline holdout controls went from 2 false rejections to 0. Both previously failing locators now preserve their last blank line. The frozen round-5 metrics remain intact. [Exact cases](blank-line-controls.json)

## Verification

The related offline controller selected 599 cases, excluded 27 with CI markers, and ended `passed` with `{'passed': 599}`. The direct dependency and runtime controller selected 1083 cases, excluded 0 with CI markers, and ended `passed` with `{'passed': 1083}`. The archived broad runs cover the dependency and runtime wiring. The separate final navigation and refresh run passed 36 cases on the extended source. A separate 20-case evaluator and citation interval run passed. Ruff, Ruff formatting, mypy across 220 source files and JavaScript syntax checks passed.

## Open defects and boundaries

- `src/careerforge/services/freshness_mapping.py:129` treats multiple same-name declarations as ambiguous. Two exact shifts in the ItsDangerous implementation were queued because its two overloads share the name.

- `src/careerforge/services/knowledge_freshness.py:439` exposes verified B locations beside A-bound evidence receipts. The authoritative retrieval index still needs a normal B publication for a successor.

- The refresh uses verified receipts for standalone source navigation in the owner's private namespace. Legacy navigation without a read receipt retains the original A-bound behavior.

- The database refresh trusts that the operator imported the intended repository snapshots. The benchmark verifies Git ancestry, while the product API receives immutable imported text and commit IDs.

## Commits

```text
b16f89c Preserve trailing blank lines in exact citation intervals
709add1 Map exact citations across Git hunks and stable symbols
22e91fa Freeze thirty real descendant snapshots for freshness evaluation
d605660 Refresh published citation scopes through the durable maintenance path
1e0c02e Measure selective freshness mapping and paid re-verification
e9e303c Finish deleted spans without funding and verify only queued units
8f874ba Benchmark exact locator controls with complete source line endings
df72092 Document selective refresh and generate its headline results
509f3fa Carry verified standalone source observations through refresh
```

The final results commit contains this handoff, raw outcomes, journal and verification evidence.

## Commands

```bash
py=/tmp/devtutor-final/bin/python
sha256sum -c eval/datasets/freshness-v1.sha256
"$py" -m scripts.eval_freshness --output eval/results/2026-12-11-freshness
"$py" -m scripts.eval_freshness --output eval/results/2026-12-11-freshness --live dry
"$py" -m scripts.eval_freshness --output eval/results/2026-12-11-freshness --live resume
"$py" -m scripts.eval_freshness --output eval/results/2026-12-11-freshness --report --readme eval/README.md
"$py" -m scripts.eval_freshness --output /tmp/devtutor-r6-reproduced --cache /tmp/devtutor-r6-history-clean
"$py" -m scripts.eval_citations --dataset eval/datasets/public-source-holdout-v1.json --output /tmp/devtutor-r6-blank-locators
"$py" -m pytest -q tests/test_eval_citation_corruptions.py tests/test_public_source_eval.py tests/test_citation_intervals.py
"$py" -m pytest -q tests/test_knowledge_freshness.py tests/test_source_navigation_v163.py
git diff --name-only 53a03a3 -- '*.py' | xargs "$py" -m ruff check
git diff --name-only 53a03a3 -- '*.py' | xargs "$py" -m ruff format --check
"$py" -m mypy src
node --check src/careerforge/web/app.js
"$py" -m careerforge.cli.main knowledge refresh --help
```

The related controller used an isolated archive of the committed source.

```bash
cd /tmp/devtutor-r6-test-checkout
PYTHONPATH=/tmp/devtutor-r6-test-checkout/src "$py" scripts/run_tests.py \
  --workers 2 --timeout 7200 --label r6-related --output-dir /tmp/devtutor-r6-ci \
  tests/test_api.py \
  tests/test_checker_evidence_v166.py \
  tests/test_citation_intervals.py \
  tests/test_core_missing_records.py \
  tests/test_dependency_pagination.py \
  tests/test_desk_checker_successor.py \
  tests/test_dialogue_workflow_e2e.py \
  tests/test_eval_freshness.py \
  tests/test_evolution_commands_m6.py \
  tests/test_evolution_dependencies_repair.py \
  tests/test_evolution_gate_repair_v166.py \
  tests/test_evolution_graph_controls_m6.py \
  tests/test_freshness_mapping.py \
  tests/test_governance_postgres_v16.py \
  tests/test_incremental_maintenance_v16.py \
  tests/test_knowledge_freshness.py \
  tests/test_knowledge_integrity_regressions.py \
  tests/test_knowledge_lifecycle_regressions.py \
  tests/test_knowledge_postgres_integration.py \
  tests/test_knowledge_security.py \
  tests/test_langgraph_m2.py \
  tests/test_lexical_index_idempotence.py \
  tests/test_missing_quote_correction.py \
  tests/test_ordinary_checker_v166.py \
  tests/test_privacy_public_authority_v166.py \
  tests/test_public_review_erasure_v166.py \
  tests/test_quote_correction_v164.py \
  tests/test_runtime_ext_postgresql.py \
  tests/test_runtime_postgresql.py \
  tests/test_session_claim_m6.py \
  tests/test_session_claim_postgresql_m6.py \
  tests/test_session_controls_m3.py \
  tests/test_session_graph_m2.py \
  tests/test_session_graph_privacy.py \
  tests/test_source_manifest_cache.py \
  tests/test_taxonomy_governance_v16.py

cd /tmp/devtutor-r6-dependency-checkout
PYTHONPATH=/tmp/devtutor-r6-dependency-checkout/src "$py" scripts/run_tests.py \
  --workers 2 --timeout 7200 --label r6-dependencies --output-dir /tmp/devtutor-r6-ci-dependencies \
  tests/test_answer_completion_no_run_v166.py \
  tests/test_answer_completion_v166.py \
  tests/test_assessment_graph_m5.py \
  tests/test_atomic_streaming_v16.py \
  tests/test_build_execution_v164.py \
  tests/test_build_v16_integration.py \
  tests/test_consumer_context_v166.py \
  tests/test_dialogue_run_authority_v166.py \
  tests/test_evidence_answer_continuity_v166.py \
  tests/test_evolution_graph_privacy_m6.py \
  tests/test_evolution_replay_v16.py \
  tests/test_funding_source_scope.py \
  tests/test_github_v16.py \
  tests/test_goal_context_contract_integration.py \
  tests/test_independent_ingestion_audit_v163.py \
  tests/test_integration_cli_v166.py \
  tests/test_investigation_pagination_v163.py \
  tests/test_knowledge_loop_next.py \
  tests/test_knowledge_missing_records.py \
  tests/test_learning_events_v166.py \
  tests/test_learning_intent.py \
  tests/test_learning_loop_v16.py \
  tests/test_learning_projection_repair.py \
  tests/test_local_web.py \
  tests/test_model_assessment_v166.py \
  tests/test_preference_scope_rc4.py \
  tests/test_privacy_answer_completion_v166.py \
  tests/test_privacy_v16.py \
  tests/test_publication_validation_snapshot.py \
  tests/test_question_observables_v166.py \
  tests/test_required_facet_coverage.py \
  tests/test_runtime.py \
  tests/test_runtime_safety.py \
  tests/test_scoped_knowledge_review_v166.py \
  tests/test_scoped_review_read_completion_v166.py \
  tests/test_security_repair_v164_audit.py \
  tests/test_session_module_progress_v166.py \
  tests/test_session_plans_v166.py \
  tests/test_session_tutor_binding_v166.py \
  tests/test_shared_builds.py \
  tests/test_verified_quote_projection_v165.py
```
