# ADR 0005 · LangGraph 与 Postgres Checkpointer

**状态**：采用，可显式启用

LangGraph 工作流在受支持的入口保留原生图状态，由独立的 Postgres checkpointer 持久化。任务租约、预算、业务副作用和回执仍由应用的持久运行层管理。

重试时复用已完成的回执，应用依据已提交状态恢复推进。该路径需要独立的 checkpoint 数据库与配置。已有任务仍按入队时固定的执行合同运行。
