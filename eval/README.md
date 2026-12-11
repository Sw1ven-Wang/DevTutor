# DevTutor public-source evaluation

This suite measures whether DevTutor retrieves labeled source evidence and whether its source gates detect invalid citations. It uses three pinned public repositories, a fresh SQLite application database and a Git object cache. Fetching requires Git and network access on a cold cache. Upstream source files stay in the ignored cache and are never imported as executable modules.

## Dataset

The [dataset](datasets/public-source-v1.json) records exact repository URLs and commit SHAs, question text, task types, and inclusive one-based gold line ranges with literal anchors. Each comparison names both repositories and both commits. The alternate commits are real upstream parent commits used for the wrong-version corruption.

| Repository scope | Dev | Held-out test |
| --- | ---: | ---: |
| pypa/pyproject-hooks (Python) | 6 | 14 |
| pallets/itsdangerous (Python) | 6 | 14 |
| fatih/color (Go) | 6 | 14 |
| Cross-project pairs | 1 | 2 |
| Total | 19 | 44 |

| Task | Dev | Held-out test |
| --- | ---: | ---: |
| Symbol location | 6 | 9 |
| Concept understanding | 3 | 12 |
| Architecture | 3 | 12 |
| Implementation and flow | 6 | 9 |
| Project comparison | 1 | 2 |

An AI agent authored the questions and evidence labels by inspecting the pinned source. The anchor validator reads Git blobs directly and checks every path, span and literal substring. Semantic relevance and completeness are pending human review. The held-out split is by question, with shared projects and possible shared files or vocabulary. Freeze this version before comparing configurations and use only the dev split for ranking decisions. The two test comparisons give low statistical resolution, and this split cannot measure generalization to unseen repositories.

## Retrieval

All supported text blobs are imported through `SourceService`. The Go source goes through the product's tree-sitter path when its parser is installed. Each tracked Python or Go file is split into consecutive 16-line chunks, including test code. Nonempty chunks are materialized as synthetic one-fact publications through the real source-read, analysis-save, review-save, publication and lexical-index services. The quote and fact text are the same verbatim source excerpt. A dedicated deterministic fixture issues synthetic reviewer and coverage receipts through the model gateway after checking the independently read excerpt. The current bounded selector requires these standalone scope receipts. The fixture receives source files and repository metadata only, and uses stable identifiers for existing tie breakers. These publications exercise the ranking pipeline with a fixed candidate pool and are not model-generated or human-reviewed knowledge.

- **Lexical** calls the production lexical channel against its index. On SQLite this is token intersection, with PostgreSQL FTS using its own ranking implementation.
- **Symbol** directly queries the production exact-query symbol channel for every task to measure it independently. The product only activates the symbol channel on eligible intents.
- **Vector** uses the real embedding index and query plus the production similarity channel. The project has fixture-only embeddings, so a missing embedding endpoint skips this arm.
- **Product offline** invokes `RetrievalService.retrieve` using the current bounded evidence contract with embedding and reranking disabled. Without pgvector the planner combines channels in sequence where applicable.
- **Hybrid RRF** runs the same production entry point with embeddings enabled and reranking disabled. The product itself determines which tasks permit fusion.
- **Hybrid + rerank** enables the production reranker in the same path. Reranking is available only for product-eligible intents. The current non-location bounded selector rebuilds the final output from freshly validated candidates, so enabling an upstream ranking stage does not ensure it can affect the final returned evidence.

The single-channel arms score their channel output. The product arms score the final, budgeted knowledge-unit list, with the default 12,000-byte cap and a per-project ceiling of 10 so the requested cutoffs are possible. Cross-arm comparisons therefore include differences in the output boundary and latency scope. They cannot isolate a causal change in a shared final ranking. Rows contain the resulting product plan for inspection.

