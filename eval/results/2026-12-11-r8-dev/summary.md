# Round 8 retrieval and freshness development evidence

The 213 retrieval questions come from previously inspected v2 dev (47), v2 test (116), and holdout-v1 (50) splits. Freshness uses the previously inspected 1,230 freshness-v1 question–commit records. The run used local pinned inference and made zero paid model calls. These questions informed the candidate choice, so the gains are in-sample estimates. The coordinator owns the later held-out evaluation.

Baseline source f0952973af7d4d65447023fe65af07cc47740480. Locked candidate source 327c2cce3d3b8b235246570464c0013ecc3fc19f.

| Development fixture | SHA-256 |
| --- | --- |
| public-source-v2 | 47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45 |
| public-source-holdout-v1 | 7c8323b104b258c95d7c068f7e0ce9f446b0b839399e5d938880a490656678aa |
| freshness-v1 | 9c1755ccfe15a0cb9bcfded451d37bdad900fde4a93b64a930f6d162f4d465f0 |

Inference used FastEmbed 0.9.1 and ONNX Runtime 1.32.0. The BGE-small and MiniLM revisions were aa8f8b060edb00e03bfdd08813a2949946c8ba55 and a09144355adeed5f58c8ed011d209bf8ee5a1fec.

The initial service runs inherited a provider credential. Their new database receipts showed only pinned local embedding and reranking. The resumed runs cleared the credential and limited funding to those two model roles.

## Retrieval

The baseline and candidate ran through the funded retrieval service on 213 and 213 questions respectively. The ablations use the same scoped publications, pinned model orders, product reciprocal rank fusion, project interleaving and product 12,000-byte allocator. All pairs report mean per-question Recall@5 and MRR. Span counts use the existing repository, commit, path and inclusive line overlap criteria.

| Cumulative configuration | All 213 | v2 dev | v2 test | Holdout-v1 | nDCG@10 |
| --- | --- | --- | --- | --- | --- |
| Baseline | 56.89% / 0.5567 | 61.52% / 0.5372 | 58.19% / 0.5618 | 49.50% / 0.5633 | 0.4775 |
| #1 weight 1 | 62.75% / 0.6185 | 63.65% / 0.5762 | 62.36% / 0.6078 | 62.83% / 0.6833 | 0.5321 |
| #1+#2 | 62.75% / 0.6185 | 63.65% / 0.5762 | 62.36% / 0.6078 | 62.83% / 0.6833 | 0.5321 |
| #1+#3 cleanup | 63.69% / 0.6354 | 63.65% / 0.5904 | 62.93% / 0.6114 | 65.50% / 0.7333 | 0.5434 |
| #1+#2+#3+#4 8/8 | 64.95% / 0.6424 | 66.13% / 0.6046 | 64.22% / 0.6185 | 65.50% / 0.7333 | 0.5520 |
| Candidate #1–#5 | 64.95% / 0.6424 | 66.13% / 0.6046 | 64.22% / 0.6185 | 65.50% / 0.7333 | 0.5520 |

The candidate gained 36 spans and lost 2. Recall improved on 28 questions and fell on 1. MRR fell on 8 questions (hooks-20, color-11, color-14, v2-a-13, v2-x-14, v2-x-16, new-compare-projects-05, new-explain-implementation-10).

| Added configuration | Spans gained from previous row | Spans lost |
| --- | --- | --- |
| #1 weight 1 | 24 | 1 |
| #1+#2 | 0 | 0 |
| #1+#3 cleanup | 6 | 1 |
| #1+#2+#3+#4 8/8 | 6 | 0 |
| Candidate #1–#5 | 0 | 0 |

### All variants

The baseline uses symbol weight zero. The numbers in #4 labels are the concept and implementation shortlist depths. Architecture and comparison use 30 throughout. Balance uses a round-robin comparison shortlist before reranking. The candidate keeps the global shortlist because the balanced normalized variant recovered the same spans with extra ordering logic.

