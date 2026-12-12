# DevTutor holdout v2 preregistration

## Frozen inputs

The freeze contains the [150 test questions](public-source-holdout-v2.json) and [60 Git targets](freshness-v2.json), with separate [question](public-source-holdout-v2.sha256) and [freshness](freshness-v2.sha256) digests. The questions and evidence were authored from Git blobs at A. The author used the six previously unused repositories in the proposal. All six passed public clone, language, snapshot size, and default-branch history checks before question drafting. No repository was replaced.

For each default branch, E is the first commit on the tip-to-root first-parent walk with a committer timestamp at or before `2026-12-01T00:00:00Z`. A is `E~20`. The question dataset uses A as `commit` and E as `alternate_commit`. Each freshness series uses `E~18`, `E~16`, `E~14`, `E~12`, `E~10`, `E~8`, `E~6`, `E~4`, `E~2`, and E, in that order. The freshness manifest pins every target by full SHA, with its committer timestamp and the intersection of cited A paths and the no-renames Git diff from A. Empty intersections are retained.

| Repository | Key | Language | Default branch | A | E |
| --- | --- | --- | --- | --- | --- |
| `theskumar/python-dotenv` | `pydotenv` | Python | `main` | `751f8c148222e58aa173c83c4e5e6cfccb2cc124` | `4fbc6ff07215367ece731006855e732d1405992c` |
| `joho/godotenv` | `godotenv` | Go | `main` | `32e64fa834a9f5fcfe7506c2c603d6535da7eb83` | `97a2850142438b3c357c1d3439e325181afdcc1d` |
| `tkem/cachetools` | `cachetools` | Python | `master` | `b4c315805a4e98f88ce964537458e7a0c44a4bc0` | `afea596492ec647b5e2859a4df6417a8e80177f6` |
| `hashicorp/golang-lru` | `golru` | Go | `main` | `e776d9598a9d91498883d9ccbd73471e2f922ee9` | `2bb29091a6c341aba625d23fea354c4fbaef5d6f` |
| `python-semver/python-semver` | `pysemver` | Python | `master` | `94debf9d3e714ccb08ca7c0199b5bce96cfd7687` | `5e3598e1663ddb153633fa8aa9f6ecd50b2ddc3a` |
| `Masterminds/semver` | `gosemver` | Go | `master` | `ebda872fa10e6cc730c5973bbdb512b9511eb65e` | `dd2b995c61c39ddd668b23ac919b04d607be35ab` |

Snapshot counts cover regular Git blobs at A. The publication counts are a static census of eligible 16-line excerpts using the documented fixture rules, including tests. The longest eligible excerpt is 1,040 characters. Index materialization is part of the later paired run.

| Key | Snapshot blobs | Snapshot bytes | Source-language files | Source lines | Eligible publications | Gold spans |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `pydotenv` | 42 | 133,246 | 20 | 3,243 | 213 | 78 |
| `godotenv` | 20 | 42,409 | 5 | 1,205 | 77 | 54 |
| `cachetools` | 46 | 314,894 | 22 | 6,324 | 406 | 63 |
| `golru` | 28 | 103,418 | 14 | 3,619 | 229 | 77 |
| `pysemver` | 120 | 648,748 | 32 | 4,008 | 266 | 72 |
| `gosemver` | 20 | 121,573 | 8 | 3,709 | 236 | 79 |
| Total | 276 | 1,364,288 | 101 | 22,108 | 1,427 | 423 |

## Questions and review

Each repository has five questions in each single-repository task and appears on one side of ten comparisons. The pairs are `pydotenv` and `godotenv`, `cachetools` and `golru`, and `pysemver` and `gosemver`. Every comparison has answer-bearing evidence on both sides. Freshness uses 180 question-repository sides, including both sides of the 30 comparisons, across ten targets per repository for 1,800 units. All 150 rows have `split=test`.

| Task | Questions | Names an identifier | Uses a paraphrase | Gold spans |
| --- | ---: | ---: | ---: | ---: |
| `locate_symbol` | 30 | 30 | 0 | 30 |
| `teach_concept` | 30 | 6 | 24 | 68 |
| `explain_project_architecture` | 30 | 12 | 18 | 89 |
| `explain_implementation` | 30 | 12 | 18 | 61 |
| `compare_projects` | 30 | 9 | 21 | 175 |
| Total | 150 | 69 | 81 | 423 |

Each row records `names_identifier`. The field covers deliberate use of a case-sensitive code name such as a function, method, class, alias or environment switch. Example inputs and ordinary domain terminology are counted as prose. Among the 120 non-locate prompts, 39 (32.5%) name identifiers and 81 (67.5%) use paraphrases. The declared function, type and alias token check agreed with all 150 labels. Each repository contributes five named questions among its 15 non-locate single-project questions, and each pair contributes three named comparisons. Gold intervals were selected independently of chunk boundaries. They range from 1 to 28 lines. The distribution of one through nine spans per prompt is 54, 35, 16, 15, 10, 6, 8, 5, and 1.

The author performed a separate semantic review against A, checking every prompt and every evidence span for answerability, scope, distinctness, and minimal support. This was a second pass by the same author. Independent human review remains pending. The pass revised 64 rows, including 47 prompts and gold intervals in 48 rows. It replaced five overlapping prompts with questions about quoted setting names (`dotenv-x02`), newline serialization (`dotenv-x07`), an export directive boundary (`godotenv-c03`), membership after eviction (`golru-c02`), and zero padding in version suffixes (`semvers-x02`). Other edits specified the input where it mattered, removed incidental matches to code names in paraphrases, and tightened or supplemented gold ranges. For example, `caches-x02` now specifies default size accounting and `golru-i01` includes the lower-level call that supplies the eviction callback arguments.

