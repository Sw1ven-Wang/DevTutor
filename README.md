# DevTutor — 证据驱动的多 Agent 源码研究与交互式学习工作台

DevTutor（包名与 CLI 命令保留 `careerforge`）是一个面向源码级技术研究与岗位能力提升的多 Agent 系统。输入岗位 JD、学习目标或 GitHub 仓库地址后，系统会在固定 Commit 的源码快照上完成受预算约束的递进式取证分析、独立角色交叉复核、版本化知识入库、模块化学习计划生成，以及带**行级源码联动高亮**的对话式教学与练习反馈。

---

## 核心设计目标

在仓库级代码理解与长周期学习引导场景中，单纯依赖“向量切片 + 单体 Prompt”通常会遇到三类工程问题：

1. **源码幻觉与伪造引用**：模型容易凭记忆编造不存在的文件路径、函数签名或错位行号，且自我检查（Self-Check）往往沿用同一批有偏上下文。
2. **长链路状态脆弱与重复计费**：从项目调研、源码构建、计划确认到多轮练习横跨十余个异步阶段，进程中断或人工审批暂停后极易出现状态漂移与外部模型重复扣费。
3. **单一检索通道失衡**：精确符号定位（Locate）、架构脉络梳理（Architecture）、跨项目对比（Compare）与事实核验（Verify）对 AST 结构、词法全文和语义向量的依赖截然不同。

DevTutor 将 **模型推理决策** 与 **确定性 Runtime 账本** 解耦，通过独立取证审核、引用消歧自愈与任务感知混合检索构建可追溯的源码学习闭环。

---

## 系统架构

```mermaid
flowchart TD
    UI["本地双栏工作台 (Web / PWA / 原生桌面 WebView / CLI)"] --> API["FastAPI & 会话事件流 (SSE / Action Receipts)"]
    API --> LG["LangGraph 持久化编排层 (Reference-Only State + Interrupt / Resume)"]
    LG <--> RT["确定性 Runtime 账本 (AgentRun / Lease Fencing / ModelReceipt / Outbox)"]

    RT --> RES["递进式调研树 (Research Tree: Planner 6 通道拆解 / Reflector 共享配额扩展)"]
    RES --> INV["受限源码取证 (Bounded Investigation: 固定 Commit · 7 类只读快照工具)"]
    INV --> ANA["Analysis Agent (提取 Claim / FactAtom / EvidenceRef)"]
    ANA --> REV["Independent Reviewer (物理隔离读取包 · 独立核验正反证据)"]
    REV --> QC["引用预检与单次消歧 (逐字符唯一匹配 + JSON Pointer Patch)"]
    QC --> PUB["版本化知识发布 (Publication & 依赖闭包校验)"]

    PUB --> IDX["多模态索引构建"]
    IDX --> AST["Python AST & Tree-sitter 符号表 (Go / TS / TSX / JS)"]
    IDX --> FTS["PostgreSQL FTS / SQLite 词法索引"]
    IDX --> VEC["pgvector 语义向量 & Topic 关联图谱"]

    AST & FTS & VEC --> RET["任务感知混合检索 (按意图路由 + RRF 融合 + 12KB 确定性证据预算)"]
    RET --> TUTOR["个性化 Planner & Tutor (双栏行级源码导航 / Rubric 练习评估 / 缺口定向补证)"]
    RT --> SBX["隔离执行与评测 (JSONL 禁网编码网关 / Docker 硬隔离沙箱 / R3 双臂回放评测)"]
```

---

## 核心工程特性

### 1. 引用式 LangGraph 持久化编排与确定性 Runtime
- **双层状态一致性**：工作流编排层基于 `LangGraph`（`StateGraph` + `interrupt` / `Command(resume)` + PostgreSQL Checkpointer）管理知识构建、会话推进、练习反馈与策略演化等长周期图结构；**Checkpoint 仅保存轻量业务引用与版本指纹**，不在检查点中复制源码正文、Prompt 或权限快照。
- **租约栅栏与幂等账本**：底层 `AgentRun` 执行账本通过 `epoch / worker` 租约心跳（Lease Fencing）、`StageArtifact` 输入哈希校验、Durable Outbox（对接 Celery Worker）及 `ModelReceipt` 调用回执，确保崩溃窗口或暂停恢复后不发生越权提交与模型重复计费。

