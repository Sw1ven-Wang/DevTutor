# Round 7 verification

## Changes

- `dd3ef83` moves 34 flat contract modules and the core contract exports into a 32-module package. The four conversation-action versions share one module. It moves seven ORM domain modules and the core ORM exports into an eight-module package. The [complete import map](module-layout.md) records the new paths.
- `226b0be` archives 33 tracked acceptance files and 13 historical probes. It relocates release bookkeeping and old technical documents under this history tree, and moves Node, Windows, and locked-dependency assets under `deploy/`. The checked-in `MANIFEST.in` supplies the source distribution with the fixtures needed to collect tests. CI and Docker use the new paths.
- `4c60627` adds a Chinese product README with an English opening, the commit-A-to-B scenario, the shared architecture diagram, verbatim evaluation figures, a quick start, testing instructions, and the known evaluation limits. It adds five ADRs and two local Desk captures using offline fixture data.
- `016815c` documents the refresh trigger and status command, and shows how to export the current schema.
- `4b80c2b` uses the four CI partitions and per-shard evidence paths in the local testing guide.
- `2e6775e` updates the continuity regression expectation to honor the frozen replay identity for the package move while still proving that helper edits produce a new identity. The assertion previously equated the stored identity with raw source bytes.
- `ac46978` corrects an assertion reproduced on `a4d6e9b`. When only the draft conditions are forged, the citation checker may still keep the supported source text and its original publication conditions. The test verifies the recovered citation, independent review, and exact source conditions.
- `38e97a4` installs the existing local-model extra in offline CI. The Python 3.13 type check exposed the missing imports in a base environment, and adding the extra also exercises the local provider fixture in the final shard.

The layout migration retains wire identifiers and ORM identities. Before and after OpenAPI exports were byte-identical (SHA-256 `bddb4037eb18a65c441363de8bf8058188d0a8f9d1f3805b832e9c03ccefe4ae`). A baseline comparison covered 35 exported implementation/version values. The exact-digest carry-forward preserves the known layout-only changes, while later implementation edits still generate new identities. Alembic, archived release artifact bytes, and the frozen `eval/` tree were compared against `a4d6e9b`.

The Desk screenshots came from the running local application. The evidence view shows a checked fixture citation at commit A. The second view shows the actual refresh projection and differing code at B. A browser-local CJK fallback font filled missing glyphs in the capture environment.

## Verification

| Python | Shard | Passed | Failed | Skipped | Errors |
| --- | --- | ---: | ---: | ---: | ---: |
| 3.12.16 | 1 | 1052 | 0 | 0 | 0 |
| 3.12.16 | 2 | 1052 | 0 | 0 | 0 |
| 3.12.16 | 3 | 1051 | 0 | 1 | 0 |
| 3.12.16 | 4 | 1050 | 0 | 1 | 0 |
| 3.13.18 | 1 | 1052 | 0 | 0 | 0 |
| 3.13.18 | 2 | 1052 | 0 | 0 | 0 |
| 3.13.18 | 3 | 1051 | 0 | 1 | 0 |
| 3.13.18 | 4 | 1050 | 0 | 1 | 0 |

- Python 3.12.16 selected 4207 tests across the four shards, with 4205 passed, 0 failed, 2 skipped, and 0 errors. The CI markers deselected 76 tests.
- Python 3.13.18 selected 4207 tests across the four shards, with 4205 passed, 0 failed, 2 skipped, and 0 errors. The CI markers deselected 76 tests.
- 2 runtime skip(s) across both Python lanes — An explicit legacy source checkout and compatibility harness are required.
- 2 runtime skip(s) across both Python lanes — Explicit legacy source and completion compatibility harness are required.

The two local CI lanes used the four shard partitions, two xdist workers per shard, coverage, and CI's `not production and not live and not sandbox` marker expression. Shards 1 and 2 used Git archives of `226b0be`. Shards 3 and 4 used `ac46978` with both updated regression expectations, except the final shard on each Python version used `38e97a4` and the local-model extra. Every shard used identical product source. Shard 3 was rerun after the earlier attempts exposed the continuity and condition-drift assertions. The local-provider fixture ran with the added extra. The initial Python 3.12 fourth shard reported 1,049 passes, one skip and one failure. A tutor budget case encountered SQLite contention when the heartbeat attempted `BEGIN IMMEDIATE` ([db.py](../../src/careerforge/db.py#L130), [lease_heartbeat.py](../../src/careerforge/lease_heartbeat.py#L44)). The case passed independently on both the baseline and current source. The entire shard was rerun with the other Python lane finished. All runner summaries reported complete evidence and matching source manifests.

```bash
for shard in 1 2 3 4; do
  python scripts/run_tests.py --coverage --shard "$shard" 4 --workers 2 --timeout 7200 --output-dir "validation/local/round7/$shard"
done
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -p pytest_asyncio.plugin -q scripts/tests
python -m ruff check src scripts tests alembic deploy
python -m ruff format --check src scripts tests alembic deploy
python -m mypy src/careerforge
node --check src/careerforge/web/app.js
node --check deploy/coding-agent/runner.mjs
python scripts/verify_integrity.py
python -m build
python scripts/verify_wheel.py
python scripts/export_openapi.py --output validation/local/openapi.json
```

- CI helper tests passed on both Python versions, with 34 passes each. Both source distributions collected 4,283 test cases, and both wheels installed, started the CLI, and initialized a new SQLite database with 102 tables and 66 seed topics.
- Ruff lint passed. Ruff format checked 545 files. Mypy checked 218 source files with no errors. Both Node syntax checks and the dependency audit passed. Compose accepted the example configuration. Repository integrity reported zero mismatches.
- The targeted contract, replay, and migration check passed all 15 selected tests. The continuity follow-up passed three focused tests and the citation guard follow-up passed all six cases. The current OpenAPI export matched the pre-move export, and the local links and Mermaid diagram were checked.
- The Docker CI job and tests marked for live providers were outside this offline run. The module split for `services/build.py` and `services/knowledge.py` was deferred because those services share transaction and publication-authority helpers, and durable replay binds source implementations.

The owner can complete human label review using the [fixed reviewer sample](../../eval/review/human-review-sample.md), then decide whether to merge and push the branch.
