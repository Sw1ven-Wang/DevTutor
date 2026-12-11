# DevTutor — 对话式项目学习助手

DevTutor 保留现有的 `careerforge` 命令、Python 导入路径和 `CAREERFORGE_*` 环境变量。

输入岗位要求和项目地址，DevTutor 会分析固定版本的源码，经独立审核后生成学习材料。你可以在「岗位与目标」中保存 JD、提取要求，再点「用这份岗位要求继续学习」；也可以直接在学习对话中导入 JD。确认计划后，点击「学习流程」查看当前模块、练习和阅读进度。

桌面端滚动到带引用的讲解时，右侧只读目录树会展开到对应文件，高亮引用行。可以浏览同一快照的其他文件，再点「返回讲解位置」。没有引用的讲解段落会提示「本段没有源码引用」。窄屏可点击行号打开源码面板。

## 本地流程验收

Codex 订阅模型完成了从 JD 导入到练习反馈的用户流程。[2026-11-20 验收记录](docs/本地流程验收_20261120.md)。

## 2026-11-18 架构问题验收

输入 `https://github.com/earendil-works/pi   我要学这个的架构`，真实模型验证完成项目导入、分析、独立审核、入库和架构概览讲解。最终 `task_satisfied=true`；6 个源码导航目标验证有效，页面引用点击实测通过。[验收摘要](docs/Pi原句闭环验收_20261118.md)。

修复包括单句架构问题的分面检索、原回答缺口传递、分析读取分页，以及架构快照漏采大型会话实现文件。入库与回答的完成状态分别核验，局部知识不会自动等同于完整回答。

## Linux / macOS 本地启动

在仓库根目录使用 Python 3.12 执行以下命令。首次初始化后，用同一个状态目录启动工作台即可。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
export CAREERFORGE_STATE_DIR="$HOME/.local/share/devtutor"
careerforge init --development
careerforge desk
```

在浏览器打开 <http://127.0.0.1:8001/>。如需模型讲解，先在启动服务的终端配置自己的 `OPENAI_BASE_URL`、`OPENAI_API_KEY` 和 `MODEL_NAME`。工作台与 API 共用一个本地端口。

## Windows 本地启动（Python 3.12）

在仓库根目录的 PowerShell 中执行：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[dev]'
$env:CAREERFORGE_STATE_DIR = Join-Path $PWD 'private\local-runtime'
.\.venv\Scripts\careerforge.exe init --development
```

在当前终端配置自己的 `OPENAI_BASE_URL`、`OPENAI_API_KEY` 环境变量，然后启动：

```powershell
.\run-web.ps1 Start -Model '你的模型名称'
.\run-web.ps1 Status
# 结束使用时：
.\run-web.ps1 Stop
```

打开 <http://127.0.0.1:8001/#chat>，在对话框输入项目 URL 和学习目标。模型调用会消耗所配置服务的额度，源码与模型服务需网络可用。服务仅监听本机回环地址。

`init` 仅用于首次初始化，不覆盖已有账号。本仓库包含源码和文档，不包含开发者的密钥、会话、知识库数据库或模型调用日志。首次启动的知识库为空，需通过对话导入项目。已有数据库请沿用自己的运行目录并遵循迁移说明，不要用旧快照覆盖运行库。

## 启动与安装为桌面应用

在已安装 DevTutor 的 Python 环境中，首次运行 `careerforge init --development` 初始化本机账号（已有账号请沿用初始化时的 `CAREERFORGE_STATE_DIR`）。

- **直接以独立桌面应用窗口启动**：运行 `careerforge app`（或 `careerforge desk --app`，Windows 可执行 `.\run-app.ps1 -Model '你的模型名称'`）。如已安装 `pip install -e '.[desktop]'`，将使用原生 WebView 窗口（WebView2 / WKWebView / WebKitGTK）；否则自动以 Edge/Chrome/Chromium 独立 `--app` 窗口打开，关闭窗口时自动回收本地服务。
- **创建系统应用菜单 / 桌面启动入口**：运行 `careerforge app --install-shortcut`。
- **浏览器安装为 PWA**：运行 `careerforge desk` 后在 Chrome 或 Edge 打开 <http://127.0.0.1:8001/>，点击底部状态栏的「安装为桌面应用」或浏览器安装选项，即可从系统应用菜单打开独立窗口。学习数据保存在本机服务中。

## 目录

- `src/careerforge/`：API、协调和教学工作流、检索、审核及知识发布。
- `src/careerforge/web/`：本地对话页面及源码侧栏。
- `tests/`：离线回归与合同测试。
- `coding-agent/`：受控编码工作器。
- `scripts/`、`alembic/`、`deploy/`：验证工具、数据库迁移及部署支持。
- `docs/`：设计和历史文档，历史报告仅代表对应版本。

## 验证范围

本轮相关回归：分页/预算/构建 98 项、架构快照 3 项、项目对话 14 项、缺口与覆盖 33 项、新增缺口绑定 2 项通过。较宽的 bounded evidence 测试仍有一个旧主题元数据用例失败，未宣称全量测试或生产验收通过。Pi 验收为架构入门概览，不等于全仓实现穷尽或运行过 Pi 项目。

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_desk_projects.py tests/test_gap_research_context.py tests/test_tutor_question_coverage.py -q
```

其他模型、项目和网络条件下的结果需另行验证。许可证见 [LICENSE](LICENSE)。

### Local CPU retrieval models

Install the optional extra and enable the pinned embedding and reranking models:

```bash
python -m pip install -e '.[local-models]'
export CAREERFORGE_LOCAL_RETRIEVAL_MODELS=1
```

DevTutor uses BGE-small-en-v1.5 for 384-dimensional embeddings and MiniLM-L-6-v2 for reranking. The first request can download the pinned model files into the user's cache. Later requests can use those files offline. The local setting applies to embedding and reranking roles, and the chat provider keeps its own configuration. See the [evaluation documentation](eval/README.md) for model revisions and reproducible commands.