### 2. 递进式调研树、双 Agent 隔离取证与零幻觉源码引用
- **受配额约束的递进式调研树（Persistent Research Tree）**：针对技术主题或岗位 JD 能力项，通过 `Planner` 将目标拆解为面向 GitHub 仓库、代码、文档、Issue/PR 的多通道查询，并由 `Reflector` 在固定节点数（`max_nodes`）、树深（`max_depth`）与共享调用预算内动态扩展 `ResearchNode`，覆盖架构职责、调用流与设计权衡等 7 类调研维度，杜绝把项目 README 宣传直接当作源码事实。
- **受预算约束的源码探索（Bounded Investigation）**：仅对固定 Commit 的只读快照暴露 `list_tree`、`find_symbol`、`search_text`、`read_span`、`references_of`、`find_tests`、`finish_investigation` 7 类工具，严格约束探索轮次（`max_rounds`）、工具预算（`max_tools`）与整行分页窗口（单页 `70` 行 / `2,600` 字符及自动续页）。
- **分析与审核上下文隔离**：`Analysis Agent` 产出候选命题（`Claim`）、原子事实（`FactAtom`）及支持/反证引用；`Independent Reviewer` **严禁借用分析阶段的读取记录**，必须建立独立读取包（`independent_bundle`）交叉核验通过后才允许 `Publication` 发布。
- **逐字符唯一引用与消歧修正**：所有源码引用在入库前执行包含重叠匹配在内的逐字符连续唯一性校验；当遇到同名方法或重复代码段导致位置歧义时，触发最多 1 次基于 JSON Pointer 掩码的最小上下文消歧修正（`quote_correction`），保障前端源码树跳转行号精确无误。

### 3. 任务感知多路混合检索（Task-Aware Hybrid Code RAG）
- **多通道按需组合**：`RetrievalService` 根据 `LOCATE`（代码定位）、`VERIFY`（事实核验）、`ARCHITECTURE`（架构解析）、`COMPARE`（跨仓对比）、`PRACTICE`（练习引导）等任务类型动态选择检索计划：
  - **结构层**：Python 原生 `ast` 与 `Tree-sitter`（支持 Go、TypeScript、TSX、JavaScript）提取精确符号与起止行号；
  - **词法与语义层**：PostgreSQL FTS 全文检索、`pgvector` 向量相似度召回与 `Topic` 技术主题关系扩展；
  - **融合与预算裁剪**：采用 RRF（Reciprocal Rank Fusion）融合多路排序与可选 Rerank，并在固定 `12,000` UTF-8 字节证据预算内做确定性事实集裁剪。在 `VERIFY` 模式下严格阻断未审核原始代码顶替已审事实；当现有已审证据不足以覆盖用户问题时，冻结具体缺口并触发有界补证流程（Bounded Evidence Retry）。

### 4. 双栏联动本地学习工作台与持续适应教学
- **阅读与讲解同步导航**：桌面端滚动至带引用的讲解段落时，右侧只读源码目录树自动展开对应文件并高亮精确引用行；支持自由浏览同一 Commit 快照下的其他文件并一键「返回讲解位置」，无源码依据的段落显式标注提示。
- **目标驱动的个性化闭环**：支持导入岗位 JD 提取能力要求，结合学习者画像生成版本化模块学习计划；在对话教学、代码练习与 Rubric 评估过程中持续追踪掌握进度，支持动态调整讲解粒度与修订后续计划。
- **多形态本地交付**：支持浏览器本地访问、一键安装为 PWA 应用，或通过 `careerforge app` 启动原生 WebView 独立桌面窗口（WebView2 / WKWebView / WebKitGTK，关闭窗口自动回收本地服务）。

### 5. 受控隔离沙箱与双臂防污染回放评测
- **安全边界隔离**：编码辅助运行器（`coding-agent/runner.mjs`）在子进程内禁用外部网络请求与密钥访问，所有模型推理与工具调用通过 JSONL RPC 穿过 Python `ModelGateway` 统一鉴权与计量；代码执行沙箱强制校验 Linux Docker 不可变镜像 `sha256` 摘要及 `seccomp / Memory / PID / CPU` 隔离能力，拒绝降级为宿主机 Shell 执行。
- **R3 检索与演化回放门禁**：内置双臂对照回放评测（`r3-retrieval` 与 `evolution_replay`），按运行与实验臂隔离缓存分区防止预热穿透，联合度量 `FactAtom` 准确率、正反证据边召回率与发布版本一致性，设置零退化门禁（Zero-Regression Gate）。

---

## 快速开始

### 1. Linux / macOS 本地启动（Python 3.12+）

在仓库根目录创建虚拟环境并初始化本地工作区状态目录：

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[workflows,dev]'

export CAREERFORGE_STATE_DIR="$HOME/.local/share/devtutor"
careerforge init --development
```

配置兼容 OpenAI 协议的模型环境变量后启动本地工作台：

```sh
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_API_KEY="your_api_key"
export MODEL_NAME="your_model_name"

