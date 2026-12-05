# M22 多模型评测报告（DSH 侧，阶段：准备与离线验证完成）

## 结论

**真实四模型对照未执行，未对任何模型的能力/费用/优劣下结论。** 本轮完成了独立的 provider 能力核实、固定输入/成本门禁准备，以及 Codex M22-C 工具的离线验证（25/25 单元测试、24 个 mock job、0 真实请求/0 费用）。阻塞为外部门禁：Kimi/GLM 未配置、DeepSeek Pro 本会话未授权、预算批准为 0、真实 DSH 票据工作区需作者确认。

## 已核实（DSH 0.2.2-rc.5）

| 项 | 结果 |
| --- | --- |
| 已配置 provider | 仅 `deepseek-official`（API key，write-only；未读取凭据） |
| 可路由模型 | `deepseek-flash`（DeepSeek-V4.1-Flash；off/low/high/max，默认 high；text+image） |
| 内置但未授权 | `deepseek-v4-pro`（text-only，内置 catalog；本会话 subagent 路由拒绝） |
| 未配置 | Kimi `moonshotai`（env MOONSHOT_API_KEY，base https://api.moonshot.ai/v1）、GLM `zai`（ZAI_API_KEY，https://api.z.ai/api/coding/paas/v4）；model id/推理/视觉/价格 unknown |
| 接入方式 | DeepSeek 官方 key；第三方内置 Provider；自定义 OpenAI/Anthropic/Gemini 协议；reasoning levels、image modality、Skill 与 provider 解耦 |
| 计费 | DSH 无账单接口；provider 账单为准；当前预算 0，费用 unknown（不是 0） |

## 工具离线验证

- Codex `evaluations/m22` 25 个 Python 测试全部通过。
- `offline_demo.py` mock：24 jobs、real_requests 0、real_cost 0、视觉能力阻断 2、确认瞬态重试 1；未把 mock 当真实。
- 冻结/计划/账本门禁：4 个 pending profiles（flash、pro、kimi、glm）生成计划后全部 blocked；无审批 ledger `charged=0`；`prepare` 因工作区在 Git 内被拒绝（符合私有目录要求）。
- 证据：`evidence/dsh/`（preview/plan/status/models/prepare-blocked/unittest/offline-demo）。

## 与 M21 的关系

M21 V2 已完成独立技术验收（SC001/SC002 0 Blocker/0 Major；详见 M21 报告），但作者审美评分与素材整身差分未关闭。T05 分镜对照只做结构小样可，正式分镜选型需作者接受 M21 V2。

## 未执行 / 下一步

- 未配置 Kimi/GLM key、未启用 Pro、预算 0 → 真实 R0 无法开始。
- M22-C 固定工具已到位并由 DSH 离线验证，但真实 DSH 手工会话票据/工作区/回执流程需作者授权与执行端确认。
- 待批准后按 `plan.md` 执行；预算/请求数/币种/上限缺一不可；不切换模型作弊、不重抽、不泄露 key。
