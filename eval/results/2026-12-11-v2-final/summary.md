# Public-source benchmark results

## Citations

Dataset SHA-256 `47be235fb58826dfea7d470a9fa78f32e271d46af7ebf55f4e51740de53aad45`

Split `test`, 116 questions.

| Corruption | TP | FP | FN | TN | Precision | Recall | False rejection |
| --- | --- | --- | --- | --- | --- | --- | --- |
| overall | 1226 | 0 | 52 | 213 | 1.0000 | 0.9593 | 0.0000 |
| wrong_file | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| shifted_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| out_of_range | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| absent_quote | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |
| unrelated_lines | 161 | 0 | 52 | 213 | 1.0000 | 0.7559 | 0.0000 |
| different_commit | 213 | 0 | 0 | 213 | 1.0000 | 1.0000 | 0.0000 |

| Stage | Citations | Errors | Citation error rate | Questions with citations |
| --- | --- | --- | --- | --- |
| before | 112 | 12 | 0.1071 | 83 |
| after | 85 | 11 | 0.1294 | 64 |

Live model `gpt-6.1-terra`. Two-question dry run recorded 13954 input and 841 output tokens.

Projected round cost including prior reserves was $2.537936. The configured hard reservation cap was $4.00.

The scored attempt recorded 394 paid test calls, 653893 input tokens (including 0 cached) and 47302 output tokens, priced at $0.890403. Graded questions 92, failed questions 0, direct LOCATE questions excluded 24.

The interrupted attempt has unreconciled usage. The resumed run reserved $1.670628 for it. That holdback is an estimate based on the dry run.
