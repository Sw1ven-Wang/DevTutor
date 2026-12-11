# DevTutor public-source evaluation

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

The CPU path uses FastEmbed 0.9.1 and ONNX Runtime 1.32.0. It pins the BGE-small-en-v1.5 weights to Qdrant revision `aa8f8b060edb00e03bfdd08813a2949946c8ba55` and the MiniLM-L-6-v2 cross-encoder to Xenova revision `a09144355adeed5f58c8ed011d209bf8ee5a1fec`. It downloads and caches the weights outside the checkout. Inference uses the existing model gateway and retrieval index.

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
