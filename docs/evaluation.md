# 评估

可复现的数据集、命令、原始记录和结果见 [eval/README.md](../eval/README.md)。

- [第 5 轮比较](../eval/results/2026-12-11-v5-final/summary.md)并列展示新仓库留出集与 v2 连续监测。v2 的实时引用指标自第 2 轮之后曾用于开发。
- [源码刷新评估](../eval/results/2026-12-11-freshness/summary.md)按真实 Git 后继提交比较文件级、行交叉与精确引文映射。该评估独立计算锚点是否仍出现在映射后的区域。
- [人工审核样本](../eval/review/human-review-sample.md)提供固定快照和源码行，方便核对 AI 标注。人工复核记录仍待补充。

检索时延来自本地 SQLite 评估环境。付费引用结果由单一独立模型评分，使用受预算约束的可审计回执。