A unit hits if any of its citations, or its direct symbol span for the symbol arm, matches the gold repository, commit and path and overlaps its closed line interval. **Recall@K** is the fraction of gold spans hit through rank K. **MRR** uses the first hit over the full list returned by the arm, with zero for an empty or wholly irrelevant list. **nDCG@10** awards one binary gain to a rank if it covers any previously unseen gold span. Its ideal gives one gain per gold span through rank ten. A unit covering multiple gold spans can achieve full Recall while contributing a single DCG gain. Metrics are macro-averaged per question. **Latency p50/p95** use linearly interpolated wall-clock milliseconds for one retrieval per question. Timing includes channel database work or the entire product retrieval call, as applicable. It excludes snapshot setup, indexing, resolving fixture publication locators for the single-channel probes, grading and reporting.

## Citations

For each gold span, a literal claim and matching citation provide one control. The harness creates six corruptions per control. Wrong-file citations use another existing path, preserving the original line numbers when possible. Shifted ranges stay inside the same file and move outside the original interval. Out-of-range and absent-quote cases change one part of the citation. Unrelated-line cases provide exact text from a different region of the same file, so the structurally valid citation does not support the original literal claim. Wrong-commit cases supply a real read receipt from the alternate commit against the expected pinned source. The harness calls the production exact source read, quote preflight, evidence promotion and citation integrity paths. It compares the canonical locator to the proposed locator on successful promotion. This measures the structural gate, with the unrelated-line cases testing its semantic boundary.

Detection **precision** is TP/(TP+FP), **recall** is TP/(TP+FN), and **false rejection** is FP/(FP+TN) on controls. Every per-type row compares that corruption with the same controls. The overall row counts each control once. Undefined ratios appear as an em dash. The mix of corruptions is constructed and should not be used to estimate real-world error prevalence.

When provider settings are present, the live pass runs the genuine Tutor and answer checker on the test split. Tutor drafts provide fact/publication bindings, from which the pre-check citations are resolved. Post-check citations come from the emitted answer blocks. For each occurrence, the evaluator checks source/commit/path/range and the exact quote, then asks the configured answer-checker model in a separate stage-blind call to judge whether the cited lines support the claim. The judge sees the same question, claim and source excerpt in either stage, with identical pairs graded once per question. It is a model judgment drawn from the same provider configuration as the checker. Citation error rate divides invalid or unsupported occurrences by all citation occurrences at each stage. Counts and questions with citations accompany each rate because the checker can remove answers. No pre/post measurement is available for unconfigured or failed live runs.

## Reproduce

From the repository root in a Python 3.12 environment with the package and development extras installed:

```bash
python -m pip install -e '.[dev,production]'
python -m scripts.eval_dataset
python -m scripts.eval_retrieval --split test --output eval/results/2026-12-11
python -m scripts.eval_citations --split test --output eval/results/2026-12-11
python -m scripts.eval_report --summary eval/results/2026-12-11/summary.json --readme eval/README.md
python -m pytest -q tests/test_public_source_eval.py
python -m ruff check scripts/eval_*.py tests/test_public_source_eval.py
python -m ruff format --check scripts/eval_*.py tests/test_public_source_eval.py
python -m mypy src
```

Use `--split dev` with a separate output directory for development. Cached Git objects are checked by exact SHA. The measured environment used CPython 3.12.16, SQLite 3.54.1, SQLAlchemy 2.1.8, tree-sitter 0.25.2 and tree-sitter-go 0.25.0. Latencies are machine-specific. The reports include raw per-case output and the dataset hash.

Provider configuration is read from DevTutor's environment settings. Chat uses `OPENAI_BASE_URL`, `OPENAI_API_KEY`, and `MODEL_NAME` or role overrides via `CAREERFORGE_ROLE_MODELS`. Vector arms use `EMBEDDING_BASE_URL`, `EMBEDDING_API_KEY`, `EMBEDDING_MODEL`, and `EMBEDDING_DIMENSIONS`. The reranker uses `RERANK_URL`, `RERANK_API_KEY`, and `RERANK_MODEL`. Configured live runs make provider calls using the public source excerpts and questions. Unset the corresponding model and endpoint settings to reproduce the offline run.

## Latest measured results

