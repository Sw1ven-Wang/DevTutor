# DevTutor public-source evaluation

<!-- headline results -->
## Headline results

| Round-5 dataset | Retrieval N | Hybrid rerank R@5 / MRR | Hybrid p50 / p95 | Offline p50 / p95 | Corruptions detected | Reviewed citation error | Supported retained | Reviewed cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fresh holdout | 50 | 49.50% / 0.5633 | 5.88 / 11.19 s | 4.44 / 8.27 s | 564/569 (99.12%) | 1/67 (1.49%) | 66/72 (91.67%) | 37 |
| V2 continuity | 116 | 58.19% / 0.5618 | 4.23 / 6.69 s | 2.46 / 4.72 s | 1226/1278 (95.93%) | 7/113 (6.19%) | 104/112 (92.86%) | 73 |

The v2 test split is **development-contaminated after round 2** for live citation metrics. Earlier held-out outputs informed later review changes. The fresh holdout uses different repositories and supplies the independent held-out estimate.
<!-- headline results -->

<!-- freshness headline -->
| Knowledge freshness | Affected precision / recall | Exact remaps | Review units avoided | Detector p50 / p95 | Live re-verification |
| --- | --- | --- | --- | --- | --- |
| 30 descendant commits | 38.64% / 100.00% | 230/232 | 1186/1230 (96.42%) | 22.00 / 60.66 ms | 39 units, USD 0.045316 |
<!-- freshness headline -->

The v1 dataset and [results](results/2026-12-11/summary.md) are frozen. V2 retains all v1 rows and IDs, and adds labeled questions over a fourth pinned repository, mattn/go-colorable v0.1.15. That commit implements the go-colorable dependency declared by the pinned fatih/color snapshot.

## Dataset and controls

The [v2 dataset](datasets/public-source-v2.json) contains 163 AI-authored questions and 297 exact source anchors. The validator reads pinned Git blobs and checks every path, inclusive line range and substring. Human review of semantic relevance and label completeness is pending. The split is by question. Candidates can share repositories, files, or vocabulary across splits. Use dev for ranking decisions and leave the test split frozen.

| Task | Dev | Held-out test |
| --- | ---: | ---: |
| Symbol location | 11 | 24 |
| Concept understanding | 11 | 24 |
| Architecture | 11 | 24 |
| Implementation and flow | 11 | 24 |
| Project comparison | 3 | 20 |
| All | 47 | 116 |

Repository incidence counts include each side of a comparison.

| Repository | Dev | Held-out test |
| --- | ---: | ---: |
| pypa/pyproject-hooks | 14 | 34 |
| pallets/itsdangerous | 16 | 31 |
| fatih/color | 11 | 46 |
| mattn/go-colorable | 9 | 25 |

The test database imports source through DevTutor. The corpus uses 16-line source chunks, including test files, materialized as synthetic exact-excerpt publications with independent scope receipts. No questions or relevance labels are inserted into the corpus. The SQLite lexical path uses token intersection. The Go index uses tree-sitter when the parser is installed. The product's 12,000-byte evidence budget stays fixed, with a benchmark per-project publication limit of 10.

A retrieval hit overlaps a gold line interval in the same pinned repository, commit and path. Recall@K counts recovered gold spans. MRR uses the first hit. nDCG@10 gives a binary gain to each position that recovers any new gold span. Recall, MRR and nDCG are macro averages over questions. p50 and p95 are interpolated percentiles of query latency, excluding setup, index construction and grading. The single channels measure their ranked candidate output. The product arms measure the evidence returned within the production byte and scope constraints.

The offline citation gate runs exact source-window, read authorization and quote validation. An exact quote with disjoint meaningful terms can be marked for review by the lexical check. The product independently supplies that flag to the answer checker, which retains semantic authority. The offline harness counts a warning as a flag, with structural and advisory error codes available in the raw rows. False rejection divides flagged controls by all controls. Correct offline controls are exact literal claims and do not measure false warnings on all valid paraphrases.

## Changes and development measurements

