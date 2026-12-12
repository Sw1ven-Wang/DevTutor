# Round 9 development evidence

Locked candidate `167192e29b3f2285faaac1c11e0dffda64156c0b`. Baseline `327c2cce3d3b8b235246570464c0013ecc3fc19f`. H2 is former holdout v2 and is development data here. The new holdout and its freshness fixtures stayed sealed.

The H2 candidate returned **60.95% / 0.677** against **44.49% / 0.506**. R@5 moved by +16.46 points with 52 wins, 87 ties and 11 losses. The exploratory paired question bootstrap with 10,000 draws and seed 327 gave [+10.61, +22.51] points. These intervals omit configuration selection and repository clustering.

## Kept and reverted

| Change | Disposition | Measured reason |
| --- | --- | --- |
| A0 · definition questions | Kept | All six previous zero-result definition prompts rose to rank one. H2 LOCATE rose from 76.7% to 96.7%. |
| A1 · Jina encoder | Kept | Matched fixed-unit controls moved 55.83% / 0.643 → 60.47% / 0.684. The index receives the approved paths and verbatim citation text, subject to the existing 4,000-byte model-input limit. |
| A2 · fusion, test prior, scoped comparison and hydration | Kept | H2 p95 3.09 s. The eight test controls returned 75.00% / 0.604. Both comparison projects were hit on 10/30 versus 8/30 with one shared question. Comparison R@5 and MRR were 23.87% / 0.486 vs 24.65% / 0.533. |
| B1 · symbol boundaries | Reverted | Caps of 16 and 32 lines. symbols16 64.05% / 0.661 (n=363), symbols32 63.95% / 0.673 (n=363). The 32-line cap improved H2 containment and lost overlap recall. |
| B2 · search descriptions | Reverted | Free and Terra text as low-weight lexical votes. free_desc_0.1 64.31% / 0.653 (n=363), free_desc_0.25 62.83% / 0.645 (n=363), terra_desc_0.1 65.17% / 0.671 (n=363), terra_desc_0.25 64.82% / 0.677 (n=363). Both free weights lost pooled R@5 and MRR. Terra improved MRR and lowered R@5. |
| B3 · one-hop AST calls | Reverted | Unique resolves within the same repository and pin. ast_0.1 65.21% / 0.667 (n=363), ast_0.25 65.45% / 0.665 (n=363), ast_0.5 64.29% / 0.661 (n=363). The graph weights with higher recall lowered MRR or architecture recall. |
| B4 · per-byte allocation and children | Reverted | Complete budgeted evidence, plus 8-, 12- and 16-line body windows. marginal_cost 65.90% / 0.666 (n=363), child8 50.58% / 0.517 (n=363), child12 54.63% / 0.563 (n=363), child16 56.26% / 0.585 (n=363). Marginal allocation improved R@5 by less than one point and lowered MRR. All child lengths lost R@5 and MRR. |

## H2 quality

| Arm | Macro R@5 / MRR | Path |
| --- | --- | --- |
| 327c2cc hybrid rerank | 44.49% / 0.506 | Historical production retrieval |
| A0 LOCATE grammar | 48.49% / 0.546 | Fixed-input replay of the LOCATE change |
| BGE-small encoder control | 55.83% / 0.643 | Fixed-unit replay with the same fusion, symbol vote and allocation |
| Jina encoder control | 60.47% / 0.684 | Fixed-unit replay with the same fusion, symbol vote and allocation |
| A1 only | 55.05% / 0.615 | Full retrieval with Jina and the original MiniLM rerank |
| Combined candidate | 60.95% / 0.677 | Full retrieval, including selection writes |

| Measure | 327c2cc | Candidate |
| --- | --- | --- |
| R@5 | 0.445 | 0.610 |
| R@10 | 0.445 | 0.610 |
| MRR | 0.506 | 0.677 |
| nDCG@10 | 0.416 | 0.578 |
| Full containment | 0.281 | 0.389 |
| All gold spans | 0.293 | 0.460 |
| Empty | 0.040 | 0.000 |
| Units per prompt | 3.840 | 4.013 |

