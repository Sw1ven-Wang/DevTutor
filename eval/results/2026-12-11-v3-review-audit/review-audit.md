# Recorded round-2 review audit

Citation occurrences match within each question by pinned locator and quote hash. Exact claims match first. The classifications use the archived independent grader and preserve unresolved references. The JSON contains the exact claims, quotes and reconstructed advisories.

| Disposition | Before judgment | After judgment | Count |
| --- | --- | --- | --- |
| removed | correct | missing | 23 |
| removed | error | missing | 4 |
| rewritten | correct | correct | 22 |
| rewritten | correct | error | 9 |
| rewritten | error | correct | 6 |
| rewritten | error | error | 1 |
| unchanged | correct | correct | 46 |
| unchanged | error | error | 1 |

| Question | Disposition | Lines | Before grade | After grade |
| --- | --- | --- | --- | --- |
| hooks-11 | removed | src/pyproject_hooks/_in_process/_in_process.py:81-96 | supported | — |
| hooks-15 | removed | src/pyproject_hooks/_impl.py:401-416 | supported | — |
| hooks-17 | rewritten | src/pyproject_hooks/_in_process/_in_process.py:177-192 | supported | unsupported_by_cited_lines |
| hooks-17 | rewritten | src/pyproject_hooks/_in_process/_in_process.py:49-63 | supported | unsupported_by_cited_lines |
| hooks-17 | rewritten | src/pyproject_hooks/_impl.py:49-64 | supported | unsupported_by_cited_lines |
| hooks-17 | removed | src/pyproject_hooks/__init__.py:17-31 | supported | — |
| hooks-18 | rewritten | src/pyproject_hooks/_in_process/_in_process.py:65-80 | unsupported_by_cited_lines | unsupported_by_cited_lines |
| hooks-20 | removed | src/pyproject_hooks/_impl.py:33-48 | supported | — |
| its-08 | removed | src/itsdangerous/timed.py:193-207 | supported | — |
| its-10 | removed | src/itsdangerous/serializer.py:33-47 | supported | — |
| its-13 | removed | src/itsdangerous/url_safe.py:1-16 | supported | — |
| its-14 | rewritten | src/itsdangerous/serializer.py:33-47 | supported | unsupported_by_cited_lines |
| its-15 | removed | src/itsdangerous/serializer.py:321-335 | supported | — |
| its-17 | removed | src/itsdangerous/url_safe.py:1-16 | supported | — |
| color-17 | unchanged | doc.go:49-64 | unsupported_by_cited_lines | unsupported_by_cited_lines |
| color-20 | removed | color.go:449-464 | supported | — |
| its+color-01 | removed | src/itsdangerous/encoding.py:17-32 | supported | — |
| hooks+color-01 | removed | src/pyproject_hooks/_in_process/_in_process.py:1-16 | supported | — |
| v2-c-07 | removed | src/pyproject_hooks/_in_process/_in_process.py:161-176 | supported | — |
| v2-c-09 | removed | src/pyproject_hooks/_impl.py:145-159 | supported | — |
| v2-a-03 | removed | src/itsdangerous/exc.py:97-106 | unsupported_by_cited_lines | — |
| v2-a-05 | removed | src/itsdangerous/__init__.py:17-17 | unsupported_by_cited_lines | — |
| v2-a-06 | removed | src/pyproject_hooks/_impl.py:401-416 | supported | — |
| v2-a-11 | removed | color.go:257-271 | supported | — |
| v2-a-12 | removed | color_test.go:97-111 | unsupported_by_cited_lines | — |
| v2-f-07 | rewritten | src/pyproject_hooks/_in_process/_in_process.py:145-160 | supported | unsupported_by_cited_lines |
| v2-f-08 | removed | src/pyproject_hooks/_in_process/_in_process.py:321-334 | supported | — |
| v2-f-11 | removed | color.go:433-447 | supported | — |
| v2-f-13 | rewritten | color.go:353-368 | supported | unsupported_by_cited_lines |
| v2-f-13 | rewritten | color.go:337-352 | supported | unsupported_by_cited_lines |
| v2-f-13 | removed | color_test.go:561-576 | supported | — |
| v2-f-14 | removed | color_test.go:657-664 | supported | — |
| v2-x-03 | rewritten | color.go:225-240 | supported | unsupported_by_cited_lines |
| v2-x-03 | removed | color.go:209-223 | supported | — |
| v2-x-05 | removed | doc.go:1-16 | unsupported_by_cited_lines | — |
| v2-x-08 | rewritten | _example/title/main.go:1-15 | supported | unsupported_by_cited_lines |
| v2-x-10 | removed | color.go:449-464 | supported | — |
| v2-x-19 | removed | src/itsdangerous/serializer.py:321-335 | supported | — |
