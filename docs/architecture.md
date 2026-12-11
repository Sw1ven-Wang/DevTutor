# 架构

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

## 从快照到回答

1. API 受理请求，固定仓库、提交、调用权限和预算，并把任务及 outbox 事件一起写入数据库。
2. Dispatcher 把待处理事件交给队列。Worker 取得带代际的租约后执行工作流。显式启用 LangGraph 时，图状态由独立的 Postgres checkpointer 持久化。默认工作流保留原有执行引擎。
3. 检索合并关键词、符号和向量候选。在有配置时使用 reranker，再将证据装入固定预算。源码引用保存仓库、提交、路径、精确行区间和引文指纹。
4. 生成模型提出草稿。独立审核逐条对照引用源码，保留通过校验的原文片段。提交后的回答和调用回执可以重新读取。
5. 新快照触发 Git 差异和引用映射。未变的内容保留原有发布并显示新位置；受影响的发布挂起，依赖失效通过 outbox 传播。只有需要复核的内容进入审核流程。新版本的材料通过正常发布流程进入检索。

生产使用 PostgreSQL、pgvector、Redis 与 Celery。本地 Desk 使用回环服务、SQLite 和本地队列处理。工作流配置、部署和恢复入口见 [deployment.md](deployment.md)。

## 关键决策

- [生成与审核分离](adr/0001-citation-review.md)
- [固定证据预算与检索融合](adr/0002-bounded-retrieval.md)
- [基于 outbox 的选择性刷新](adr/0003-source-refresh.md)
- [固定版本的本地 CPU 检索模型](adr/0004-local-retrieval-models.md)
- [LangGraph 与 Postgres checkpoint](adr/0005-durable-workflows.md)

使用 `python scripts/export_openapi.py --output validation/local/openapi.json` 导出当前 API。

[历史 API 快照](history/openapi.json) · [数据契约和 ORM 模块路径](history/module-layout.md) · [历史记录](history/)