| Measurement | Baseline | Final |
| --- | --- | --- |
| Isolated fused/reranked order Recall@5 (three dev questions) | 33.33% | 50.00% |
| Product Recall@5 | 36.17% | 40.43% |
| Product LOCATE Recall@5 | 27.27% | 45.45% |
| Product p50 / p95 | 7637.18 / 11603.69 ms | 14275.97 / 21152.48 ms |
| Matched allocator fixture p50 / p95 | 211.10 / 350.03 ms | 4.69 / 8.39 ms |
| No-vector hybrid RRF Recall@5 | New arm | 56.91% |
| Unrelated-line citation recall | 0.00% | 75.00% |
| Correct citation false-rejection rate | 0.00% | 0.00% |

The development retrieval runs combine the changes and were measured under different concurrent machine loads. The isolated allocator benchmark interleaves both implementations on the same synthetic input and requires identical output. A separate three-question dev ablation reused the same locally reranked candidates while toggling whether bounded allocation receives their order. The ordering, method scope, and citation signal also have regression tests.

- Bounded allocation accepts eligible candidates in the order produced by fusion and reranking, preserving existing authority checks and explicit coverage reservations.
- LOCATE resolves literal dotted names only when the authorized index contains one matching method and the same token is not a file basename. Explicit file targeting and the earlier durable guard remain available.
- The allocator reorders pending candidates only after an admission can change marginal costs, rather than repeating the same projection and sorting work after each rejection.
- The no-vector arm uses the product's RRF with lexical and symbol channels. It is a new arm in v2 final.
- The lexical citation advisory does not approve, reject, or repair semantics. Independent checking still sees exact source evidence.

## Reproduce v2

Use Python 3.12 in the repository root.

```bash
python -m pip install -e '.[dev,production,local-models]'
python -m scripts.eval_dataset --dataset eval/datasets/public-source-v2.json
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_retrieval --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v2-final
python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v2-final
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_fused_order --dataset eval/datasets/public-source-v2.json --output fused-order.json
python -m scripts.eval_allocator --baseline-ref 5c07a36 --output alloc-timings.json
python -m scripts.eval_compare --before eval/results/2026-12-11-v2-baseline --after eval/results/2026-12-11-v2-final
```

These historical commands use the revision of DevTutor being reproduced. The v2 CPU path used FastEmbed 0.9.1, ONNX Runtime 1.32.0, BGE-small-en-v1.5 at Qdrant revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55` and MiniLM-L-6-v2 at Xenova revision `a09144355adeed5f58c8ed011d209bf8ee5a1fec`.

The baseline product was the unchanged source from `5c07a36` with the expanded dataset committed at `d77645f`. For provider-dependent baseline arms, the pinned models are served over loopback by `python -m scripts.local_retrieval_server`. Use `EMBEDDING_BASE_URL=http://127.0.0.1:18847`, `EMBEDDING_API_KEY=local`, `EMBEDDING_MODEL=BAAI/bge-small-en-v1.5`, `RERANK_URL=http://127.0.0.1:18847/rerank`, `RERANK_API_KEY=local`, and `RERANK_MODEL=Xenova/ms-marco-MiniLM-L-6-v2` with the original product adapter. The baseline product uses the HTTP adapter, while final can call CPU inference in process. Latencies include that transport difference and the shared machine load.

For a separately authorized paid run, pass `--live-openai` to the citation command and use a fresh output directory. Live evaluation requires explicit `--live-openai` and reads the owner's key from the environment. It checks for the exact `gpt-6.1-terra` ID and measures two dev questions before selecting any test questions. A conservative reservation precedes each paid API request, and the round-wide cap is $4. Usage reservations and receipts are persisted in an append-only journal. The priced rate card and token totals come from the [published model pricing](https://openai.com/index/introducing-gpt-6-1-terra/) and provider usage receipts. Before/after live counts include citation occurrences judged for line support by a stage-blind model call through the configured provider.

## Held-out v2 results

