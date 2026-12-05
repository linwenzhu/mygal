# M22 多模型评测报告（阶段状态：准备完成 / 未执行）

## 结论

截至 2026-12-05，M22-D 的**非付费准备已完成**，真实四模型对照**未开始**，原因均为外部门禁：Kimi/GLM 未配置、DeepSeek Pro 本会话未授权、预算 0、M22-C runner 未交付。因此不对任何模型的能力、费用或优劣下结论。

## 已核实

- DSH provider 接入方式（官方/第三方内置/自定义 API、四种协议、凭据 write-only、reasoning levels、image modality、Skill 与 provider 解耦）。详见 `provider-capabilities.md`。
- 当前唯一已配置 provider 是 `deepseek-official`；实测可路由 `deepseek-flash`，推理档 off/low/high/max，默认 high；Pro 未授权；Kimi/GLM 未配置，ID unknown。
- 计费不在 DSH 内完成；provider 账单为准；当前预算 0，费用 unknown。

## 未执行/阻塞

- 未发起任何 R0/R1 请求；未产生候选、未评分、未比较。
- 缺 M22-C 固定 runner/匿名/成本门禁工具；缺 key/预算。
- M21 V2 验收未完成（进行中），T05 分镜对照不具备前置。

## 下一步（获批后）

1. 作者在 DSH Settings 配置 Kimi/GLM key（或自定义 gateway），启用 Pro；记录发现到的真实 model id/context/reasoning/image。
2. 作者批准币种、额度、请求次数、单 provider 上限；M22-C HANDOFF 固定 commit 到达后，DSH 从其 worktree 用固定计划执行。
3. 按 T01–T03 首轮、匿名评分、T04–T07 复验；所有费用以 provider usage 为准。
