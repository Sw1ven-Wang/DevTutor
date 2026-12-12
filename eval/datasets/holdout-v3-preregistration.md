# DevTutor holdout v3 preregistration

## Frozen inputs

The freeze contains [150 test questions](public-source-holdout-v3.json) and [60 Git targets](freshness-v3.json), with separate [question](public-source-holdout-v3.sha256) and [freshness](freshness-v3.sha256) digests. Holdout v1, holdout v2 and the earlier public-source datasets belong to development for this comparison.

Before drafting, the author selected three Python/Go pairs covering retry and backoff, TOML parsing, and formatting values for people. Eligibility required a full public clone, disjointness from the prior datasets, an allowlisted license at A, at least 21 default-branch first-parent commits by the cutoff, at least five supported UTF-8 source files and 500 source lines at A, and excerpts within the fixture contract. All six proposed repositories passed. The author recorded the selection before drafting and used all six repositories.

For each observed default branch, E is the first commit on the tip-to-root first-parent walk with a committer timestamp at or before `2026-12-01T00:00:00Z`. A is `E~20`. Questions and anchors were authored from Git blobs at A. The question dataset uses A as `commit` and E as `alternate_commit`. Each freshness series uses `E~18`, `E~16`, `E~14`, `E~12`, `E~10`, `E~8`, `E~6`, `E~4`, `E~2`, and E in ancestry order. The freshness manifest records full SHAs, ISO committer timestamps and the intersection of all cited paths for that repository with the Git diff from A, with rename detection disabled. Empty intersections are retained.

