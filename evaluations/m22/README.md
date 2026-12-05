# MyGal M22-C 多模型评测

评测分为冻结题包、准备独立会话、预算预留、回执结算、客观统计、作者盲评。模型以配置表加载，新增候选可直接生成新计划并复用原题包。本地组件使用 Python 标准库、uv 和 SQLite。

- [开始与交接](HANDOFF.md) · [配置与回执字段](schemas/contracts.md)
- [路由器源码调研](router-study.md) · [离线验证证据](evidence/)
- [固定任务](fixtures/tasks.json) · [输入与提示词锁](locks/fixtures-lock.json)

默认计划为 R0 和 R1。R2 由操作者显式选题。作者审批的实际预算目前为零。工具可以在此状态完成冻结、预览、模拟、客观统计、匿名材料和评分导入。真实 DSH 启动由作者授权后的操作端执行。