| Slice | Questions | 327c2cc R@5 / MRR | Candidate R@5 / MRR |
| --- | --- | --- | --- |
| Paraphrased | 81 | 28.71% / 0.325 | 46.92% / 0.522 |
| Named | 69 | 63.01% / 0.719 | 77.42% / 0.860 |
| Named, LOCATE excluded | 39 | 52.50% / 0.682 | 62.61% / 0.778 |
| compare_projects | 30 | 16.27% / 0.308 | 23.87% / 0.486 |
| explain_implementation | 30 | 54.39% / 0.544 | 70.33% / 0.725 |
| explain_project_architecture | 30 | 45.00% / 0.514 | 51.00% / 0.522 |
| locate_symbol | 30 | 76.67% / 0.767 | 96.67% / 0.967 |
| teach_concept | 30 | 30.11% / 0.397 | 62.89% / 0.686 |
| pydotenv (touching) | 30 | 45.63% / 0.581 | 59.48% / 0.678 |
| godotenv (touching) | 30 | 54.96% / 0.625 | 73.81% / 0.786 |
| cachetools (touching) | 30 | 30.47% / 0.369 | 54.17% / 0.556 |
| golru (touching) | 30 | 38.53% / 0.456 | 46.28% / 0.586 |
| pysemver (touching) | 30 | 31.11% / 0.331 | 44.78% / 0.633 |
| gosemver (touching) | 30 | 38.00% / 0.478 | 50.11% / 0.633 |
| cachetools / golru | 10 | 14.75% / 0.300 | 14.18% / 0.275 |
| pydotenv / godotenv | 10 | 24.88% / 0.475 | 34.76% / 0.683 |
| pysemver / gosemver | 10 | 9.17% / 0.150 | 22.66% / 0.500 |
| One gold span | 54 | 70.37% / 0.656 | 88.89% / 0.835 |
| Two gold spans | 35 | 38.57% / 0.395 | 64.29% / 0.679 |
| Three gold spans | 16 | 50.00% / 0.740 | 62.50% / 0.708 |
| Four or more gold spans | 45 | 16.07% / 0.330 | 24.28% / 0.476 |

## Pooled development trials

The pooled replay uses the pinned source from V2 and the former H1 and H2 datasets. V1 questions are already in V2. H2 uses exact canonical singleton pack costs. Older symbol and child fixture costs use estimated pack overhead. Trial runs use pinned Jina inference and the existing overlap scorer. The syntax-change, graph, description and allocation numbers measure offline trials over the authorized development excerpts.

| Trial | n | Overall R@5 / MRR | Paraphrased R@5 / MRR | Full containment | All spans | Both projects (compares) |
| --- | --- | --- | --- | --- | --- | --- |
| Phase A control (replay) | 363 | 65.21% / 0.667 | 62.35% / 0.623 | 52.72% | 51.24% | 28.57% |
| lex_0 | 363 | 64.52% / 0.670 | 61.61% / 0.625 | 52.40% | 50.96% | 28.57% |
| lex_0.25 | 363 | 65.70% / 0.669 | 63.07% / 0.626 | 53.18% | 51.52% | 28.57% |
| lex_1 | 363 | 63.75% / 0.669 | 61.20% / 0.625 | 51.34% | 48.76% | 20.63% |
| lex_3 | 363 | 63.13% / 0.649 | 60.42% / 0.600 | 50.34% | 47.93% | 15.87% |
| test_1 | 363 | 60.92% / 0.626 | 57.90% / 0.573 | 49.96% | 47.38% | 20.63% |
| test_3 | 363 | 63.43% / 0.645 | 60.54% / 0.596 | 51.46% | 50.41% | 22.22% |
| hydrate_8 | 363 | 65.21% / 0.667 | 62.35% / 0.623 | 52.72% | 51.24% | 28.57% |
| hydrate_24 | 363 | 65.21% / 0.667 | 62.35% / 0.623 | 52.72% | 51.24% | 28.57% |
| shared_query | 363 | 65.49% / 0.673 | 62.70% / 0.629 | 52.83% | 51.52% | 28.57% |
| free_desc_0.1 | 363 | 64.31% / 0.653 | 61.43% / 0.608 | 51.90% | 50.14% | 28.57% |
| free_desc_0.25 | 363 | 62.83% / 0.645 | 59.61% / 0.598 | 50.52% | 48.21% | 28.57% |
| ast_0.1 | 363 | 65.21% / 0.667 | 62.35% / 0.624 | 52.54% | 51.52% | 26.98% |
| ast_0.25 | 363 | 65.45% / 0.665 | 62.70% / 0.622 | 52.56% | 51.24% | 26.98% |
| ast_0.5 | 363 | 64.29% / 0.661 | 61.39% / 0.618 | 51.37% | 49.86% | 23.81% |
| marginal_cost | 363 | 65.90% / 0.666 | 63.28% / 0.622 | 53.41% | 51.79% | 28.57% |
| child8 | 363 | 50.58% / 0.517 | 46.47% / 0.467 | 38.09% | 36.91% | 14.29% |
| child12 | 363 | 54.63% / 0.563 | 50.62% / 0.513 | 42.29% | 40.22% | 17.46% |
| child16 | 363 | 56.26% / 0.585 | 52.58% / 0.536 | 47.05% | 41.60% | 15.87% |
| symbols16 | 363 | 64.05% / 0.661 | 60.94% / 0.623 | 54.20% | 49.86% | 30.16% |
| symbols32 | 363 | 63.95% / 0.673 | 59.86% / 0.622 | 57.29% | 50.14% | 36.51% |
| terra_desc_0.1 | 363 | 65.17% / 0.671 | 62.30% / 0.627 | 52.61% | 51.24% | 28.57% |
| terra_desc_0.25 | 363 | 64.82% / 0.677 | 62.01% / 0.634 | 52.21% | 50.96% | 25.40% |
| minilm8 | 363 | 65.22% / 0.673 | 62.59% / 0.630 | 52.49% | 50.69% | 23.81% |