| Repository | Key | Language | License at A | Default branch | A | E |
| --- | --- | --- | --- | --- | --- | --- |
| `jd/tenacity` | `tenacity` | Python | [Apache-2.0](https://github.com/jd/tenacity/blob/e6ef84a1cebc01963106b1aecd598393054e0277/LICENSE) | `main` | `e6ef84a1cebc01963106b1aecd598393054e0277` | `aac059c906170ee7b6ce1aa086a226f3aded5c99` |
| `cenkalti/backoff` | `backoff` | Go | [MIT](https://github.com/cenkalti/backoff/blob/880170025c9e619abedb1faf0454d2c150cf8986/LICENSE) | `v7` | `880170025c9e619abedb1faf0454d2c150cf8986` | `ce2ae81589e4316be0722e20928b2f9a6d28335a` |
| `hukkin/tomli` | `tomli` | Python | [MIT](https://github.com/hukkin/tomli/blob/920e20b1cf495b63f6d4a6aa3cd5e4ff25f5f5a7/LICENSE) | `master` | `920e20b1cf495b63f6d4a6aa3cd5e4ff25f5f5a7` | `43a86ade8b795c6ef9b4ec53372a607cd1ed426f` |
| `BurntSushi/toml` | `gotoml` | Go | [MIT](https://github.com/BurntSushi/toml/blob/011fa2bc64cec3bb4ec450d11984f5e87b8e158c/COPYING) | `master` | `011fa2bc64cec3bb4ec450d11984f5e87b8e158c` | `d733fc535e4a9f3c454e421a87b90ade5d49bf31` |
| `python-humanize/humanize` | `humanize` | Python | [MIT](https://github.com/python-humanize/humanize/blob/a2006eabf832081cc60d8579d9d53789ed8d8d0b/LICENCE) | `main` | `a2006eabf832081cc60d8579d9d53789ed8d8d0b` | `74f1c4ab64388a8e3449b7004f2b4c9b30f61e6d` |
| `dustin/go-humanize` | `gohumanize` | Go | [MIT](https://github.com/dustin/go-humanize/blob/1b1d99a68861dff795f33e1e86eba4ef2b12602e/LICENSE) | `master` | `1b1d99a68861dff795f33e1e86eba4ef2b12602e` | `056ccdca489f68635174fd0a66e9a986eda74354` |

Snapshot counts cover regular Git blobs at A. Source counts include tests. Eligible publications count the 16-line excerpts that meet the fixture rules. The longest eligible excerpt is 1,415 characters. The paired run will materialize the index from the frozen snapshots.

| Key | First-parent commits through E | Snapshot blobs | Snapshot bytes | Source files | Source lines | Eligible publications | Gold spans |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tenacity` | 498 | 89 | 245,435 | 20 | 5,618 | 358 | 64 |
| `backoff` | 169 | 19 | 33,445 | 12 | 1,113 | 74 | 61 |
| `tomli` | 313 | 1,009 | 200,549 | 14 | 1,515 | 100 | 68 |
| `gotoml` | 399 | 802 | 369,255 | 30 | 10,219 | 648 | 69 |
| `humanize` | 474 | 89 | 407,332 | 13 | 3,671 | 234 | 79 |
| `gohumanize` | 173 | 37 | 79,504 | 25 | 2,597 | 168 | 68 |
| Total | 2,026 | 2,045 | 1,335,520 | 114 | 24,733 | 1,582 | 409 |

## Questions and review

Each repository contributes five questions in each of the four single-repository tasks. The pairs `tenacity`/`backoff`, `tomli`/`gotoml` and `humanize`/`gohumanize` each contribute ten comparisons with answer-bearing evidence on both sides. Every row has `split=test`. Freshness covers 180 question–repository sides across ten targets per repository, for 1,800 units.

| Task | Questions | Names an identifier | Uses a paraphrase | Gold spans |
| --- | ---: | ---: | ---: | ---: |
| `locate_symbol` | 30 | 30 | 0 | 30 |
| `teach_concept` | 30 | 12 | 18 | 63 |
| `explain_project_architecture` | 30 | 18 | 12 | 111 |
| `explain_implementation` | 30 | 18 | 12 | 55 |
| `compare_projects` | 30 | 12 | 18 | 150 |
| Total | 150 | 90 | 60 | 409 |

The boolean `names_identifier` marks deliberate references to case-sensitive source names, including qualified names and environment switches. Ordinary prose and example inputs count as paraphrases. Half of the 120 non-locate questions name an identifier. Each repository contributes eight named non-locate single-project questions and each pair contributes four named comparisons. The static check matched every label against scoped source declarations and the environment switch lookup. Locate prompts use varied phrasing and cover public and private declarations, with one definition-line span each. Evidence ranges were selected independently of fixture boundaries. Gold ranges span 1 to 28 lines. The numbers of questions with one through eight spans are 53, 26, 27, 20, 9, 9, 4 and 2.

The author separately reviewed all 150 prompts and evidence spans at A for answerability, scope, overlap and sufficient support. The same author performed both passes to keep the prompts within the authoring assignment. Independent human review remains pending. The second pass revised 82 rows, including wording in 43 and evidence in 73. It replaced three overlapping single-project prompts with questions about disabling an elapsed-time limit, repeated ordinary table headings, and singular byte wording for negative inputs. The pass also clarified the retry condition during a pause and added the pinned Go timezone construction to the TOML date comparison. It removed incidental source-name tokens from paraphrased prompts.

| Rows revised | Task and row suffixes |
| --- | --- |
| `tenacity` | `c02`, `c03`, `c05`, `a01`–`a05`, `i01`–`i05` |
| `backoff` | `c01`, `c03`, `c05`, `a02`, `a04`, `a05`, `i01`, `i03`–`i05` |
| `retries` | `x01`–`x05`, `x07`–`x10` |
| `tomli` | `c01`, `c03`, `c04`, `a02`, `a04`, `a05`, `i05` |
| `gotoml` | `c01`, `c04`, `c05`, `a02`, `a05`, `i01`, `i03`, `i04` |
| `tomls` | `x03`–`x10` |
| `humanize` | `c01`–`c03`, `c05`, `a01`–`a05`, `i01`, `i04`, `i05` |
| `gohumanize` | `c01`–`c03`, `a03`, `a04`, `i02`, `i04`, `i05` |
| `readable` | `x01`–`x03`, `x05`, `x07`, `x08`, `x10` |

## Scoring and controls

- **Retrieval.** The primary outcome is overall `hybrid_rerank` Recall@5. A hit overlaps an inclusive gold interval in the same repository, commit and path. Recall@5 and Recall@10 count recovered gold spans, MRR uses the first hit, and nDCG@10 gives binary gain to a position recovering any new span. Macro-average across questions. Record p50 and p95 query latency excluding setup, indexing and grading. Use the existing `lexical`, `symbol`, `vector`, `product_offline`, `hybrid_rrf_offline`, `hybrid_rrf` and `hybrid_rerank` arms.
- **Offline citations.** Keep the existing source-window, authorization, quote and lexical advisory checks and exact-quote literal controls. Report `wrong_file`, `shifted_range`, `out_of_range`, `absent_quote`, `unrelated_lines` and `different_commit` with detected, available and unavailable counts. An advisory warning counts as a flag. False rejection is the ratio of flagged correct controls to all correct controls.
- **Live citations.** Direct location bypasses Tutor review. Use the existing stage-blind support grader on both draft and reviewed citation occurrences and match supported retention by pinned locator and quote hash. Report error counts and rates at both stages, supported retention, cited-question coverage, and scored, failed and skipped counts. Calibrate on the existing 12-question v2 development sample. If approved and funded, use the same ordered 120 eligible holdout questions once per revision without score-driven retries. A reduced pass is partial and cannot supply the live headline.
- **Freshness.** A unit is affected when any gold anchor is absent from the corresponding target interval projected by Git's histogram diff. Keep the `file`, `line_overlap` and `content` predictions, complete-quote checks and existing symbol identity rules. Report TP, FP, FN, TN, precision, recall, F1, false rejection, re-verification load, work saved, exact shifted remaps, and per-commit p50 and p95. Live re-verification, if separately authorized, calibrates on existing affected development rows with a target excerpt and follows the existing content-affected eligibility rule.

## Environment and execution

Use Python 3.12, SQLite, identical dependency versions and CPU configuration, FastEmbed `0.9.1` and ONNX Runtime `1.32.0`. Pin `BAAI/bge-small-en-v1.5` to Qdrant revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55` and `Xenova/ms-marco-MiniLM-L-6-v2` to Xenova revision `a09144355adeed5f58c8ed011d209bf8ee5a1fec`. Use 16-line source publications including tests, the 12,000-byte evidence budget and a limit of 10 publications per project. For authorized live work, use `gpt-6.1-terra` and identical model settings and stage-blind grading. Apply the USD 2.00 live citation ceiling and the separate USD 1.50 freshness re-verification ceiling, each across its pair of runs. Project combined spend on development data, reserve before dispatch, and record usage in append-only journals. Stop on inadequate funds or unreconciled usage. [Evaluation protocol](../README.md)

1. Verify both data digests from the freeze commit. Use baseline `327c2cce3d3b8b235246570464c0013ecc3fc19f`. Select one later candidate using development evidence and lock its full Git SHA and the common evaluator, flags, prompts and model settings before exposing the frozen questions to anyone tuning the candidate. Record the freeze SHA and the exact candidate SHA before running either revision. Candidate selection is pending at dataset freeze.
2. Build one read-only source/index checkpoint from the frozen inputs using the same evaluator for both revisions. Run baseline once, then candidate once, preserving question and arm order. Use clean worktrees, a fresh SQLite copy and separate outputs per run, the same off-holdout warm-up, one idle host, one worker and fixed thread counts. Record checkpoint counts, host, threads, peak memory, model and dependency versions, load and run window. Keep profiling wrappers outside the headline runs.
3. Publish overall and per-task retrieval for all seven arms, offline citation controls by corruption type, live citation results by eligible task with coverage, usage and spend, and freshness by repository and strategy. Include MRR, comparison Recall@5, both latency percentiles, reviewed citation errors with supported retention and coverage, and freshness precision with recall alongside the primary outcome. Report quality degradations. Use paired 95% bootstrap intervals with 10,000 draws and seed 42, resampling within tasks for retrieval and whole questions with their citation occurrences for live outcomes. Report the range across project pairs for retrieval, and the affected-unit count, pair range and leave-one-repository-out sensitivity for freshness.
4. Retain ranked spans, scores, corruption controls, grading records, per-unit freshness decisions, timings, coverage, failures and usage. Retire the set into development after publication. If a discovered defect invalidates the run, publish it and freeze a new independent set for any subsequent headline.

## Freeze validation

`python3 -m scripts.eval_dataset --dataset eval/datasets/public-source-holdout-v3.json --cache <public-git-cache>` validated 409 anchors for 150 questions. Independent Git checks verified all six A/E pairs and all 60 target object IDs, first-parent offsets, ancestry, committer timestamps and changed cited paths. They covered all 1,800 declared question–repository–target units. Both digests verified. Freeze work comprised source inspection and dataset validation. Paired measurements and any paid work remain pending.