| Arm | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- |
| lexical | 38.36% → 38.36% | 49.28% → 49.28% | 0.3663 → 0.3663 | 0.3316 → 0.3316 | 861.62 → 960.36 | 1134.14 → 1342.60 |
| symbol | 46.98% → 46.98% | 54.89% → 54.89% | 0.4452 → 0.4452 | 0.3964 → 0.3964 | 223.74 → 243.38 | 281.01 → 378.22 |
| vector | 57.47% → 57.47% | 67.10% → 67.10% | 0.4711 → 0.4711 | 0.4481 → 0.4481 | 1155.57 → 1124.30 | 2189.43 → 1806.92 |
| product_offline | 32.47% → 42.82% | 32.47% → 42.82% | 0.2874 → 0.3908 | 0.2580 → 0.3615 | 10551.55 → 8919.68 | 24270.18 → 14132.46 |
| hybrid_rrf_offline | — → 53.16% | — → 53.16% | — → 0.4691 | — → 0.4275 | — → 8016.75 | — → 14500.50 |
| hybrid_rrf | 32.47% → 50.57% | 32.47% → 50.57% | 0.2874 → 0.4655 | 0.2580 → 0.4146 | 13386.19 → 7843.49 | 18558.10 → 12861.47 |
| hybrid_rerank | 32.47% → 52.87% | 32.47% → 52.87% | 0.2874 → 0.5323 | 0.2580 → 0.4507 | 9959.78 → 8454.17 | 18932.75 → 14486.70 |

Product LOCATE Recall@5 rose from 33.33% to 83.33%. LOCATE p50 increased from 7702.04 to 8551.01 ms. For hybrid RRF, concept MRR fell from 0.4167 to 0.3750. The lexical and symbol probes also had higher observed latencies.

Product evidence depth was a median of 4 with a maximum of 5 before the fixes and a median of 4 with a maximum of 5 after. The intentional byte budget keeps the retrieved context small.

The advisory flagged 161 of 213 unrelated-line corruptions and 0 of 213 correct controls.

Live citation error rate rose after review.

Live Terra citation errors were 12/112 (10.71%) before and 11/85 (12.94%) after review, across 92 graded test questions with 0 failures. The 24 LOCATE questions use a direct source navigation path without a Tutor checker stage.

The [v2 baseline](results/2026-12-11-v2-baseline/summary.md) and [v2 final](results/2026-12-11-v2-final/summary.md) contain raw results and per-arm, per-task before/after tables.

### Current local embedding profile

`CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1` uses the CPU ONNX weights for `jinaai/jina-embeddings-v2-base-code` at revision `516f4baf13dec4ddddda8631e019b5737c8bc250`, with normalized 768-dimensional vectors. The model receives the path and exact approved source excerpts. The weights are cached outside the checkout. Rerun the existing retrieval index job for current publications after switching profiles to generate the derived vectors. Publications and citations retain their original identifiers and content.

## Round 3

Round 3 uses the same v2 snapshots, labels, split, excerpt corpus, byte budget, and local retrieval model revisions. The round-2 [held-out record](results/2026-12-11-v2-final/summary.md) remains frozen. The new [comparison](results/2026-12-11-v3-final/summary.md) includes all seven retrieval arms and the offline citation gate.

### Retrieval and profiling

The bounded allocator now allows an authorized standalone vector candidate to survive on its fused or reranked position even when its local fact text shares no keywords with the query. Only publications in both the sanitized vector trace and the fused order qualify. The same source, publication and topic restrictions, reviewed fact scope, complete support rules, per-project limits and byte cap still apply. For new vector-enabled queries, the chosen recipe uses lexical, topic and vector RRF weights of 0.25, 0.05 and 3.0 at the default policy multipliers. Reranking blends the fused order with the cross-encoder order at weights 2 and 1. LOCATE promotes publications from an exact fresh symbol match under explicit source scope. The weighted and blended recipes were compared only on dev.

The first dev question of each task was profiled under SQLite with cProfile before changing retrieval. Source manifest verification now hashes a frozen file map once per snapshot ID and expected hash within a transaction. It revalidates if the file bytes differ. The publication scan reuses repeated single-root closure and owner checks within one read-only SQLite snapshot. It retains a bounded set of checked ORM rows for subsequent access to the same data. On an unfunded cold query, the final write transaction reuses the scan only when a dedicated SQLite observer has seen no intervening database commit. It revalidates the pool otherwise and on cache hits. Funded and PostgreSQL retrieval keep separate validations across the asynchronous model/cache boundary. The query normalizer uses one authorized taxonomy scan for topic inference, alias expansion and provenance.