Full product-path candidate results cover 363 dev prompts at 65.18% / 0.668. The eight separate test controls returned identical spans with the prior enabled and disabled.

H2 paraphrase slices use the dataset annotations. The older datasets lack the same annotation, so their replay split uses explicit backticked identifiers in the question.

The materialization probe published 50 symbol and child windows across Godotenv and python-dotenv through the normal pipeline with the synthetic fixture reviewer. All 50 quotes passed an independent reread and matched the H2 replay costs with the benchmark's deterministic fixture identifiers.

The live CPU MiniLM depth-eight H2 replay measured 60.29% / .676 against 61.03% / .674 at depth zero. Depth eight added about 219 seconds to the H2 replay while evaluator processes were concurrent.

The baseline keyword-style BGE experiment used caps of 16 and 32 lines as additional fixed-encoder controls. Their H2 results were 55.1% / .662 and 56.5% / .685 against the fixed 16-line control at 55.9% / .627.

| Task | Replay control | Best free-description R@5 | Best AST R@5 | Marginal-cost R@5 |
| --- | --- | --- | --- | --- |
| compare_projects | 34.05% / 0.502 | 32.95% | 35.47% | 33.52% |
| explain_implementation | 63.69% / 0.707 | 63.24% | 65.69% | 65.36% |
| explain_project_architecture | 56.84% / 0.538 | 54.51% | 56.18% | 57.62% |
| locate_symbol | 94.67% / 0.940 | 94.67% | 94.67% | 94.67% |
| teach_concept | 71.82% / 0.620 | 71.82% | 71.38% | 73.16% |

### Leave-one-repository-out

The six H2 repository folds choose settings by training R@5, breaking ties on MRR. Folds remove all prompts touching the excluded repository from training, including comparisons, and then score those prompts. Each H2 comparison belongs to both corresponding test folds. The shipped task settings follow the scoped comparison design and its higher two-sided coverage.

| Excluded repository | Train prompts | Excluded prompts | Replay winner | Excluded R@5 / MRR | Phase A on excluded prompts |
| --- | --- | --- | --- | --- | --- |
| pydotenv | 333 | 30 | lex_0.25 | 60.03% / 0.661 | 59.48% / 0.678 |
| godotenv | 333 | 30 | lex_0.25 | 74.37% / 0.772 | 73.81% / 0.786 |
| cachetools | 333 | 30 | lex_0.25 | 55.06% / 0.592 | 54.59% / 0.575 |
| golru | 333 | 30 | lex_0.25 | 47.17% / 0.606 | 46.70% / 0.606 |
| pysemver | 333 | 30 | lex_0.25 | 45.25% / 0.617 | 44.78% / 0.600 |
| gosemver | 333 | 30 | lex_0.25 | 49.47% / 0.600 | 50.11% / 0.600 |

## Runtime and indexing

| H2 task | Questions | p50 s | p95 s |
| --- | --- | --- | --- |
| overall | 150 | 2.303 | 3.093 |
| compare_projects | 30 | 2.721 | 3.141 |
| explain_implementation | 30 | 2.211 | 3.040 |
| explain_project_architecture | 30 | 2.222 | 3.293 |
| locate_symbol | 30 | 2.005 | 2.554 |
| teach_concept | 30 | 2.394 | 3.031 |

Historical baseline p50/p95 6.81/18.57 s. The independent run using precomputed pinned vectors measured 0.71/1.40 s. Both runs on the candidate returned identical ranked source spans. The production-rebuilt index met the 5 s p95 target under concurrent development jobs.

H2 median 2788 SQL statements per request and mean 4.01 delivered units and supported claims because each fixture unit contains one claim. The budget is 12,000 canonical UTF-8 bytes. Query time includes final selection writes. Local-path candidate counts describe the validated shortlist.

| Hydration cap per project | H2 R@5 / MRR | p95 s | Median SQL statements |
| --- | --- | --- | --- |
| 8 | 60.95% / 0.677 | 2.015 | 2682.0 |
| 12 | 60.95% / 0.677 | 3.093 | 2788.5 |
| 24 | 60.95% / 0.677 | 2.121 | 3106.5 |

The hydration depth timings were collected under different shared-host loads. The shipped cap of 12 preserves four more candidate positions than eight for support validation and backfill.