| Variant | All 213 | v2 dev | v2 test | Holdout-v1 | + spans | − spans | Both sides / 33 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 56.89% / 0.5567 | 61.52% / 0.5372 | 58.19% / 0.5618 | 49.50% / 0.5633 | 0 | 0 | 2 |
| #1 weight 0.3 | 60.88% / 0.6127 | 61.52% / 0.5709 | 62.07% / 0.6078 | 57.50% / 0.6633 | 16 | 0 | 5 |
| #1 weight 1 | 62.75% / 0.6185 | 63.65% / 0.5762 | 62.36% / 0.6078 | 62.83% / 0.6833 | 24 | 1 | 6 |
| #2 alone | 56.89% / 0.5567 | 61.52% / 0.5372 | 58.19% / 0.5618 | 49.50% / 0.5633 | 0 | 0 | 2 |
| #1+#2 | 62.75% / 0.6185 | 63.65% / 0.5762 | 62.36% / 0.6078 | 62.83% / 0.6833 | 24 | 1 | 6 |
| #5 alone | 56.89% / 0.5567 | 61.52% / 0.5372 | 58.19% / 0.5618 | 49.50% / 0.5633 | 0 | 0 | 2 |
| Balance | 57.12% / 0.5579 | 61.52% / 0.5372 | 58.62% / 0.5639 | 49.50% / 0.5633 | 1 | 0 | 2 |
| #3 cleanup | 58.29% / 0.5782 | 61.52% / 0.5514 | 58.76% / 0.5654 | 54.17% / 0.6333 | 8 | 1 | 4 |
| #3 cleanup+balance | 58.29% / 0.5782 | 61.52% / 0.5514 | 58.76% / 0.5654 | 54.17% / 0.6333 | 8 | 1 | 4 |
| #1+Balance | 62.99% / 0.6197 | 63.65% / 0.5762 | 62.79% / 0.6099 | 62.83% / 0.6833 | 25 | 1 | 6 |
| #1+#3 cleanup | 63.69% / 0.6354 | 63.65% / 0.5904 | 62.93% / 0.6114 | 65.50% / 0.7333 | 30 | 2 | 8 |
| #1+#3 cleanup+balance | 63.69% / 0.6354 | 63.65% / 0.5904 | 62.93% / 0.6114 | 65.50% / 0.7333 | 30 | 2 | 8 |
| #4 0/0 | 57.12% / 0.5481 | 59.40% / 0.5266 | 59.48% / 0.5560 | 49.50% / 0.5500 | 2 | 1 | 2 |
| #4 0/8 | 57.75% / 0.5563 | 61.88% / 0.5514 | 59.91% / 0.5568 | 48.83% / 0.5600 | 7 | 2 | 2 |
| #4 0/30 | 57.82% / 0.5556 | 62.94% / 0.5532 | 59.63% / 0.5589 | 48.83% / 0.5500 | 9 | 4 | 2 |
| #4 8/0 | 57.36% / 0.5567 | 61.52% / 0.5372 | 59.05% / 0.5661 | 49.50% / 0.5533 | 1 | 0 | 2 |
| #4 8/8 | 57.98% / 0.5649 | 64.01% / 0.5621 | 59.48% / 0.5668 | 48.83% / 0.5633 | 6 | 1 | 2 |
| #4 8/30 | 58.06% / 0.5642 | 65.07% / 0.5638 | 59.20% / 0.5690 | 48.83% / 0.5533 | 8 | 3 | 2 |
| #4 30/8 | 57.51% / 0.5649 | 64.01% / 0.5621 | 58.62% / 0.5625 | 48.83% / 0.5733 | 5 | 1 | 2 |
| #4 30/30 | 57.59% / 0.5642 | 65.07% / 0.5638 | 58.33% / 0.5647 | 48.83% / 0.5633 | 7 | 3 | 2 |
| #1+#2+#3+#4 0/0 | 63.93% / 0.6307 | 61.52% / 0.5798 | 64.22% / 0.6070 | 65.50% / 0.7333 | 32 | 3 | 8 |
| #1+#2+#3+#4 0/8 | 64.71% / 0.6354 | 64.01% / 0.5940 | 64.66% / 0.6099 | 65.50% / 0.7333 | 37 | 3 | 8 |
| #1+#2+#3+#4 0/30 | 64.63% / 0.6330 | 65.07% / 0.5940 | 64.08% / 0.6099 | 65.50% / 0.7233 | 38 | 5 | 8 |
| #1+#2+#3+#4 8/0 | 64.16% / 0.6377 | 63.65% / 0.5904 | 63.79% / 0.6157 | 65.50% / 0.7333 | 31 | 2 | 8 |
| #1+#2+#3+#4 8/8 | 64.95% / 0.6424 | 66.13% / 0.6046 | 64.22% / 0.6185 | 65.50% / 0.7333 | 36 | 2 | 8 |
| #1+#2+#3+#4 8/30 | 64.87% / 0.6401 | 67.20% / 0.6046 | 63.65% / 0.6185 | 65.50% / 0.7233 | 37 | 4 | 8 |
| #1+#2+#3+#4 30/8 | 64.48% / 0.6401 | 66.13% / 0.6046 | 63.36% / 0.6142 | 65.50% / 0.7333 | 35 | 2 | 8 |
| #1+#2+#3+#4 30/30 | 64.40% / 0.6377 | 67.20% / 0.6046 | 62.79% / 0.6142 | 65.50% / 0.7233 | 36 | 4 | 8 |
| Candidate #1–#5 | 64.95% / 0.6424 | 66.13% / 0.6046 | 64.22% / 0.6185 | 65.50% / 0.7333 | 36 | 2 | 8 |

Kept all five changes. Equal-weight symbol fusion led the lighter vote. Comparison normalization changed 28 queries and improved both metrics with or without the symbol vote. The cumulative eight-document configuration led the other tested depths on pooled Recall@5 and MRR. Without symbol fusion, 8/8 lost recall on holdout-v1 implementation questions. The ORM and freshness changes improved their respective validation costs and decisions.

| Symbol weight variant | In-memory symbol vote p95, ms |
| --- | --- |
| Baseline | 0.001 |
| #1 weight 0.3 | 0.312 |
| #1 weight 1 | 0.427 |

The vote timing covers the replay's 168 semantic questions with the symbol index already resident. The SQLite profile measures the service lookup separately.

| Product call check | Reranked publications |
| --- | --- |
| Locate | 0 |
| Concept | 8 |
| Architecture | 30 |
| Implementation | 8 |
| Compare | 30 |

The funded call check also verified one shared normalized comparison query across embedding and reranking. Across the 45 concept and 45 implementation questions, the selected shortlist depths reduce scored pairs from 1,350 to 720 and increase local reranker calls from 45 to 90.

### Per task

| Variant | Locate (45) | Concept (45) | Architecture (45) | Implementation (45) | Compare (33) |
| --- | --- | --- | --- | --- | --- |
| Baseline | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 22.22% / 0.2576 |
| #1 weight 0.3 | 93.33% / 0.9222 | 66.67% / 0.5907 | 55.19% / 0.5574 | 51.11% / 0.6074 | 29.80% / 0.3030 |
| #1 weight 1 | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 52.59% / 0.5963 | 31.31% / 0.3030 |
| #2 alone | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 22.22% / 0.2576 |
| #1+#2 | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 52.59% / 0.5963 | 31.31% / 0.3030 |
| #5 alone | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 22.22% / 0.2576 |
| Balance | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 23.74% / 0.2652 |
| #3 cleanup | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 31.31% / 0.3965 |
| #3 cleanup+balance | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 31.31% / 0.3965 |
| #1+Balance | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 52.59% / 0.5963 | 32.83% / 0.3106 |
| #1+#3 cleanup | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 52.59% / 0.5963 | 37.37% / 0.4116 |
| #1+#3 cleanup+balance | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 52.59% / 0.5963 | 37.37% / 0.4116 |
| #4 0/0 | 93.33% / 0.9222 | 58.89% / 0.4574 | 55.19% / 0.5241 | 46.67% / 0.5019 | 22.22% / 0.2576 |
| #4 0/8 | 93.33% / 0.9222 | 58.89% / 0.4574 | 55.19% / 0.5241 | 49.63% / 0.5407 | 22.22% / 0.2576 |
| #4 0/30 | 93.33% / 0.9222 | 58.89% / 0.4574 | 55.19% / 0.5241 | 50.00% / 0.5370 | 22.22% / 0.2576 |
| #4 8/0 | 93.33% / 0.9222 | 60.00% / 0.4981 | 55.19% / 0.5241 | 46.67% / 0.5019 | 22.22% / 0.2576 |
| #4 8/8 | 93.33% / 0.9222 | 60.00% / 0.4981 | 55.19% / 0.5241 | 49.63% / 0.5407 | 22.22% / 0.2576 |
| #4 8/30 | 93.33% / 0.9222 | 60.00% / 0.4981 | 55.19% / 0.5241 | 50.00% / 0.5370 | 22.22% / 0.2576 |
| #4 30/8 | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 49.63% / 0.5407 | 22.22% / 0.2576 |
| #4 30/30 | 93.33% / 0.9222 | 57.78% / 0.4981 | 55.19% / 0.5241 | 50.00% / 0.5370 | 22.22% / 0.2576 |
| #1+#2+#3+#4 0/0 | 93.33% / 0.9222 | 72.22% / 0.5963 | 57.04% / 0.5685 | 52.59% / 0.5963 | 37.37% / 0.4116 |
| #1+#2+#3+#4 0/8 | 93.33% / 0.9222 | 72.22% / 0.5963 | 57.04% / 0.5685 | 56.30% / 0.6185 | 37.37% / 0.4116 |
| #1+#2+#3+#4 0/30 | 93.33% / 0.9222 | 72.22% / 0.5963 | 57.04% / 0.5685 | 55.93% / 0.6074 | 37.37% / 0.4116 |
| #1+#2+#3+#4 8/0 | 93.33% / 0.9222 | 73.33% / 0.6296 | 57.04% / 0.5685 | 52.59% / 0.5963 | 37.37% / 0.4116 |
| #1+#2+#3+#4 8/8 | 93.33% / 0.9222 | 73.33% / 0.6296 | 57.04% / 0.5685 | 56.30% / 0.6185 | 37.37% / 0.4116 |
| #1+#2+#3+#4 8/30 | 93.33% / 0.9222 | 73.33% / 0.6296 | 57.04% / 0.5685 | 55.93% / 0.6074 | 37.37% / 0.4116 |
| #1+#2+#3+#4 30/8 | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 56.30% / 0.6185 | 37.37% / 0.4116 |
| #1+#2+#3+#4 30/30 | 93.33% / 0.9222 | 71.11% / 0.6185 | 57.04% / 0.5685 | 55.93% / 0.6074 | 37.37% / 0.4116 |
| Candidate #1–#5 | 93.33% / 0.9222 | 73.33% / 0.6296 | 57.04% / 0.5685 | 56.30% / 0.6185 | 37.37% / 0.4116 |