The [profile comparison](results/2026-12-11-v3-final/profile-comparison.md) verifies each performance change against the ordered outputs of the five baseline questions. cProfile times include instrumentation overhead. The held-out latency includes production SQLite retrieval, with corpus and embedding setup outside the timer.

The [development comparison](results/2026-12-11-v3-final/dev-comparison.md) shows the vector candidate, weighting and rerank experiments by task. Across 47 questions, hybrid-rerank Recall@5 went from 43.97% to 45.04% when ranked vector candidates were retained and reached 60.46% with the chosen blend and exact LOCATE ordering. The vector-only arm scored 66.84%, so the development target was missed. The blend reduced comparison recall on three dev examples and gave back the concept recall gain from the candidate-survival fix. Exact LOCATE went from 45.45% to 72.73% on its 11 development questions. Offline p50 went from 8083.56 to 2952.15 ms and p95 from 12407.21 to 4546.23 ms in the paired 47-question runs. Their ordered evidence lists were identical. The timings include different concurrent machine loads.

### Review behavior

The [round-2 occurrence audit](results/2026-12-11-v3-review-audit/review-audit.md) matched underlying citation locators and quote hashes across stages. Review removed 27 citations, of which 23 were correct and 4 were erroneous. It also rewrote 9 correct cited claims into errors and repaired 6 erroneous cited claims. Two original errors survived. The v2 logs record the draft, the final text and the independent judgment. They do not include the original per-block checker verdicts.

The v2 checker judged whether the stored reviewed fact could help answer the question independently of the actual draft. After an invalid draft or a negative semantic verdict, the guard could emit a verbatim stored fact with the same citations. In this excerpt corpus the fact is the quoted code, which can be true to the source without answering the question. Ten of the eleven after-review errors were verbatim quotes. The advisory saw overlapping terms for all eleven, so lexical overlap alone could not diagnose them. Retrieval's evidence budget applied before both stages and an omitted block could also reflect relevance disagreement or selection control flow. [Checker and guard](../src/careerforge/services/answer_relevance.py)

New funded Tutor runs bind the stricter checker contract. It assesses the emitted draft against the question and the verified source quotes with repository, commit, path and line bounds. It returns a citation-free gap when the draft fails structural or independent semantic checks. The lexical advisory remains a signal for the model and cannot accept or reject a draft itself. The held-out report includes citation counts alongside error rates so that fewer emitted citations remain visible.

### Reproduce round 3

Use the Python 3.12 environment and exact pinned local models described above. Give each paid run a fresh output directory. The separate round-3 ceiling is USD 3.00. Four dev questions, one per Tutor-eligible task, produce the cost projection. The harness selects a stratified held-out subset if that projection exceeds the remaining cap. It writes each reservation before calling the provider, records the usage receipt, and stops dispatching when the next reservation would exceed the cap or usage is uncertain. Use `--dry-only` to end a calibration before the held-out pass. Archive the dry report, then pass it as `--resume-dry-run` against the same output directory. The harness verifies that every previously dispatched call reconciles with that dev report before continuing.

The first calibration produced four supported drafts and retained two. Its journal recorded USD 0.030253. It was paused before any held-out request. Receipt inspection showed that the earlier quantifier precheck discarded the initial `color-07` draft. Routing that draft to the model led to a positive support verdict and a negative question-relevance verdict because the draft omitted the requested precedence rule. The second calibration recorded USD 0.029677 and projected USD 0.742501 including both calibrations. All 92 Tutor-eligible test questions fit the projection. The repeated dev calls used the existing journal and the same USD 3.00 round cap. [Dev receipts](results/2026-12-11-v3-live-dev/)

