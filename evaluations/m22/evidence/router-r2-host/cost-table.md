# R2 父子最坏成本表（准备态）

## 费率

- DeepSeek 官方（USD/1M，off-peak/peak）：flash cache-hit 0.003/0.006，cache-miss input 0.15/0.30，output 0.60/1.20；v4-pro 0.022/0.044、0.66/1.32、1.98/3.96。来源 https://api-docs.deepseek.com/quick_start/pricing/（2026-12-05）。
- Kimi 官方（USD/1M）：kimi-k3.1-pro input 2.00、output 10.00、cached input 0.20、5m cache write 2.00、1h write 4.00；context 1,048,576。来源 https://platform.kimi.ai/docs/pricing/chat（2026-12-05）。
- GLM：unknown（官方页面未提供可提取费率；本轮只需 Kimi 首试，GLM 不阻塞）。

## 硬上限与可执行性

- 原版 router **不强制** input/output/reasoning/cache 上限、累计金额、并发/重复/自动重试；父 Agent 首次请求与工具循环可在 delegate 之外计费。不能以 prompt 限额或 maxTokens 当硬证明。
- Provider 官方 token 上限：DeepSeek flash max output 384K、Kimi K3.1 Pro context 1,048,576；**单次请求的 account hard caps/余额/账单页**未由 Agent 安全访问，status unknown。
- 因此当前**无法证明**父+子+循环+重试最坏成本 ≤ USD 5.00；阶段 D/E 付费 blocked。需 R2 严格适配 + Provider 硬限额/余额/账单证据。

## 若获批的最小试次（仅计划，未执行）

- 1 条合成短任务：父 deepseek-flash 1 次请求，子 kimi-k3.1-pro 1 次请求；串行、无重试、无并发、无 reviewer、无工具循环。
- 提议 cap（须由适配层强制，非 prompt）：父 input ≤2,000 / output ≤1,000 tokens；子 input ≤2,000 / output ≤1,000。按 Kimi 2/10 USD/M 与 DeepSeek 0.30/1.20 USD/M 的 peak 价，单试次上界约 **$0.026**；但若 cap 无法强制或 Provider 拒绝，仍 blocked。
- 费用证据：subagentId → 子会话 route → Provider request ID → usage/账单；缺失身份/usage 记 unknown 并停止结算。已结算 + 未决 + 新请求最坏上界 ≤5，否则不发送。