### Per repository

A comparison is counted for each project it involves.

| Variant | color (57) | colorable (34) | colorama (30) | hooks (48) | its (47) | termenv (30) |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline | 47.95% / 0.4386 | 52.94% / 0.4338 | 47.50% / 0.5389 | 58.33% / 0.5417 | 60.46% / 0.6418 | 41.67% / 0.5000 |
| #1 weight 0.3 | 55.85% / 0.5102 | 52.94% / 0.4510 | 55.83% / 0.6056 | 58.33% / 0.5486 | 60.46% / 0.6826 | 55.00% / 0.6500 |
| #1 weight 1 | 56.43% / 0.5102 | 55.88% / 0.4583 | 57.50% / 0.6056 | 58.33% / 0.5486 | 60.46% / 0.6826 | 63.89% / 0.6833 |
| #2 alone | 47.95% / 0.4386 | 52.94% / 0.4338 | 47.50% / 0.5389 | 58.33% / 0.5417 | 60.46% / 0.6418 | 41.67% / 0.5000 |
| #1+#2 | 56.43% / 0.5102 | 55.88% / 0.4583 | 57.50% / 0.6056 | 58.33% / 0.5486 | 60.46% / 0.6826 | 63.89% / 0.6833 |
| #5 alone | 47.95% / 0.4386 | 52.94% / 0.4338 | 47.50% / 0.5389 | 58.33% / 0.5417 | 60.46% / 0.6418 | 41.67% / 0.5000 |
| Balance | 48.83% / 0.4430 | 52.94% / 0.4338 | 47.50% / 0.5389 | 58.33% / 0.5417 | 61.52% / 0.6472 | 41.67% / 0.5000 |
| #3 cleanup | 48.25% / 0.4547 | 51.47% / 0.4608 | 55.28% / 0.6556 | 60.76% / 0.5451 | 61.52% / 0.6454 | 49.44% / 0.6167 |
| #3 cleanup+balance | 48.25% / 0.4547 | 51.47% / 0.4608 | 55.28% / 0.6556 | 60.76% / 0.5451 | 61.52% / 0.6454 | 49.44% / 0.6167 |
| #1+Balance | 57.31% / 0.5146 | 55.88% / 0.4583 | 57.50% / 0.6056 | 58.33% / 0.5486 | 61.52% / 0.6879 | 63.89% / 0.6833 |
| #1+#3 cleanup | 56.73% / 0.5263 | 54.41% / 0.4853 | 61.94% / 0.6889 | 60.76% / 0.5521 | 61.52% / 0.6862 | 68.33% / 0.7667 |
| #1+#3 cleanup+balance | 56.73% / 0.5263 | 54.41% / 0.4853 | 61.94% / 0.6889 | 60.76% / 0.5521 | 61.52% / 0.6862 | 68.33% / 0.7667 |
| #4 0/0 | 47.95% / 0.4269 | 52.94% / 0.4338 | 47.50% / 0.5167 | 58.33% / 0.5451 | 61.52% / 0.6277 | 41.67% / 0.5000 |
| #4 0/8 | 49.42% / 0.4313 | 52.94% / 0.4387 | 47.50% / 0.5333 | 58.33% / 0.5347 | 63.30% / 0.6560 | 40.56% / 0.5000 |
| #4 0/30 | 50.00% / 0.4357 | 52.94% / 0.4461 | 47.50% / 0.5167 | 59.38% / 0.5312 | 61.88% / 0.6560 | 40.56% / 0.5000 |
| #4 8/0 | 47.95% / 0.4386 | 52.94% / 0.4338 | 47.50% / 0.5222 | 60.42% / 0.5521 | 60.46% / 0.6418 | 41.67% / 0.5000 |
| #4 8/8 | 49.42% / 0.4430 | 52.94% / 0.4387 | 47.50% / 0.5389 | 60.42% / 0.5417 | 62.23% / 0.6702 | 40.56% / 0.5000 |
| #4 8/30 | 50.00% / 0.4474 | 52.94% / 0.4461 | 47.50% / 0.5222 | 61.46% / 0.5382 | 60.82% / 0.6702 | 40.56% / 0.5000 |
| #4 30/8 | 49.42% / 0.4430 | 52.94% / 0.4387 | 47.50% / 0.5556 | 58.33% / 0.5312 | 62.23% / 0.6702 | 40.56% / 0.5000 |
| #4 30/30 | 50.00% / 0.4474 | 52.94% / 0.4461 | 47.50% / 0.5389 | 59.38% / 0.5278 | 60.82% / 0.6702 | 40.56% / 0.5000 |
| #1+#2+#3+#4 0/0 | 56.73% / 0.5175 | 54.41% / 0.4853 | 61.94% / 0.6889 | 60.76% / 0.5556 | 62.59% / 0.6720 | 68.33% / 0.7667 |
| #1+#2+#3+#4 0/8 | 58.19% / 0.5175 | 54.41% / 0.4902 | 61.94% / 0.6889 | 60.76% / 0.5451 | 64.36% / 0.7004 | 68.33% / 0.7667 |
| #1+#2+#3+#4 0/30 | 58.19% / 0.5175 | 54.41% / 0.5000 | 61.94% / 0.6722 | 61.81% / 0.5382 | 62.94% / 0.7004 | 68.33% / 0.7667 |
| #1+#2+#3+#4 8/0 | 56.73% / 0.5263 | 54.41% / 0.4853 | 61.94% / 0.6889 | 62.85% / 0.5625 | 61.52% / 0.6862 | 68.33% / 0.7667 |
| #1+#2+#3+#4 8/8 | 58.19% / 0.5263 | 54.41% / 0.4902 | 61.94% / 0.6889 | 62.85% / 0.5521 | 63.30% / 0.7145 | 68.33% / 0.7667 |
| #1+#2+#3+#4 8/30 | 58.19% / 0.5263 | 54.41% / 0.5000 | 61.94% / 0.6722 | 63.89% / 0.5451 | 61.88% / 0.7145 | 68.33% / 0.7667 |
| #1+#2+#3+#4 30/8 | 58.19% / 0.5263 | 54.41% / 0.4902 | 61.94% / 0.6889 | 60.76% / 0.5417 | 63.30% / 0.7145 | 68.33% / 0.7667 |
| #1+#2+#3+#4 30/30 | 58.19% / 0.5263 | 54.41% / 0.5000 | 61.94% / 0.6722 | 61.81% / 0.5347 | 61.88% / 0.7145 | 68.33% / 0.7667 |
| Candidate #1–#5 | 58.19% / 0.5263 | 54.41% / 0.4902 | 61.94% / 0.6889 | 62.85% / 0.5521 | 63.30% / 0.7145 | 68.33% / 0.7667 |