```bash
python -m scripts.eval_dataset --dataset eval/datasets/public-source-v2.json
python -m scripts.eval_review_audit --input eval/results/2026-12-11-v2-final/citations.json --output eval/results/2026-12-11-v3-review-audit
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev --profile --arms product_offline hybrid_rerank hybrid_rrf
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-dev-channels --arms lexical symbol vector
CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_profile --checkpoint /tmp/devtutor-v3-index --dataset eval/datasets/public-source-v2.json --output eval/results/2026-12-11-v3-test-retrieval --split test --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank
python -m scripts.eval_citations --dataset eval/datasets/public-source-v2.json --split test --output eval/results/2026-12-11-v3-final --live-openai --strict-review --max-microdollars 3000000
python -m scripts.eval_round3_report --baseline eval/results/2026-12-11-v2-baseline --round2 eval/results/2026-12-11-v2-final --final eval/results/2026-12-11-v3-final --retrieval eval/results/2026-12-11-v3-test-retrieval --profiles eval/results/2026-12-11-v3-profile-{before,manifest,authority,final}/profile.json eval/results/2026-12-11-v3-dev/profile.json --post-ranking-profiles eval/results/2026-12-11-v3-profile-{preobjects,objects}/profile.json --dev eval/results/2026-12-11-v3-{profile-before,dev,dev-weighted,dev-blended} --dev-locate eval/results/2026-12-11-v3-dev-exact-locate
```

The profiling commits in chronological order are `c69d382` (v2), `250b360` (manifest), `608dd30` (authority scan), `a5eb6d8` (cold pool), `6254e63` (topic scan), and `a2c410c` (retain validated ORM rows). To reproduce an intermediate profile, run `scripts.eval_profile` from the round-3 checkout with that revision's `src/` first on `PYTHONPATH`. Use the same fixture checkpoint and omit `--arms`.

### Round 3 live result

Across 92 graded Tutor questions, citation errors fell from 9/98 (9.18%) in the drafts to 2/46 (4.35%) after review. The same-locator audit found 7 erroneous citations and 45 correct citations removed. The 46 retained occurrences kept their original claim and citation. Questions with citations fell from 81 to 37. The lower citation error rate therefore came with substantially lower coverage.

The offline check matched round 2, including 161/213 unrelated-line corruptions detected and 0/213 correct controls flagged. The paid journal reconciled 303 requests, 617,393 input tokens and 34,326 output tokens to USD 0.789023, with zero cached input tokens and no uncertain reservations. The held-out requests accounted for USD 0.729093. The projection was USD 0.742501 for both calibrations and the full test pass.

### Round 3 held-out retrieval

All seven arms completed on 116 questions. The [three-round comparison](results/2026-12-11-v3-final/summary.md) contains per-task results, p50 and p95, live counts, offline citation results and evidence depth.

| Metric | V2 baseline | Round 2 | Round 3 |
| --- | ---: | ---: | ---: |
| Offline product Recall@5 | 32.47% | 42.82% | 46.26% |
| Offline product p50 / p95 | 10.55 / 24.27 s | 8.92 / 14.13 s | 1.75 / 2.88 s |
| Hybrid-rerank Recall@5 | 32.47% | 52.87% | 57.33% |
| Hybrid-rerank p50 / p95 | 9.96 / 18.93 s | 8.45 / 14.49 s | 4.39 / 7.01 s |
| Vector Recall@5 | 57.47% | 57.47% | 57.47% |

The offline product met both latency targets. The funded hybrid arms remained above both targets. Exact LOCATE reached 100.00% Recall@5 on 24 questions in the offline product. Hybrid comparison Recall@5 fell from 22.50% to 13.33% without reranking and from 21.67% to 16.67% with reranking. The hybrid-rerank arm remained 0.14 percentage points below vector-only overall. Vector-only returns a ranked candidate list, while product arms retain the fixed evidence byte limit.

## Round 4

The checker now reviews each authorized citation against numbered, verbatim fragments of the draft. It can retain a supported partial explanation while dropping an unrelated citation or an unsupported sentence. It emits a citation-free gap when the checker approves no fragment. The model cannot supply replacement phrasing or an outside citation ID. The server accepts only pre-enumerated draft fragments, so there is no unverified rewrite path. Citation scopes appear next to source links when a citation supports only part of the block.

Live grading uses the original draft and its complete references before review. After review it judges the fragment actually assigned to each citation. Retention matches occurrences by pinned locator and quote hash and credits an originally supported citation only when its retained claim also passes independent grading. Raw live rows include the per-citation checker response, its reason and the draft ordinal. A structural rejection can have no checker verdict. The decision is categorical, so there is no threshold curve.

