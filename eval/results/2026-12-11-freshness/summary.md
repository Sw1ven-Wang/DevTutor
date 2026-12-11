# Knowledge freshness evaluation

Frozen Git targets SHA-256 `9c1755ccfe15a0cb9bcfded451d37bdad900fde4a93b64a930f6d162f4d465f0`. Detection is scored by question and target commit, restricted to that repository's original gold spans. A question is affected if any gold anchor is absent from its histogram-diff projected span at B.

| Repository | Targets | No cited files changed | Pairs | Affected | Unaffected |
| --- | --- | --- | --- | --- | --- |
| hooks | 5 | 1 | 240 | 0 | 240 |
| its | 5 | 1 | 235 | 3 | 232 |
| color | 5 | 1 | 285 | 1 | 284 |
| colorable | 5 | 0 | 170 | 9 | 161 |
| colorama | 5 | 0 | 150 | 2 | 148 |
| termenv | 5 | 1 | 150 | 2 | 148 |

| Strategy | TP | FP | FN | TN | Precision | Recall | F1 | Reverify / build all | Work saved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | 17 | 533 | 0 | 680 | 3.09% | 100.00% | 6.00% | 550/1230 | 55.28% |
| line_overlap | 17 | 24 | 0 | 1189 | 41.46% | 100.00% | 58.62% | 41/1230 | 96.67% |
| content | 17 | 27 | 0 | 1186 | 38.64% | 100.00% | 55.74% | 44/1230 | 96.42% |

Exact remaps of shifted, unchanged spans 230/232. Detector p50/p95 22.00/60.66 ms per commit, including target symbol indexing and production Git diff and mapping. Git object fetch, gold scoring and model calls are outside the timer.

## Detector latency by target commit

| Repository | Commit B | PR head | Gold affected / pairs | Detector ms |
| --- | --- | --- | --- | --- |
| hooks | `ac270c497092` | 241 | 0/48 | 17.41 |
| hooks | `29384e1b4ac8` | 242 | 0/48 | 19.15 |
| hooks | `f0dd758965ac` | 243 | 0/48 | 12.85 |
| hooks | `5d5051071a6b` | 246 | 0/48 | 13.48 |
| hooks | `a6fc1eb65e30` | 244 | 0/48 | 42.98 |
| its | `d3dd24ae8913` | 412 | 0/47 | 14.60 |
| its | `f021e43914ec` | 413 | 0/47 | 15.65 |
| its | `9554b32a684b` | 419 | 1/47 | 12.32 |
| its | `974a575337fd` | 437 | 2/47 | 19.11 |
| its | `baea3dc6d19f` | 411 | 0/47 | 17.24 |
| color | `0de41bed8f35` | 300 | 0/57 | 25.94 |
| color | `3a96a62214e9` | 301 | 0/57 | 19.28 |
| color | `5cd6c9326666` | 306 | 1/57 | 24.35 |
| color | `aa0484d8a4ca` | 307 | 0/57 | 75.12 |
| color | `e3e4514a8532` | 302 | 0/57 | 24.52 |
| colorable | `f789caf0f70c` | 79 | 0/34 | 15.99 |
| colorable | `97ef640cddfc` | 80 | 0/34 | 21.26 |
| colorable | `f2ca4516308f` | 82 | 0/34 | 24.18 |
| colorable | `56c5db567780` | — | 8/34 | 31.42 |
| colorable | `cd3a121223a9` | 81 | 1/34 | 21.16 |
| colorama | `6f03975cc95a` | — | 0/30 | 38.78 |
| colorama | `43491734a473` | — | 0/30 | 16.15 |
| colorama | `406153f134db` | — | 2/30 | 28.41 |
| colorama | `c28b1843069c` | — | 0/30 | 16.77 |
| colorama | `8cf8f6d688d3` | — | 0/30 | 22.74 |
| termenv | `33b642cf2d29` | 218 | 1/30 | 34.16 |
| termenv | `0b2d28d367e5` | 221 | 0/30 | 24.48 |
| termenv | `db1394890273` | 226 | 1/30 | 38.61 |
| termenv | `a506e0134696` | 232 | 0/30 | 30.52 |
| termenv | `2eeba510a727` | — | 0/30 | 81.00 |

## Live re-verification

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
