# DevTutor

DevTutor is a code-change-aware source Q&A agent for engineering teams.\
It cites pinned source lines and rechecks affected knowledge after a merge.

**DevTutor 是一个代码变更感知的源码问答 Agent，用于团队新人上手与日常源码问答。**

你问「这个服务在哪里重试失败请求？」DevTutor 给出引用提交 A 的答案。PR 合并到提交 B 后，导入快照并发起刷新。DevTutor 定位受影响的知识和历史回答，只复核相关证据，在工作台并排展示变更前后的提交、源码行与复核状态。

## 架构

```mermaid
flowchart LR
    User["Desk / CLI"] --> API["FastAPI"]
    API --> Store[("PostgreSQL / pgvector")]
    API --> Outbox["Transactional outbox"]
    Outbox --> Dispatcher["Dispatcher"]
    Dispatcher --> Broker["Redis broker"]
    Broker --> Worker["Celery worker"]
    Worker --> Workflow["Durable workflows<br/>Legacy or LangGraph"]
    Workflow -. "LangGraph checkpoints" .-> Checkpoint[("Postgres checkpointer")]
    Workflow --> Retrieval["Bounded retrieval<br/>RRF / rerank"]
    Retrieval --> Draft["Draft answer"]
    Draft --> Checker["Independent per-citation checker"]
    Checker --> Store
    API --> Refresh["Code freshness<br/>Git diff and exact spans"]
    Refresh --> Outbox
    Refresh --> Checker
    Workflow -. "local development" .-> SQLite[("SQLite")]
```

## Headline results

<!-- evaluation tables -->
| Round-5 dataset | Retrieval N | Hybrid rerank R@5 / MRR | Hybrid p50 / p95 | Offline p50 / p95 | Corruptions detected | Reviewed citation error | Supported retained | Reviewed cited questions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fresh holdout | 50 | 49.50% / 0.5633 | 5.88 / 11.19 s | 4.44 / 8.27 s | 564/569 (99.12%) | 1/67 (1.49%) | 66/72 (91.67%) | 37 |
| V2 continuity | 116 | 58.19% / 0.5618 | 4.23 / 6.69 s | 2.46 / 4.72 s | 1226/1278 (95.93%) | 7/113 (6.19%) | 104/112 (92.86%) | 73 |

| Knowledge freshness | Affected precision / recall | Exact remaps | Review units avoided | Detector p50 / p95 | Live re-verification |
| --- | --- | --- | --- | --- | --- |
| 30 descendant commits | 38.64% / 100.00% | 230/232 | 1186/1230 (96.42%) | 22.00 / 60.66 ms | 39 units, USD 0.045316 |
<!-- evaluation tables -->

- [新仓库留出集](eval/results/2026-12-11-v5-holdout/summary.md)，50 个检索问题，其中 40 个进入实时引用审核。
- [V2 连续评估](eval/results/2026-12-11-v5-v2/summary.md)，116 个检索问题，其中 92 个进入实时引用审核。第 2 轮之后曾查看这个集合的实时输出，用途是比较迭代连续性。
- [源码刷新](eval/results/2026-12-11-freshness/summary.md)，六个仓库的 30 个后继提交，1,230 个问题与提交配对。耗时统计覆盖检测和映射。

## 工程要点

- **可恢复的任务执行。** 通过租约与持久化回执执行工作流，可显式启用 LangGraph 与 Postgres checkpoint。任务与 outbox 事件一起提交，重复投递可恢复。
- **受控的证据和调用预算。** 关键词、符号和向量候选通过 RRF 合并，可重排。生成与逐条引用审核分开，审核只接收已授权的源码证据。
- **按变化维护知识。** Git 差异、精确引文和符号身份用于迁移引用。受影响的发布通过依赖图传递状态，工作台显示新旧位置与复核结果。
- **可操作的验证。** 单独的沙箱负责受控代码执行，任务状态与 Prometheus 指标用于观测。CI 在两个 Python 版本上运行离线分片、检查数据库迁移和构建制品。

<details>
<summary>工作台截图（本地离线示例，使用测试数据）</summary>

![源码回答与只读引用面板](docs/images/answer-source.png)

![复核后的新旧源码与提交对照](docs/images/freshness.png)

</details>

## 快速开始

使用 Python 3.12 或 3.13。初始化一次后使用同一个状态目录。

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[local-models]'
export CAREERFORGE_STATE_DIR="$HOME/.local/share/devtutor"
export CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1
careerforge init --development
careerforge desk
```

打开 <http://127.0.0.1:8001/>。本地模型用于嵌入和重排，首次运行下载固定版本的权重。问答生成与语义审核需配置 `OPENAI_BASE_URL`、`OPENAI_API_KEY`、`MODEL_NAME`。

使用 Docker Compose 时，先按[部署文档](docs/deployment.md)配置 `.env` 并初始化数据库，再运行 `docker compose up -d api worker dispatcher`。部署文档也涵盖 Windows、LangGraph 与沙箱。

## 项目布局

| 路径 | 内容 |
| --- | --- |
| `src/careerforge/` | API、工作流、检索、审核、刷新与 Desk。数据契约与 ORM 按领域分包 |
| `tests/`、`scripts/` | 行为回归、离线验证、制品与 API 导出 |
| `eval/` | 固定数据集、复现命令与原始评估结果 |
| `deploy/`、`alembic/` | 容器、编码工作器、依赖约束与数据库迁移 |
| `docs/`、`.github/` | 架构、部署、ADR、历史档案与 CI |

## 测试

```bash
python -m pip install -c deploy/constraints/constraints-langgraph-python312-linux.txt '.[dev,production,workflows,local-models]' pytest-cov build
npm ci --prefix deploy/coding-agent --ignore-scripts --no-audit --no-fund
mkdir -p validation/local
results_dir=$(mktemp -d validation/local/offline.XXXXXX)
(
  set -e
  for shard in 1 2 3 4; do
    python scripts/run_tests.py --coverage --shard "$shard" 4 --workers 4 --timeout 7200 --output-dir "$results_dir/$shard"
  done
)
```

上面的依赖锁针对 Linux / Python 3.12。CI 也在 Python 3.13 上验证兼容性。离线运行排除真实基础设施、付费模型和 Docker 沙箱标记。评估复现与制品校验见[评估文档](docs/evaluation.md)及[部署文档](docs/deployment.md)。

## 已知边界

基准问题与引用标签由 AI 编写，固定锚点已通过校验，人工复核仍待完成。检索时延取自本地 SQLite。实时引用指标来自单一独立模型评分。源码刷新确认已有证据的变化，新版本仍按知识发布流程进入检索。

[MIT License](LICENSE)