| Rows revised | Task and row suffixes |
| --- | --- |
| `pydotenv` | `c01`, `c02`, `c03`, `i01`, `i02` |
| `godotenv` | `c03`, `a03`, `a04`, `i01`, `i02` |
| `dotenv` | `x02`, `x03`, `x06`, `x07` |
| `cachetools` | `c01`, `c02`, `c03`, `c04`, `c05`, `a01`, `a02`, `a03`, `i01`, `i02`, `i03`, `i05` |
| `golru` | `c02`, `c03`, `a02`, `i01`, `i03`, `i04` |
| `caches` | `x01`, `x02`, `x03`, `x04`, `x05`, `x07`, `x08`, `x10` |
| `pysemver` | `c01`, `c02`, `a01`, `a02`, `a03`, `a05`, `i03`, `i04` |
| `gosemver` | `c02`, `c03`, `c04`, `a01`, `i01`, `i02`, `i05` |
| `semvers` | `x01`, `x02`, `x03`, `x04`, `x05`, `x06`, `x07`, `x09`, `x10` |

## Scoring and controls

- **Retrieval.** Use the existing scorer. A hit overlaps an inclusive gold interval in the same repository, commit, and path. Recall@5 and Recall@10 count recovered gold spans, MRR uses the first hit, and nDCG@10 gives binary gain to a position recovering any new span. Macro-average across questions. Record p50 and p95 query latency excluding setup, indexing, and grading. Use the existing seven arms, `lexical`, `symbol`, `vector`, `product_offline`, `hybrid_rrf_offline`, `hybrid_rrf`, and `hybrid_rerank`.
- **Offline citations.** Keep source-window, authorization, quote, and lexical advisory checks and exact-quote literal controls. Report all existing corruption types, `wrong_file`, `shifted_range`, `out_of_range`, `absent_quote`, `unrelated_lines`, and `different_commit`, with detected, available, and unavailable counts. An advisory warning counts as a flag. False rejection is flagged correct controls divided by all correct controls.
- **Live citations.** Direct location bypasses Tutor review. Use the existing stage-blind support grader on draft and reviewed citation occurrences and match supported retention by pinned locator and quote hash. Report independent error counts and rates at both stages, supported retention, cited-question coverage, and scored, failed, and skipped counts. Calibrate on the existing 12-question v2 development sample. If approved and funded, use the same ordered 120 eligible holdout questions once per revision. A reduced pass must be explicitly partial and cannot supply the live headline.
- **Freshness.** A unit is affected when any gold anchor is absent from the corresponding target interval projected by Git's histogram diff. Keep the existing `file`, `line_overlap`, and `content` predictions, complete-quote checks and existing symbol identity rules. Report TP, FP, FN, TN, precision, recall, F1, false rejection, re-verification load and work saved, exact shifted remaps, and per-commit p50 and p95. Live re-verification, if separately authorized, calibrates on existing affected development rows with a target excerpt and uses the existing content-affected eligibility rule.

## Environment and execution

Use Python 3.12, SQLite, the same dependency versions and CPU configuration for both runs, FastEmbed `0.9.1`, and ONNX Runtime `1.32.0`. Pin `BAAI/bge-small-en-v1.5` to Qdrant revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55` and `Xenova/ms-marco-MiniLM-L-6-v2` to Xenova revision `a09144355adeed5f58c8ed011d209bf8ee5a1fec`. Use 16-line source publications, the 12,000-byte evidence budget, and the limit of 10 publications per project. Use the exact `gpt-6.1-terra` ID for authorized live work and identical model settings and stage-blind grading for both revisions. Apply the README's USD 2.00 live citation ceiling and separate USD 1.50 freshness re-verification ceiling, each shared across its paired work. Project combined spend from development rows and reserve before dispatch with append-only usage records. Stop on inadequate funds or unreconciled usage. [Evaluation protocol](../README.md)

1. Verify both digests from the freeze commit and record the freeze SHA and the exact candidate SHA before running either revision. Build a common source/index checkpoint from the frozen inputs. Keep the inputs and evaluator identical and use a fresh SQLite copy, separate outputs, the same warm-up off the holdout, one worker, and fixed thread counts for each revision.
2. Run baseline `f0952973af7d4d65447023fe65af07cc47740480` once, then the locked candidate once. Use identical question and arm order. Record model settings, checkpoint counts, host, thread counts, memory, versions, load, and run window. Any paid phase requires separate express budget authorization.
3. Publish overall and per-task retrieval (seven arms by six strata), offline citation controls by corruption type, live citation results by eligible task with usage and spend, and freshness by repository and strategy. Report paired 95% bootstrap intervals with 10,000 draws and seed 42 for retrieval and live citation deltas, and leave-one-repository-out sensitivity for freshness. Include the observed number of affected freshness units and the range across project pairs. Keep ranked spans, raw scores, grades, timings, coverage, failures, and usage records. After publication, retire the holdout into development. If a defect invalidates a run, publish it and freeze a new independent set for any new headline.

## Freeze validation

`python3 -m scripts.eval_dataset --dataset eval/datasets/public-source-holdout-v2.json` validated 423 anchors and 150 questions. Independent Git checks verified all 60 target object IDs, first-parent offsets, ancestry, committer timestamps, and changed cited paths. The checks covered all 1,800 declared question-repository-target units. Freeze work comprised dataset validation and source inspection. Benchmark runs and paid calls are pending separate execution.