[Raw retrieval](results/2026-12-11/retrieval.json) · [Raw citations](results/2026-12-11/citations.json) · [Generated summary](results/2026-12-11/summary.md)

<!-- benchmark-results:start -->

## Retrieval

Dataset SHA-256 `542969e0aeb8a593c3ec4db0d20718279806078da7c1bdd88ac5697011a98cb2`

Split `test`, 44 questions.

| Arm | Task | N | Recall@5 | Recall@10 | MRR | nDCG@10 | p50 ms | p95 ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lexical | overall | 44 | 0.4205 | 0.5189 | 0.4484 | 0.4043 | 716.3539 | 778.7729 |
| lexical | compare_projects | 2 | 0.1667 | 0.1667 | 0.5067 | 0.2346 | 927.4258 | 953.6678 |
| lexical | explain_implementation | 9 | 0.1852 | 0.1852 | 0.4199 | 0.2213 | 711.1878 | 741.1073 |
| lexical | explain_project_architecture | 12 | 0.3333 | 0.4444 | 0.4124 | 0.3724 | 711.9790 | 764.6949 |
| lexical | locate_symbol | 9 | 0.6667 | 0.8889 | 0.5079 | 0.5947 | 717.7288 | 741.3177 |
| lexical | teach_concept | 12 | 0.5417 | 0.6250 | 0.4515 | 0.4589 | 721.3608 | 768.3087 |
| symbol | overall | 44 | 0.4886 | 0.5568 | 0.4563 | 0.4198 | 196.1784 | 240.8142 |
| symbol | compare_projects | 2 | 0.1667 | 0.1667 | 0.1250 | 0.0908 | 196.1784 | 196.2272 |
| symbol | explain_implementation | 9 | 0.4630 | 0.5741 | 0.4296 | 0.3223 | 196.4358 | 232.2568 |
| symbol | explain_project_architecture | 12 | 0.2500 | 0.3333 | 0.2782 | 0.2451 | 196.9640 | 238.5848 |
| symbol | locate_symbol | 9 | 0.8889 | 0.8889 | 0.8249 | 0.8333 | 194.7477 | 211.6431 |
| symbol | teach_concept | 12 | 0.5000 | 0.5833 | 0.4330 | 0.4122 | 196.3398 | 236.8158 |
| product_offline | overall | 44 | 0.3902 | 0.3902 | 0.3712 | 0.3493 | 6751.0771 | 7287.7523 |
| product_offline | compare_projects | 2 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 11656.9274 | 11679.8705 |
| product_offline | explain_implementation | 9 | 0.1852 | 0.1852 | 0.2963 | 0.1804 | 6819.6661 | 7201.9050 |
| product_offline | explain_project_architecture | 12 | 0.3333 | 0.3333 | 0.3333 | 0.3266 | 6751.0771 | 7243.8681 |
| product_offline | locate_symbol | 9 | 0.4444 | 0.4444 | 0.4444 | 0.4444 | 6367.4448 | 6928.6209 |
| product_offline | teach_concept | 12 | 0.6250 | 0.6250 | 0.4722 | 0.4854 | 6766.0158 | 7098.2658 |

- `vector` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rrf` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL.
- `hybrid_rerank` skipped. No configured EMBEDDING_BASE_URL, EMBEDDING_API_KEY and EMBEDDING_MODEL; No configured RERANK_URL, RERANK_API_KEY and RERANK_MODEL.

## Citations

Dataset SHA-256 `542969e0aeb8a593c3ec4db0d20718279806078da7c1bdd88ac5697011a98cb2`

Split `test`, 44 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 350 | 0 | 70 | 70 | 1.0000 | 0.8333 | 0.0000 |
| wrong_file | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 0 | 0 | 70 | 70 | — | 0.0000 | 0.0000 |
| different_commit | 70 | 0 | 0 | 70 | 1.0000 | 1.0000 | 0.0000 |

Live citation evaluation skipped. Tutor and checker require OPENAI_BASE_URL, OPENAI_API_KEY and MODEL_NAME or configured role model names.

<!-- benchmark-results:end -->
