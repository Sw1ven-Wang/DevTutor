# 部署

## 本地 Desk

使用 Python 3.12 或 3.13，在仓库根目录创建虚拟环境。Desk 监听本机回环地址。

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[local-models]'
export CAREERFORGE_STATE_DIR="$HOME/.local/share/devtutor"
export CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1
careerforge init --development
careerforge desk
```

打开 <http://127.0.0.1:8001/>。首次初始化会在状态目录保存 SQLite 数据库和本机客户端凭证。已有账号沿用既有状态目录。用 `careerforge app` 可以启动独立窗口，原生 WebView 需要可选依赖 `.[desktop]`。Windows 启动脚本位于 [deploy/windows](../deploy/windows/)。

本地 CPU 模型处理向量检索与重排，首次下载后可使用缓存。模型讲解需单独配置 `OPENAI_BASE_URL`、`OPENAI_API_KEY`、`MODEL_NAME`。将密钥和运行数据保存在源码目录之外。

## Docker Compose

先将 [配置示例](../.env.example) 复制为 `.env`，设置独立的 PostgreSQL 密码和所用模型配置。

```bash
docker compose build api
docker compose up -d postgres broker cache
docker compose run --rm initialize
docker compose up -d api worker dispatcher
```

`migrate` 负责应用 Alembic 迁移，`initialize` 建立客户端和管理员，后续启动沿用原有数据卷。API 通过 <http://127.0.0.1:8000/health/ready> 报告就绪状态。API、worker 和 dispatcher 使用同一套状态与授权规则。

## 刷新已发布的知识

在 API 中导入同一仓库的新旧提交后，使用已有的管理凭证发起刷新。提供已有授权额度可启动受影响证据的语义复核。

```bash
careerforge knowledge refresh --repository owner/repository --from "$COMMIT_A" --to "$COMMIT_B" --funding "$FUNDING_ID"
careerforge knowledge freshness "$REFRESH_ID"
```

Desk 在受影响的历史回答中显示复核状态和新旧源码。API 路径和评估方法见[源码刷新说明](../eval/README.md#knowledge-freshness)。

## LangGraph 与沙箱

启用 LangGraph 的 Python 环境需要 `.[production,workflows]`。配置 `CAREERFORGE_WORKFLOW_ENGINE=langgraph` 与独立的 `CAREERFORGE_GRAPH_CHECKPOINT_URL`。使用 [checkpoint 初始化工具](../scripts/setup_graph_checkpointer.py) 创建所需表。迁移已运行的工作流前，保留原有检查点和数据库。

沙箱执行由单独的受限工作器处理。先构建 [沙箱镜像](../deploy/Dockerfile.sandbox)，再按项目授权启用；业务 API 所用 Compose 配置不需要挂载 Docker socket。生产和沙箱的验证命令及适用范围见 [归档部署手册](history/DEPLOYMENT.md) 与 [验证记录](history/VALIDATION.md)。

## 验证构建

```bash
python scripts/verify_integrity.py
python -m build
python scripts/verify_wheel.py
```

制品检查使用独立安装目录，验证 wheel 能启动 CLI 并初始化空 SQLite 数据库。