The comparison path already grouped projects, but bounded allocation consumed the global fused publication order. A source could use the entire context before the other side reached the allocator. It now interleaves the ranked per-source lists before byte allocation, preserving order within a source. On the three frozen dev comparisons, both arms went from two queries with both sides represented to three. Reranked Recall@5 rose from 16.67% to 33.33%. RRF Recall@5 fell from 33.33% to 16.67%. Balanced source coverage and exact gold-span recall can move in different directions. [Baseline trace](results/2026-12-11-v4-dev-compare-baseline/summary.md) · [Updated trace](results/2026-12-11-v4-dev-compare/summary.md)

### Human review pack

The [review instructions and numbered source excerpts](review/human-review-sample.md) accompany an [annotation CSV](review/human-review-sample.csv). The sample has six questions per task and nine incidences per repository, counting both repositories in comparison questions. It was generated from pinned Git blobs with seed 20261211. No human judgments have been applied.

```bash
python -m scripts.eval_human_review
python -m scripts.eval_human_review --apply completed-review.csv --output-dataset eval/datasets/public-source-v2-reviewed.json
```

The importer checks the sample IDs and immutable fields, writes reviewer agreement and missing-evidence judgments to provenance, and preserves all question labels. It writes a distinct dataset so the frozen benchmark digest stays available. The agreement measures one reviewer against the original labels.

### Round 4 live result

The two 12-question dev calibrations retained 11/12 and 12/12 supported draft citations. Their drafts contained no graded citation errors. The second calibration projected USD 1.026854 under the USD 2.50 cap, so all 92 Tutor-eligible questions entered the single held-out run. The journal recorded 420 paid calls, 807,476 input tokens, 42,275 output tokens, zero cached input tokens and USD 1.018851 of spend. Held-out requests cost USD 0.810897.

On the 91 scored questions, the reviewed error rate was 5/75 (6.67%), compared with 8/106 (7.55%) before review. Review retained 69/98 supported draft citations (70.41%) and 56 questions had citations after review. All three round-4 targets fell short. Retention and cited-question coverage improved over round 3, while the reviewed error rate increased. Five unsupported citations survived, two were removed, and one became supported after restricting it to a verified draft fragment. Among the 31 removals, 27 received no checker call and four got negative citation verdicts. The draft-level structural gate remains the largest source of removals.

One test question was unscored. The checker returned index 2 for a two-fragment draft, so the server rejected the response. [Checker receipt](results/2026-12-11-v4-final/live-schema-failure.json)

### Round 4 held-out retrieval

The [four-round report](results/2026-12-11-v4-final/summary.md) includes results for all seven retrieval arms and all tasks. On 20 comparison questions, Recall@5 recovered from 13.33% to 22.50% for hybrid RRF and from 16.67% to 21.67% for hybrid-rerank. Those match the round-2 rates. Both repositories appeared in the evidence for all 20 comparisons in both funded arms, up from 7 for RRF and 9 for reranking. The no-vector RRF arm showed both sides in 18 comparisons, up from 5, while its comparison Recall@5 fell from 14.17% to 12.50%.

All 672 non-comparison arm/question pairs returned identical ranked spans to round 3. Latency was higher during the concurrent CI runs. Even the unchanged lexical arm moved from 0.84 to 3.03 seconds p50, so the times alone cannot isolate the effect of the comparison change.

### Offline verification

CI's four offline shards selected 4,184 tests and excluded 76 by marker. The initial runs recorded 4,176 passes, four failures and four skips. All four failures passed targeted confirmations, including a stale expectation reproduced on the round-3 baseline. Two skipped SDK cases passed with CI's pinned Node dependencies. Across the shards and confirmations, 4,182 passed and two legacy compatibility tests skipped because their external harnesses were unavailable. [Shard evidence and confirmations](results/2026-12-11-v4-final/ci-summary.json) · [Round 4 handoff](results/2026-12-11-v4-final/worker-report.md)

## Round 5

