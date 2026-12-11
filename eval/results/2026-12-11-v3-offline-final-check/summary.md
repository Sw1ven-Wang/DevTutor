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

Live citation evaluation skipped. Budgeted live mode was not requested.
