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
    Worker --> Workflow["Durable workflows"]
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

## 评估结果

### 留出集 v3（6 个新仓库，150 题，先冻结后测试）

| 指标 | 基线 | 候选版 | 变化及 95% 区间或说明 |
| --- | --- | --- | --- |
| 混合重排 Recall@5 | 56.07% | 67.65% | +11.58 [6.11, 17.13] |
| 混合重排 MRR | 0.6683 | 0.7889 | +0.1206 [0.0578, 0.1844] |
| 意译问题 Recall@5（60 题） | 45.85% | 55.98% | +10.14 [1.19, 19.00] |
| 指名问题 Recall@5（90 题） | 62.88% | 75.42% | +12.54 [5.83, 19.64] |
| 比较项目 Recall@5（30 题） | 33.90% | 40.57% | +6.67 [-0.77, 13.65] |
| 源码定位 Recall@5（30 题） | 70.00% | 93.33% | +23.33 [10.00, 40.00] |
| 混合重排 p50（秒） | 7.586 | 0.645 | -6.941 [-8.866, -6.151] |
| 混合重排 p95（秒） | 23.047 | 1.319 | -21.728 [-22.353, -19.162] |
| 离线错误引用检测（限定范围复核） | 2371/2450 (96.78%) | 2371/2450 (96.78%) | 两版均无法导入完整 Go TOML 后继快照。复核使用该提交的六个引用文件 |
| 实时审核后引用错误（仅候选版） | — | 2/153 (1.31%) | 120/120 题已评分，95% 区间 [0.00%, 3.40%] |
| 实时正确引用保留（仅候选版） | — | 147/159 (92.45%) | 120/120 题已评分，95% 区间 [88.27%, 96.23%] |
| 实时审核后有引用的题（仅候选版） | — | 93/120 (77.50%) | 120/120 题已评分，95% 区间 [70.00%, 85.00%] |
| 源码刷新 · 按文件失效（精确率 / 召回率 / 节省复核量） | 6.96% / 100.00% / 25.78% | 6.96% / 100.00% / 25.78% | 60 个后继提交，1,800 组 |
| 源码刷新 · 按行号重叠（精确率 / 召回率 / 节省复核量） | 21.33% / 100.00% / 75.78% | 21.33% / 100.00% / 75.78% | 60 个后继提交，1,800 组 |
| 源码刷新 · DevTutor 内容感知（精确率 / 召回率 / 节省复核量） | 21.33% / 100.00% / 75.78% | 21.33% / 100.00% / 75.78% | 60 个后继提交，1,800 组 |

Recall@5 变化以百分点计，延迟变化以秒计。表中延迟来自正式配对运行。报告记录了一次反向顺序复测及逐题退化。

TOML 仓库对的 Recall@5 从 31.26% 降至 30.10%，变化的配对 95% 区间为 −15.00 至 +11.00 个百分点。

实时引用评估仅运行候选版，选取 120/120 题。含开发校准的付费模型支出为 USD 1.433963。本留出集 v3 自本次发布后转为开发数据。

[第 9 轮留出集报告](eval/results/2026-12-12-r9-holdout-v3/summary.md)。

### 早期轮次 · 留出集 v2（6 个新仓库，150 题，先冻结后测试）