The new [public-source holdout](datasets/public-source-holdout-v1.json) has 50 test-only questions and 95 anchor-validated source spans. It has ten questions each for symbol location, concept understanding, architecture, implementation, and cross-project comparison. Each repository has five questions in each single-project category and appears on one side of all ten comparisons. Colorama uses Python at `3de9f013df4b470069d03d250224062e8cf15c49`. Termenv uses Go at `2e6fa35162bb1c735367736319813b2dc01a77a4`. Neither repository appeared in the earlier benchmark. Both are terminal libraries, so the holdout measures transfer to new repositories in a related domain. AI-authored labels passed exact-anchor validation. Human review is pending.

Commit `021c606` froze the question set and its [SHA-256](datasets/public-source-holdout-v1.sha256) before the product fixes and measurements. Development used the existing v2 dev split. The v2 test split is development-contaminated after round 2 for live citations because its earlier outputs informed later fixes. Round-5 v2 results provide continuity. The fresh holdout is the independent headline result.

The structural precheck resolves the draft to one freshly authorized fact. It discards unmatched reference IDs, restores canonical fact metadata, and drops an incomplete fenced tail. The checker still has to verify each original fragment and its conditions before admission. A draft with zero or multiple authorized fact matches or an explicit evidence gap stays a gap. The verdict parser isolates malformed, duplicate, missing and out-of-range entries. It can request one schema repair for the affected citation IDs under a separate model receipt. Unverified entries stay excluded. Previously verified entries cannot be overwritten by the repair.

### Reproduce round 5

Use Python 3.12 and the pinned local CPU models described above. Direct symbol location bypasses Tutor review, so it is excluded from the paid path. The dry run uses 12 v2 dev questions. Both final live passes use one append-only journal and a USD 2.00 ceiling. The dry run projects the combined spend before either test set is queried. If the projection exceeds the ceiling, the harness reduces both test selections by task strata. It stops dispatching when the next request cannot be reserved or the previous request cannot be reconciled. Only run the two paid commands with a fresh journal and explicit budget authorization.

```bash
sha256sum -c eval/datasets/public-source-holdout-v1.sha256
python -m scripts.eval_dataset --dataset eval/datasets/public-source-holdout-v1.json

output=eval/results/my-round-5
for split in holdout v2; do
  case "$split" in
    holdout) dataset=public-source-holdout-v1 ;;
    v2) dataset=public-source-v2 ;;
  esac
  CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1 python -m scripts.eval_profile \
    --checkpoint "$output/checkpoint-$split" --split test \
    --dataset "eval/datasets/$dataset.json" --output "$output/$split" \
    --arms lexical symbol vector product_offline hybrid_rrf_offline hybrid_rrf hybrid_rerank
  python -m scripts.eval_citations --split test \
    --dataset "eval/datasets/$dataset.json" --output "$output/$split"
done
python -m scripts.eval_round5_live --output "$output/paid" \
  --holdout-output "$output/holdout" --v2-output "$output/v2" --dry-only
python -m scripts.eval_round5_live --output "$output/paid" \
  --holdout-output "$output/holdout" --v2-output "$output/v2" --resume
```

The [five-round report](results/2026-12-11-v5-final/summary.md) distinguishes fresh holdout and v2 continuity results. The [fresh holdout](results/2026-12-11-v5-holdout/summary.md) and [v2 continuity](results/2026-12-11-v5-v2/summary.md) directories contain all arm scores, offline corruptions and raw live judgments. [Shared usage ledger](results/2026-12-11-v5-paid/live-usage.jsonl)

Every v2 ranked output and offline citation case matched round 4. V2 live retention and cited-question coverage improved, and the reviewed error rate remained above the earlier 5% target. The fresh holdout had a lower measured reviewed error rate on different repositories. Its offline false rejections came from two gold intervals ending in blank lines that the source service omits from the canonical citation. [Handoff and verification](results/2026-12-11-v5-final/worker-report.md)

## Knowledge freshness

> a team asks DevTutor "where does this service retry on failure?"; the answer cites code at commit A. A PR changes the retry logic and is merged as commit B. DevTutor must find which published knowledge/answers are affected, re-verify only those against B, and show maintainers what changed and why.