### Leave one repository out

Each column excludes every question involving the named repository.

| Variant | color (156) | colorable (179) | colorama (183) | hooks (165) | its (166) | termenv (183) |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline | 60.15% / 0.5999 | 57.64% / 0.5801 | 58.42% / 0.5597 | 56.46% / 0.5611 | 55.87% / 0.5326 | 59.38% / 0.5660 |
| #1 weight 0.3 | 62.71% / 0.6501 | 62.38% / 0.6434 | 61.70% / 0.6138 | 61.62% / 0.6313 | 60.99% / 0.5929 | 61.84% / 0.6066 |
| #1 weight 1 | 65.06% / 0.6581 | 64.06% / 0.6490 | 63.62% / 0.6207 | 64.04% / 0.6389 | 63.40% / 0.6004 | 62.57% / 0.6079 |
| #2 alone | 60.15% / 0.5999 | 57.64% / 0.5801 | 58.42% / 0.5597 | 56.46% / 0.5611 | 55.87% / 0.5326 | 59.38% / 0.5660 |
| #1+#2 | 65.06% / 0.6581 | 64.06% / 0.6490 | 63.62% / 0.6207 | 64.04% / 0.6389 | 63.40% / 0.6004 | 62.57% / 0.6079 |
| #5 alone | 60.15% / 0.5999 | 57.64% / 0.5801 | 58.42% / 0.5597 | 56.46% / 0.5611 | 55.87% / 0.5326 | 59.38% / 0.5660 |
| Balance | 60.15% / 0.5999 | 57.91% / 0.5815 | 58.70% / 0.5610 | 56.77% / 0.5626 | 55.87% / 0.5326 | 59.65% / 0.5674 |
| #3 cleanup | 61.97% / 0.6234 | 59.59% / 0.6006 | 58.79% / 0.5656 | 57.58% / 0.5879 | 57.38% / 0.5592 | 59.74% / 0.5719 |
| #3 cleanup+balance | 61.97% / 0.6234 | 59.59% / 0.6006 | 58.79% / 0.5656 | 57.58% / 0.5879 | 57.38% / 0.5592 | 59.74% / 0.5719 |
| #1+Balance | 65.06% / 0.6581 | 64.34% / 0.6504 | 63.89% / 0.6220 | 64.34% / 0.6404 | 63.40% / 0.6004 | 62.84% / 0.6093 |
| #1+#3 cleanup | 66.24% / 0.6752 | 65.46% / 0.6639 | 63.98% / 0.6266 | 64.55% / 0.6596 | 64.31% / 0.6210 | 62.93% / 0.6138 |
| #1+#3 cleanup+balance | 66.24% / 0.6752 | 65.46% / 0.6639 | 63.98% / 0.6266 | 64.55% / 0.6596 | 64.31% / 0.6210 | 62.93% / 0.6138 |
| #4 0/0 | 60.47% / 0.5924 | 57.91% / 0.5698 | 58.70% / 0.5533 | 56.77% / 0.5490 | 55.87% / 0.5256 | 59.65% / 0.5560 |
| #4 0/8 | 60.79% / 0.6020 | 58.66% / 0.5787 | 59.43% / 0.5601 | 57.58% / 0.5626 | 56.17% / 0.5281 | 60.56% / 0.5656 |
| #4 0/30 | 60.68% / 0.5994 | 58.75% / 0.5764 | 59.52% / 0.5619 | 57.37% / 0.5626 | 56.68% / 0.5271 | 60.66% / 0.5647 |
| #4 8/0 | 60.79% / 0.5999 | 58.19% / 0.5801 | 58.97% / 0.5624 | 56.46% / 0.5581 | 56.48% / 0.5326 | 59.93% / 0.5660 |
| #4 8/8 | 61.11% / 0.6095 | 58.94% / 0.5889 | 59.70% / 0.5692 | 57.27% / 0.5717 | 56.78% / 0.5351 | 60.84% / 0.5756 |
| #4 8/30 | 61.00% / 0.6068 | 59.03% / 0.5866 | 59.79% / 0.5710 | 57.07% / 0.5717 | 57.28% / 0.5341 | 60.93% / 0.5747 |
| #4 30/8 | 60.47% / 0.6095 | 58.38% / 0.5889 | 59.15% / 0.5665 | 57.27% / 0.5747 | 56.17% / 0.5351 | 60.29% / 0.5756 |
| #4 30/30 | 60.36% / 0.6068 | 58.47% / 0.5866 | 59.24% / 0.5683 | 57.07% / 0.5747 | 56.68% / 0.5341 | 60.38% / 0.5747 |
| #1+#2+#3+#4 0/0 | 66.56% / 0.6720 | 65.74% / 0.6583 | 64.25% / 0.6211 | 64.85% / 0.6525 | 64.31% / 0.6190 | 63.21% / 0.6084 |
| #1+#2+#3+#4 0/8 | 67.09% / 0.6784 | 66.67% / 0.6629 | 65.16% / 0.6266 | 65.86% / 0.6616 | 64.81% / 0.6170 | 64.12% / 0.6138 |
| #1+#2+#3+#4 0/30 | 66.99% / 0.6752 | 66.57% / 0.6583 | 65.07% / 0.6266 | 65.45% / 0.6606 | 65.11% / 0.6140 | 64.03% / 0.6111 |
| #1+#2+#3+#4 8/0 | 66.88% / 0.6784 | 66.01% / 0.6667 | 64.53% / 0.6293 | 64.55% / 0.6596 | 64.91% / 0.6240 | 63.48% / 0.6166 |
| #1+#2+#3+#4 8/8 | 67.41% / 0.6848 | 66.95% / 0.6713 | 65.44% / 0.6348 | 65.56% / 0.6687 | 65.41% / 0.6220 | 64.39% / 0.6220 |
| #1+#2+#3+#4 8/30 | 67.31% / 0.6816 | 66.85% / 0.6667 | 65.35% / 0.6348 | 65.15% / 0.6677 | 65.71% / 0.6190 | 64.30% / 0.6193 |
| #1+#2+#3+#4 30/8 | 66.77% / 0.6816 | 66.39% / 0.6685 | 64.89% / 0.6321 | 65.56% / 0.6687 | 64.81% / 0.6190 | 63.84% / 0.6193 |
| #1+#2+#3+#4 30/30 | 66.67% / 0.6784 | 66.29% / 0.6639 | 64.80% / 0.6321 | 65.15% / 0.6677 | 65.11% / 0.6160 | 63.75% / 0.6166 |
| Candidate #1–#5 | 67.41% / 0.6848 | 66.95% / 0.6713 | 65.44% / 0.6348 | 65.56% / 0.6687 | 65.41% / 0.6220 | 64.39% / 0.6220 |