| 指标 | 基线 | 候选版 | 变化及 95% 区间或说明 |
| --- | --- | --- | --- |
| 混合重排 Recall@5 | 39.78% | 44.49% | +4.71 [1.06, 8.45] 个百分点 |
| 混合重排 MRR | 0.4428 | 0.5061 | +0.0633 [0.0278, 0.1011] |
| 比较项目 Recall@5（30 题） | 9.71% | 16.27% | +6.56 [1.94, 12.39] 个百分点 |
| 混合重排 p50（秒） | 9.013 | 6.807 | -2.206 [-2.736, -1.857] 秒 |
| 混合重排 p95（秒） | 22.451 | 18.572 | -3.879 [-4.236, -2.306] 秒 |
| 离线产品链路 p50（秒） | 3.877 | 3.172 | -0.705 [-1.160, -0.630] 秒 |
| 离线产品链路 p95（秒） | 11.035 | 8.583 | -2.452 [-2.625, -2.264] 秒 |
| 离线错误引用检测 | 2439/2537 (96.14%) | 2439/2537 (96.14%) | 按固定污染用例计 |
| 实时审核后引用错误（仅候选版） | 仅候选版 | 按协调决定跳过 | 0/120 题评分 |
| 实时正确引用保留（仅候选版） | 仅候选版 | 按协调决定跳过 | 0/120 题评分 |
| 实时审核后有引用的题（仅候选版） | 仅候选版 | 按协调决定跳过 | 0/120 题评分 |
| 源码刷新 · 按文件失效（精确率 / 召回率 / 节省复核量） | 22.76% / 100.00% / 16.28% | 22.76% / 100.00% / 16.28% | 按仓库剔除分析见报告 |
| 源码刷新 · 按行号重叠（精确率 / 召回率 / 节省复核量） | 100.00% / 100.00% / 80.94% | 100.00% / 100.00% / 80.94% | 按仓库剔除分析见报告 |
| 源码刷新 · DevTutor 内容感知（精确率 / 召回率 / 节省复核量） | 97.17% / 100.00% / 80.39% | 100.00% / 100.00% / 80.94% | 按仓库剔除分析见报告 |

延迟来自单次正式配对运行。按协调决定，后续计时重复和实时引用评估均已跳过。

源码刷新覆盖 60 个后继提交和 1,800 组，内容感知误报由 10 降至 0，p95 由 70.99 升至 77.98 毫秒。付费模型支出 USD 0.00。

混合重排有 5 题的 Recall@5 下降，6 题的 MRR 下降。发布前已查阅逐题结果用于失败分析。本留出集 v2 自本次发布后转为开发数据。

[第 8 轮留出集报告](eval/results/2026-12-11-r8-holdout-v2/summary.md)。

### 早期轮次 · 迭代效果（V2 测试集，116 题）

| 指标 | 基线[^v2-baseline] | 最终[^v2-final] |
| --- | ---: | ---: |
| 混合检索 Recall@5 | 32.47% | 58.19% |
| MRR | 0.2874 | 0.5618 |
| 完整链路 p50/p95 延迟 | 10.55 / 24.27 秒 | 2.46 / 4.72 秒 |
| 离线错误引用拦截率 | 1065/1278 | 1226/1278 |

检索指标采用混合重排（`hybrid_rerank`），延迟采用离线产品链路（`product_offline`），拦截率按离线校验标记的错误用例计。

[^v2-baseline]: [V2 基线运行](eval/results/2026-12-11-v2-baseline/summary.md)。
[^v2-final]: [第 5 轮 V2 运行](eval/results/2026-12-11-v5-v2/summary.md)。

### 早期轮次 · 新仓库留出集（先冻结后测试，50 题）

| 指标 | 结果 |
| --- | ---: |
| 混合检索 Recall@5 / MRR | 49.50% / 0.5633 |
| 审核后引用错误 | 1/67 |
| 正确引用保留 | 66/72 |
| 审核后有引用的题 | 37/40 |

### 早期轮次 · 代码变更感知（30 个真实后续提交，1230 组）

| 策略 | 精确率 | 召回率 | 需复核比例 |
| --- | ---: | ---: | ---: |
| 按文件失效 | 3.09% | 100.00% | 550/1230 |
| 按行号重叠 | 41.46% | 100.00% | 41/1230 |
| DevTutor 内容感知 | 38.64% | 100.00% | 44/1230 |

内容感知策略无需调用模型即可定位移动后的引文并逐字节验证（精确重映射 230/232）。复核实测约 USD 0.045，全量重建的等效复核估算约 USD 1.34。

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

为兼容现有用法，Python 包和 CLI 命令仍名为 `careerforge`。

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