The A1-only stage measured 15.78/29.67 s p50/p95 using exhaustive pack hydration and the earlier reranker. That run shared the host with the encoder trials and offline tests.

The caches comparison probe `caches-x01` used 60,530 SQL statements on the exhaustive path and 6,318 on the bounded path.

The 8 repeated semantic requests with no additional embedding had median latency 0.823 s. The full H2 timing pass used unique prompts.

Model startup 0.750 s, first encoding 35.3 ms, 30 warm queries at 35.0/40.9 ms p50/p95. Warm-process peak RSS 977.6 MiB.

| Repository | Vector rows | Full index seconds |
| --- | --- | --- |
| pydotenv | 213 | 133.51 |
| godotenv | 77 | 50.06 |
| cachetools | 406 | 261.33 |
| golru | 229 | 241.85 |
| pysemver | 266 | 406.45 |
| gosemver | 236 | 592.94 |

Full index wall time 1686.15 s and indexing process peak RSS 1516.9 MiB.

Unchanged reindex 672.96 s. Checkpoint size 142.70 MiB, including reviewed knowledge and both vector profiles.

Godotenv alternate pin `97a2850142438b3c357c1d3439e325181afdcc1d` indexed 86 publications in 164.71 s. 13 identical inputs reused vectors and 73 needed encoding. Source import and fixture review took 123.12 s.

## Paid description trial

The pilot projected $0.9062. 138 billed calls produced 2207 summaries from 347,806 input tokens (0 cached) and 82,573 output tokens for **$0.760671**. Development calls were capped at $1.30 and $0.70 was reserved within the $2.00 round cap. There were 0 unreconciled reservations. All calls used pinned development excerpts and the exact model ID `gpt-6.1-terra`. [Terra rates](https://openai.com/index/introducing-gpt-6-1-terra/)

## Verification and evaluation lock

Python 3.12 completed all 4252 selected offline cases across two runs. The first reached its 120-minute limit. The follow-up ran the 1045 remaining cases. Totals were 4248 passed, 4 skipped.

Ruff lint and formatting passed across 546 files. Mypy passed across 218 source files. The script suite passed 34 tests, the focused model and ranking suite passed 12 tests, and native PostgreSQL/Redis passed three tests. A separate live local Jina fixture returned the same ranked repository paths on SQLite and PostgreSQL.

Python 3.13 passed 135 focused tests. The full offline suite ran on Python 3.12. The independent competing-head and blank-line probes passed 10 tests. The Git payload checksum verification passed on the locked candidate.

The independent comparison probe kept shared symbols when swapping source order and returned the one reviewed side when the other side had no approved evidence.

Offline citation detection found 2439/2537 applicable corruptions across six kinds and accepted all 423 correct controls. One unrelated-lines corruption lacked a valid alternative. Freshness matched the content-sensitive oracle on 1,800 question/descendant pairs across 60 commits and remapped all 1706 shifted unchanged spans exactly.

The final paired evaluation should run the seven existing evaluator arms on identical fixed 16-line fixtures with no paid summaries. Lexical and symbol arms measure their standalone channels. Vector measures only the encoder and distance. Product offline and hybrid RRF offline use their existing non-vector paths. Hybrid RRF and hybrid rerank run task-aware local fusion on the candidate, where the cross-encoder is disabled for local code ranking. The baseline hybrid rerank retains the original MiniLM stage.

Use separate caches, warm pinned CPU models, one evaluator worker and one model thread. Preserve the 12,000-byte evidence limit, the existing scorer and exact source pins. Use A→B and B→A timing passes and keep cache-hit timing separate. Count failed requests and unreachable gold anchors as misses. Keep the pre-registered new holdout and freshness datasets frozen until independent evaluation.

## Open issues

Comparison gains depend on the metric. The side queries cover both projects more often on H2 and their mean rank and overlap recall are lower than the shared-query ablation. Exact symbol extraction still misses assignment aliases such as the Python version alias. Requests that require the existing question-coverage proposal or paired facets follow their established exhaustive admission path.

| Largest H2 R@5 losses | Baseline | Candidate |
| --- | --- | --- |
| pydotenv-i02 | 100.00% | 0.00% |
| gosemver-i02 | 66.67% | 0.00% |
| godotenv-a03 | 50.00% | 0.00% |
| golru-a04 | 100.00% | 50.00% |
| caches-x05 | 50.00% | 0.00% |
| golru-c03 | 33.33% | 0.00% |
| semvers-x08 | 66.67% | 33.33% |
| pysemver-i01 | 50.00% | 25.00% |
| golru-a02 | 80.00% | 60.00% |
| caches-x07 | 20.00% | 0.00% |

The per-question rankings and scores, source pins and test metadata, and append-only billing journal accompany this report. [Development rows](dev-rows.json.gz) · [Run metadata](run-metadata.json) · [Paid usage journal](summary-usage.jsonl)