### Candidate span changes

| Change | Question | Gold index | Repository | Path | Lines |
| --- | --- | --- | --- | --- | --- |
| Gained | hooks-10 | 1 | hooks | src/pyproject_hooks/_in_process/_in_process.py | 265–265 |
| Gained | its-16 | 2 | its | src/itsdangerous/url_safe.py | 37–37 |
| Gained | its-16 | 3 | its | src/itsdangerous/url_safe.py | 46–46 |
| Gained | color-09 | 1 | color | color.go | 534–534 |
| Gained | color-09 | 2 | color | color.go | 543–543 |
| Gained | color-16 | 3 | color | color_windows.go | 12–12 |
| Gained | color-17 | 2 | color | color.go | 294–294 |
| Gained | color-17 | 3 | color | color.go | 300–300 |
| Gained | color-20 | 2 | color | color.go | 476–476 |
| Gained | hooks+color-01 | 1 | hooks | src/pyproject_hooks/_in_process/_in_process.py | 76–76 |
| Gained | hooks+color-01 | 2 | hooks | src/pyproject_hooks/_in_process/_in_process.py | 78–78 |
| Gained | v2-c-12 | 1 | color | color.go | 569–569 |
| Gained | v2-c-15 | 1 | color | color.go | 573–573 |
| Gained | v2-c-15 | 2 | color | color.go | 576–576 |
| Gained | v2-c-16 | 1 | colorable | colorable_others.go | 19–19 |
| Gained | v2-f-05 | 3 | its | src/itsdangerous/_json.py | 12–12 |
| Gained | v2-f-12 | 1 | color | color.go | 712–712 |
| Gained | v2-f-13 | 1 | color | color.go | 416–416 |
| Gained | v2-f-14 | 1 | color | color.go | 206–206 |
| Gained | v2-x-14 | 2 | its | src/itsdangerous/exc.py | 106–106 |
| Gained | new-compare-projects-03 | 1 | colorama | colorama/ansi.py | 36–40 |
| Gained | new-compare-projects-03 | 2 | termenv | screen.go | 145–148 |
| Gained | new-compare-projects-04 | 2 | termenv | screen.go | 289–292 |
| Gained | new-compare-projects-05 | 2 | termenv | style.go | 43–56 |
| Gained | new-compare-projects-07 | 3 | termenv | color.go | 76–89 |
| Gained | new-compare-projects-08 | 1 | colorama | colorama/ansi.py | 21–22 |
| Gained | new-compare-projects-08 | 2 | termenv | screen.go | 177–181 |
| Gained | new-compare-projects-09 | 2 | termenv | output.go | 64–86 |
| Gained | new-compare-projects-10 | 1 | colorama | colorama/ansitowin32.py | 49–59 |
| Gained | new-teach-concept-07 | 1 | termenv | style.go | 42–56 |
| Gained | new-teach-concept-08 | 1 | termenv | profile.go | 11–23 |
| Gained | new-explain-project-architecture-06 | 2 | termenv | output.go | 23–36 |
| Gained | new-explain-project-architecture-08 | 1 | termenv | output.go | 23–36 |
| Gained | new-explain-implementation-07 | 1 | termenv | profile.go | 84–106 |
| Gained | new-explain-implementation-09 | 2 | termenv | screen.go | 120–123 |
| Gained | new-explain-implementation-10 | 3 | termenv | color.go | 114–130 |
| Lost | v2-x-09 | 1 | color | color.go | 554–554 |
| Lost | new-explain-implementation-10 | 2 | termenv | termenv_unix.go | 78–98 |

<details>
<summary>Per-variant span changes against the baseline</summary>

Each entry gives the question ID and the one-based gold span index.