Import the two clean, pinned snapshots into the same namespace. The refresh API resolves both commits within that namespace and uses Git to diff their text without running repository code. It verifies remapped quotes byte-for-byte and uses the enclosing Python AST or tree-sitter symbol when it can resolve the same symbol at B. A matching quote at an unrelated symbol is insufficient. The frozen refresh record keeps both locators, quotes, hashes and the changing hunks.

Unchanged publications remain active and expose a separate B locator in the publication API and desk. Affected publications are suspended in the same transaction as the refresh record and the existing invalidation outbox entry. The dependency worker records downstream impacts for answers and selection heads. Repeating the request for the same snapshots reuses the refresh, and the outbox can resume its traversal after a worker interruption.

Funded refreshes reserve up to two calls per checkable affected publication. They use the existing per-citation checker and its bounded repair path with B source text. An old published fact must have a positive verdict from one of its authorized successor citations to count as still supported. The refresh classifies the unit as `still_valid` when all old facts remain supported, `needs_revision` when some lack support and replacement source exists, or `invalid` when all cited replacements are gone. Complete deletions settle without model calls. The desk displays the original and updated locations and the Git hunks. A B verification is a maintenance record. Adopting a B publication into retrieval still uses the existing knowledge publication workflow.

```bash
careerforge import-source ./snapshot-a owner/repository "$COMMIT_A" --license-id MIT
careerforge import-source ./snapshot-b owner/repository "$COMMIT_B" --license-id MIT
careerforge knowledge refresh --repository owner/repository --from "$COMMIT_A" --to "$COMMIT_B"
careerforge knowledge refresh --repository owner/repository --from "$COMMIT_A" --to "$COMMIT_B" --funding "$FUNDING_ID"
careerforge knowledge freshness "$REFRESH_ID"
```

The corresponding endpoints are `POST /api/v1/knowledge/refresh` and `GET /api/v1/knowledge/refresh/{refresh_id}`. The POST accepts `repository`, `from_commit`, `to_commit`, and optional `namespace_id` and `funding_id`. The service diffs imported snapshots. The history benchmark independently verifies Git ancestry. The desk tracks published answers through their publication dependencies and the caller's private source-navigation answers through their verified read receipts. A changed navigation excerpt can be identified locally without a semantic model call.

### Freshness evaluation

The [frozen target list](datasets/freshness-v1.json) contains five real descendant commits or PR heads for each of the six benchmark repositories. Each query is evaluated for that repository's side of the question. The affected label is positive when any original gold anchor no longer occurs at its independently remapped span in B. Gold positions use Git's histogram diff; the feature compares exact citation bytes using Git's Myers diff and symbol identity. That distinction matters when an anchor survives inside a changed quote. The no-cited-file targets provide negative controls, and the corpus also includes unchanged question spans on commits that touched other cited material.

The offline benchmark reports affected detection and exact shifted-span remapping. Its per-commit timer includes Git diff, target symbol indexing and span mapping. Snapshot fetch and model calls are timed outside that detector total. The live benchmark asks the same checker to re-verify literal evidence from the frozen questions. It calibrates on affected v2 dev rows that have a B excerpt. It selects only content-affected test rows, uses an append-only reservation journal with a USD 1.50 cap, and projects the cost of checking every test unit at the observed dev rate. That full-rebuild equivalent excludes analysis and indexing.

```bash
sha256sum -c eval/datasets/freshness-v1.sha256
python -m scripts.eval_freshness --output eval/results/my-freshness
python -m scripts.eval_freshness --output eval/results/my-freshness --live dry
python -m scripts.eval_freshness --output eval/results/my-freshness --live resume
python -m scripts.eval_freshness --output eval/results/my-freshness --report --readme eval/README.md
```

The paid steps require explicit budget authorization and a fresh journal. The [freshness report](results/2026-12-11-freshness/summary.md) contains the strategy comparison, per-commit latency, and measured provider usage. The [clean-cache repeat](results/2026-12-11-freshness/reproduction.json) matched all pair outcomes and non-timing metrics. The content mapper preserved recall and had lower precision than line overlap on the anchor-defined labels.