careerforge desk
```

在浏览器打开 <http://127.0.0.1:8001/> 即可使用（工作台与本地 API 默认仅监听本机回环地址）。

### 2. Windows 本地启动（PowerShell + Python 3.12）

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[workflows,dev]'
$env:CAREERFORGE_STATE_DIR = Join-Path $PWD 'private\local-runtime'
.\.venv\Scripts\careerforge.exe init --development
```

在当前终端配置 `OPENAI_BASE_URL` 与 `OPENAI_API_KEY` 后，可通过内置脚本管理后台工作台进程：

```powershell
.\run-web.ps1 Start -Model '你的模型名称'
.\run-web.ps1 Status
# 结束使用时停止服务：
.\run-web.ps1 Stop
```

打开 <http://127.0.0.1:8001/#chat>，即可在对话中粘贴岗位 JD 或输入 GitHub 项目地址与学习目标（例如：`https://github.com/earendil-works/pi 我要学这个项目的架构`）。

> **提示**：`init` 仅用于首次初始化本地工作区，不会覆盖已有账号。本仓库仅包含源码与文档，不包含任何密钥、私人会话或预置运行数据库；首次启动后知识库为空，按需通过对话导入目标仓库即可。

### 3. 以独立桌面应用启动

- **桌面窗口模式**：执行 `careerforge app`（Windows 下可执行 `.\run-app.ps1 -Model '你的模型名称'`）。若已安装 `pip install -e '.[desktop]'` 将优先使用系统原生 WebView 窗口，否则自动拉起 Chromium / Edge 独立 `--app` 窗口并在关闭时自动回收服务。
- **创建系统桌面快捷入口**：运行 `careerforge app --install-shortcut`。
- **安装为 PWA**：运行 `careerforge desk` 后在浏览器底部状态栏点击「安装为桌面应用」。

### 4. 生产组件与容器化编排（可选）

如需启用完整的 PostgreSQL + `pgvector`、Redis 分离缓存/队列、Celery 异步 Worker、Tree-sitter 多语言解析与 OpenTelemetry 导出支持：

```sh
python -m pip install -e '.[workflows,production,desktop,dev]'
docker compose -f compose.yaml up -d
```

---

## 目录结构

```text
DevTutor/
├── src/careerforge/
│   ├── workflows/          # LangGraph 持久化状态机（知识构建、会话控制、教学、评估、演化回放）
│   ├── services/           # 核心领域服务（受限取证、独立审核、引用消歧、多路混合检索、Runtime 账本等）
│   ├── adapters/           # 模型网关、GitHub 只读快照连接器、Redis/内存缓存、Docker 隔离沙箱
│   ├── routes/             # FastAPI 路由与 SSE 事件流接口
│   ├── cli/                # Typer 命令行工具集（init / desk / app / build / replay 等）
│   ├── web/                # 本地双栏交互前端与源码树行级高亮视图
│   ├── models*.py          # SQLAlchemy 2.0 领域账本、知识单元、会话与权限数据模型
│   └── contracts*.py       # Pydantic v2 版本化输入输出契约与边界校验
├── coding-agent/           # 基于 JSONL RPC 的禁网受控编码子进程运行器
├── alembic/                # 数据库 Schema 版本迁移脚本
├── deploy/                 # 容器与服务部署配置
├── scripts/                # 离线演示与辅助验证脚本
├── docs/                   # 架构设计、状态机迁移边界与阶段性验收文档
└── tests/                  # 223 个测试模块（1,960+ 用例），覆盖离线回归、契约一致性、崩溃恢复与安全边界校验
```

---

## 测试与质量验证

项目包含覆盖 Runtime 租约恢复、引用唯一性与消歧、任务感知检索、权限与隐私隔离以及工作流状态机的离线回归与契约测试集：

```sh
# 运行核心对话、缺口补证与问题覆盖回归测试
pytest tests/test_desk_projects.py tests/test_gap_research_context.py tests/test_tutor_question_coverage.py -q

# 运行引用消歧与检索回放评测契约测试
pytest tests/test_r3_retrieval_evaluation_v166.py tests/test_verified_quote_projection_v165.py -q

# 代码风格与静态类型检查
ruff check src tests
mypy src
```

> 标记为 `production`（依赖真实 PostgreSQL / `pgvector` / Redis / Celery）、`sandbox`（依赖 Linux Docker 守护进程）与 `live`（依赖真实模型服务额度）的集成测试默认按 pytest marker 隔离执行。

---

## 许可证

本项目基于 [MIT License](LICENSE) 开源。