| Variant | Gained | Lost |
| --- | --- | --- |
| #1 weight 0.3 | color-09/1, color-09/2, color-17/2, color-17/3, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-f-13/1, v2-f-14/1, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-08/1, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-08/1, new-explain-implementation-07/1 | — |
| #1 weight 1 | color-09/1, color-09/2, color-17/2, color-17/3, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | new-explain-implementation-10/2 |
| #2 alone | — | — |
| #1+#2 | color-09/1, color-09/2, color-17/2, color-17/3, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | new-explain-implementation-10/2 |
| #5 alone | — | — |
| Balance | v2-x-20/2 | — |
| #3 cleanup | hooks+color-01/1, hooks+color-01/2, v2-x-14/2, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/2 | v2-x-09/1 |
| #3 cleanup+balance | hooks+color-01/1, hooks+color-01/2, v2-x-14/2, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/2 | v2-x-09/1 |
| #1+Balance | color-09/1, color-09/2, color-17/2, color-17/3, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-20/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | new-explain-implementation-10/2 |
| #1+#3 cleanup | color-09/1, color-09/2, color-17/2, color-17/3, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |
| #1+#3 cleanup+balance | color-09/1, color-09/2, color-17/2, color-17/3, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |
| #4 0/0 | hooks-10/1, v2-c-02/1 | hooks-07/1 |
| #4 0/8 | hooks-10/1, its-16/2, its-16/3, color-16/3, color-20/2, v2-c-02/1, v2-f-05/3 | hooks-07/1, new-explain-implementation-06/1 |
| #4 0/30 | hooks-10/1, hooks-16/2, its-16/2, its-16/3, color-16/3, color-20/2, v2-c-02/1, v2-f-05/3, v2-f-14/1 | hooks-07/1, v2-f-01/2, v2-f-01/3, new-explain-implementation-06/1 |
| #4 8/0 | hooks-10/1 | — |
| #4 8/8 | hooks-10/1, its-16/2, its-16/3, color-16/3, color-20/2, v2-f-05/3 | new-explain-implementation-06/1 |
| #4 8/30 | hooks-10/1, hooks-16/2, its-16/2, its-16/3, color-16/3, color-20/2, v2-f-05/3, v2-f-14/1 | v2-f-01/2, v2-f-01/3, new-explain-implementation-06/1 |
| #4 30/8 | its-16/2, its-16/3, color-16/3, color-20/2, v2-f-05/3 | new-explain-implementation-06/1 |
| #4 30/30 | hooks-16/2, its-16/2, its-16/3, color-16/3, color-20/2, v2-f-05/3, v2-f-14/1 | v2-f-01/2, v2-f-01/3, new-explain-implementation-06/1 |
| #1+#2+#3+#4 0/0 | hooks-10/1, color-09/1, color-09/2, color-17/2, color-17/3, hooks+color-01/1, hooks+color-01/2, v2-c-02/1, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | hooks-07/1, v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 0/8 | hooks-10/1, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-02/1, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | hooks-07/1, v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 0/30 | hooks-10/1, hooks-16/2, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-02/1, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | hooks-07/1, v2-f-01/2, v2-f-01/3, v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 8/0 | hooks-10/1, color-09/1, color-09/2, color-17/2, color-17/3, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 8/8 | hooks-10/1, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 8/30 | hooks-10/1, hooks-16/2, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-f-01/2, v2-f-01/3, v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 30/8 | its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |
| #1+#2+#3+#4 30/30 | hooks-16/2, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-f-01/2, v2-f-01/3, v2-x-09/1, new-explain-implementation-10/2 |
| Candidate #1–#5 | hooks-10/1, its-16/2, its-16/3, color-09/1, color-09/2, color-16/3, color-17/2, color-17/3, color-20/2, hooks+color-01/1, hooks+color-01/2, v2-c-12/1, v2-c-15/1, v2-c-15/2, v2-c-16/1, v2-f-05/3, v2-f-12/1, v2-f-13/1, v2-f-14/1, v2-x-14/2, new-compare-projects-03/1, new-compare-projects-03/2, new-compare-projects-04/2, new-compare-projects-05/2, new-compare-projects-07/3, new-compare-projects-08/1, new-compare-projects-08/2, new-compare-projects-09/2, new-compare-projects-10/1, new-teach-concept-07/1, new-teach-concept-08/1, new-explain-project-architecture-06/2, new-explain-project-architecture-08/1, new-explain-implementation-07/1, new-explain-implementation-09/2, new-explain-implementation-10/3 | v2-x-09/1, new-explain-implementation-10/2 |

</details>

## SQLite validation and latency

With #2 alone, 213 paired questions had identical ordered citations, selected bytes, source scope, candidate counts, uncovered reasons and exception outcomes. Funded retrieval performed its second validation.

The four-question profile uses hooks-17, v2-x-01, new-explain-implementation-06 and new-compare-projects-06. Fresh checkpoint copies and two passes in opposite orders give eight observations per arm and state. Clean wall time and instrumented SQL are from separate processes. These are shared-host timings.

| Arm | Run | State | Wall s mean / p50 / p95 | Mean SQL | Peak RSS MiB | Max additional retained rows |
| --- | --- | --- | --- | --- | --- | --- |
| product_offline | clean | base | 12.017 / 11.100 / 19.140 | — | 167.7 | — |
| product_offline | clean | row | 9.038 / 9.334 / 12.557 | — | 169.0 | — |
| product_offline | sql | base | 11.693 / 10.339 / 18.998 | 13997.5 | 167.9 | 0 |
| product_offline | sql | row | 8.317 / 8.102 / 12.958 | 8983.5 | 169.3 | 2945 |
| hybrid_rerank | clean | base | 20.489 / 18.081 / 36.444 | — | 638.8 | — |
| hybrid_rerank | clean | row | 12.683 / 11.033 / 23.487 | — | 679.0 | — |
| hybrid_rerank | sql | base | 26.027 / 22.449 / 46.175 | 24507.2 | 634.2 | 0 |
| hybrid_rerank | sql | row | 18.807 / 17.954 / 29.581 | 15584.0 | 664.7 | 2945 |

| Arm | Phase | Baseline mean SQL / seconds | #2 mean SQL / seconds |
| --- | --- | --- | --- |
| product_offline | select | 2623.2 / 2.277 | 2013.0 / 1.772 |
| product_offline | pack | 7586.0 / 7.068 | 5405.2 / 5.302 |
| product_offline | support | 3341.2 / 1.671 | 1118.2 / 0.484 |
| product_offline | lex | 1.0 / 0.010 | 1.0 / 0.011 |
| product_offline | vector | 0.0 / 0.000 | 0.0 / 0.000 |
| product_offline | embedding | 0.0 / 0.000 | 0.0 / 0.000 |
| product_offline | reranker | 0.0 / 0.000 | 0.0 / 0.000 |
| product_offline | allocate | 0.0 / 0.098 | 0.0 / 0.094 |
| product_offline | etc | 446.0 / — | 446.0 / — |
| hybrid_rerank | select | 5246.5 / 4.780 | 4026.0 / 3.762 |
| hybrid_rerank | pack | 15172.0 / 15.466 | 10810.5 / 11.024 |
| hybrid_rerank | support | 3341.2 / 1.742 | 0.0 / 0.067 |
| hybrid_rerank | lex | 1.0 / 0.011 | 1.0 / 0.009 |
| hybrid_rerank | vector | 1.0 / 0.073 | 1.0 / 0.067 |
| hybrid_rerank | embedding | 108.0 / 0.109 | 108.0 / 0.110 |
| hybrid_rerank | reranker | 192.0 / 3.245 | 192.0 / 3.003 |
| hybrid_rerank | allocate | 0.0 / 0.048 | 0.0 / 0.056 |
| hybrid_rerank | etc | 445.5 / — | 445.5 / — |

<details>
<summary>All profile repetitions</summary>

| Arm | Run | Repeat | State | Question | Wall s | SQL | Process peak RSS MiB | Retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| product_offline | clean | 1 | base | hooks-17 | 7.272 | — | 122.0 | — |
| product_offline | clean | 1 | base | v2-x-01 | 10.296 | — | 125.1 | — |
| product_offline | clean | 1 | base | new-compare-projects-06 | 16.507 | — | 167.7 | — |
| product_offline | clean | 1 | base | new-explain-implementation-06 | 13.399 | — | 167.7 | — |
| product_offline | clean | 1 | row | hooks-17 | 6.235 | — | 126.0 | — |
| product_offline | clean | 1 | row | v2-x-01 | 7.370 | — | 129.9 | — |
| product_offline | clean | 1 | row | new-compare-projects-06 | 11.196 | — | 168.9 | — |
| product_offline | clean | 1 | row | new-explain-implementation-06 | 10.820 | — | 168.9 | — |
| product_offline | clean | 2 | base | new-explain-implementation-06 | 11.731 | — | 121.3 | — |
| product_offline | clean | 2 | base | new-compare-projects-06 | 20.557 | — | 127.8 | — |
| product_offline | clean | 2 | base | v2-x-01 | 10.470 | — | 167.4 | — |
| product_offline | clean | 2 | base | hooks-17 | 5.904 | — | 167.4 | — |
| product_offline | clean | 2 | row | new-explain-implementation-06 | 10.224 | — | 125.4 | — |
| product_offline | clean | 2 | row | new-compare-projects-06 | 13.290 | — | 133.4 | — |
| product_offline | clean | 2 | row | v2-x-01 | 8.444 | — | 169.0 | — |
| product_offline | clean | 2 | row | hooks-17 | 4.722 | — | 169.0 | — |
| product_offline | sql | 1 | base | hooks-17 | 8.837 | 8853 | 122.3 | 0 |
| product_offline | sql | 1 | base | v2-x-01 | 8.231 | 12183 | 125.4 | 0 |
| product_offline | sql | 1 | base | new-compare-projects-06 | 19.265 | 20909 | 167.9 | 0 |
| product_offline | sql | 1 | base | new-explain-implementation-06 | 10.875 | 14045 | 167.9 | 0 |
| product_offline | sql | 1 | row | hooks-17 | 4.980 | 5922 | 126.2 | 1902 |
| product_offline | sql | 1 | row | v2-x-01 | 6.787 | 7923 | 130.1 | 2236 |
| product_offline | sql | 1 | row | new-compare-projects-06 | 13.083 | 13116 | 169.3 | 2945 |
| product_offline | sql | 1 | row | new-explain-implementation-06 | 8.251 | 8973 | 169.3 | 2261 |
| product_offline | sql | 2 | base | new-explain-implementation-06 | 10.787 | 14045 | 121.3 | 0 |
| product_offline | sql | 2 | base | new-compare-projects-06 | 18.500 | 20909 | 127.8 | 0 |
| product_offline | sql | 2 | base | v2-x-01 | 9.892 | 12183 | 167.7 | 0 |
| product_offline | sql | 2 | base | hooks-17 | 7.156 | 8853 | 167.7 | 0 |
| product_offline | sql | 2 | row | new-explain-implementation-06 | 8.736 | 8973 | 125.4 | 2261 |
| product_offline | sql | 2 | row | new-compare-projects-06 | 12.725 | 13116 | 133.4 | 2945 |
| product_offline | sql | 2 | row | v2-x-01 | 7.952 | 7923 | 169.2 | 2236 |
| product_offline | sql | 2 | row | hooks-17 | 4.018 | 5922 | 169.2 | 1902 |
| hybrid_rerank | clean | 1 | base | hooks-17 | 8.901 | — | 450.8 | — |
| hybrid_rerank | clean | 1 | base | v2-x-01 | 19.813 | — | 522.1 | — |
| hybrid_rerank | clean | 1 | base | new-compare-projects-06 | 33.309 | — | 638.8 | — |
| hybrid_rerank | clean | 1 | base | new-explain-implementation-06 | 16.349 | — | 638.8 | — |
| hybrid_rerank | clean | 1 | row | hooks-17 | 7.347 | — | 488.3 | — |
| hybrid_rerank | clean | 1 | row | v2-x-01 | 8.874 | — | 561.3 | — |
| hybrid_rerank | clean | 1 | row | new-compare-projects-06 | 26.943 | — | 679.0 | — |
| hybrid_rerank | clean | 1 | row | new-explain-implementation-06 | 13.029 | — | 679.0 | — |
| hybrid_rerank | clean | 2 | base | new-explain-implementation-06 | 16.131 | — | 455.7 | — |
| hybrid_rerank | clean | 2 | base | new-compare-projects-06 | 38.132 | — | 593.3 | — |
| hybrid_rerank | clean | 2 | base | v2-x-01 | 22.976 | — | 603.0 | — |
| hybrid_rerank | clean | 2 | base | hooks-17 | 8.303 | — | 603.0 | — |
| hybrid_rerank | clean | 2 | row | new-explain-implementation-06 | 14.201 | — | 494.8 | — |
| hybrid_rerank | clean | 2 | row | new-compare-projects-06 | 17.070 | — | 633.4 | — |
| hybrid_rerank | clean | 2 | row | v2-x-01 | 9.037 | — | 639.1 | — |
| hybrid_rerank | clean | 2 | row | hooks-17 | 4.959 | — | 639.1 | — |
| hybrid_rerank | sql | 1 | base | hooks-17 | 12.510 | 15553 | 452.5 | 0 |
| hybrid_rerank | sql | 1 | base | v2-x-01 | 23.406 | 21636 | 523.2 | 0 |
| hybrid_rerank | sql | 1 | base | new-compare-projects-06 | 48.091 | 36493 | 634.0 | 0 |
| hybrid_rerank | sql | 1 | base | new-explain-implementation-06 | 27.540 | 24347 | 634.2 | 0 |
| hybrid_rerank | sql | 1 | row | hooks-17 | 9.374 | 10288 | 474.9 | 1902 |
| hybrid_rerank | sql | 1 | row | v2-x-01 | 20.247 | 14031 | 545.6 | 2236 |
| hybrid_rerank | sql | 1 | row | new-compare-projects-06 | 30.105 | 22687 | 664.7 | 2945 |
| hybrid_rerank | sql | 1 | row | new-explain-implementation-06 | 16.048 | 15330 | 664.7 | 2261 |
| hybrid_rerank | sql | 2 | base | new-explain-implementation-06 | 19.840 | 24347 | 477.7 | 0 |
| hybrid_rerank | sql | 2 | base | new-compare-projects-06 | 42.618 | 36493 | 616.2 | 0 |
| hybrid_rerank | sql | 2 | base | v2-x-01 | 21.491 | 21636 | 625.4 | 0 |
| hybrid_rerank | sql | 2 | base | hooks-17 | 12.717 | 15553 | 625.4 | 0 |
| hybrid_rerank | sql | 2 | row | new-explain-implementation-06 | 16.250 | 15330 | 451.5 | 2261 |
| hybrid_rerank | sql | 2 | row | new-compare-projects-06 | 28.608 | 22687 | 590.8 | 2945 |
| hybrid_rerank | sql | 2 | row | v2-x-01 | 19.658 | 14031 | 596.2 | 2236 |
| hybrid_rerank | sql | 2 | row | hooks-17 | 10.166 | 10288 | 596.2 | 1902 |

</details>

| 213-question funded service run | Wall s mean / p50 / p95 | Peak RSS MiB |
| --- | --- | --- |
| base | 11.854 / 10.785 / 24.939 | 944.7 |
| row | 10.568 / 9.806 / 20.881 | 935.0 |
| final | 10.699 / 9.943 / 20.018 | 825.7 |

| Task | Baseline mean / p50 / p95 s | #2 only | Candidate |
| --- | --- | --- | --- |
| Locate | 7.060 / 7.596 / 14.121 | 6.740 / 7.488 / 11.293 | 6.852 / 6.708 / 10.999 |
| Concept | 12.078 / 12.846 / 20.888 | 10.357 / 11.689 / 14.924 | 8.706 / 8.813 / 11.999 |
| Architecture | 12.156 / 14.744 / 17.910 | 11.559 / 12.933 / 17.273 | 12.824 / 13.227 / 16.791 |
| Implementation | 7.553 / 8.237 / 13.612 | 6.893 / 7.077 / 11.024 | 8.658 / 9.228 / 10.820 |
| Compare | 23.541 / 22.335 / 30.629 | 19.735 / 19.965 / 23.224 | 18.546 / 18.367 / 22.563 |

In the 20-question instrumented candidate sample, 16 non-LOCATE queries called the scoped symbol lookup. Its p50/p95 were 4.13/20.83 ms.

## Freshness-v1

Both runs recomputed all 1,230 records across 60 descendant commits. The recomputed baseline exactly matched the archived unit records. The three changed content decisions were false positives, and their mapped quotes match the original bytes.

| Strategy | State | TP | FP | FN | TN | Precision | Recall | F1 | Review units | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | Baseline | 17 | 533 | 0 | 680 | 3.09% | 100.00% | 6.00% | 550 | 55.28% |
| file | #5 | 17 | 533 | 0 | 680 | 3.09% | 100.00% | 6.00% | 550 | 55.28% |
| line_overlap | Baseline | 17 | 24 | 0 | 1189 | 41.46% | 100.00% | 58.62% | 41 | 96.67% |
| line_overlap | #5 | 17 | 24 | 0 | 1189 | 41.46% | 100.00% | 58.62% | 41 | 96.67% |
| content | Baseline | 17 | 27 | 0 | 1186 | 38.64% | 100.00% | 55.74% | 44 | 96.42% |
| content | #5 | 17 | 24 | 0 | 1189 | 41.46% | 100.00% | 58.62% | 41 | 96.67% |

| Timing pass | State | Exact shifted remaps | Mapper p50 / p95 ms per commit |
| --- | --- | --- | --- |
| 1 | Baseline | 230/232 | 35.39 / 90.60 |
| 1 | #5 | 232/232 | 44.95 / 105.61 |
| 2 | Baseline | 230/232 | 52.87 / 150.01 |
| 2 | #5 | 232/232 | 53.86 / 142.75 |

The timing passes used opposite execution orders on the shared host.

| Unit | Path | Old status | New status | New lines |
| --- | --- | --- | --- | --- |
| its:974a575337fd10f03e812fd0586bcc32affd3805:v2-c-03 | src/itsdangerous/timed.py | changed | remapped | 180–180 |
| its:974a575337fd10f03e812fd0586bcc32affd3805:v2-c-03 | src/itsdangerous/timed.py | changed | remapped | 181–181 |
| termenv:33b642cf2d29c648e9e58c3ce7f5ab384c10d929:new-compare-projects-07 | color.go | deleted | unchanged | 76–89 |
| termenv:db1394890273d0e9a275a3154114736f937f56f2:new-compare-projects-07 | color.go | deleted | unchanged | 76–89 |

## Checks and open issues

- Initial symbol regression suites · 31 passed.

- Initial focused suites · 2 failed, 48 passed.

- Corrected comparison-query and row-lifetime fixtures · 2 passed.

- Related retrieval, cache, privacy and freshness suites · 217 passed.

- Disposable PostgreSQL/pgvector and Redis tests · 14 passed.

- Offline validation runner tests · 34 passed.

- Pi runtime suite after installing the locked SDK dependencies · 35 passed.

- Full offline suite · passed, 4229/4229 completed, 76 excluded by the CI marker expression. Outcomes 4225 passed, 4 skipped.

- The full suite used the repository runner, four workers and Python 3.12 line coverage.

- Two full-suite skips required the legacy compatibility harnesses. The other two were Pi SDK cases that passed in the separate Pi rerun.

- Ruff check, Ruff format check and mypy passed.

- Comparison gains are concentrated in the existing colorama–termenv questions. Long-distance unnamed implementation and architecture spans remain difficult.

- Live answer and citation quality, deployment latency and the coordinator’s held-out evaluation remain open.
