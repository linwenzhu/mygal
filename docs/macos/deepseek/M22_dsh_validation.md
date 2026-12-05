# M22-D · DSH 多模型评测阶段验收

2026-12-05 · 分支 `feature/m22-dsh-eval`（以 Codex M22-C 固定交付 `2e014bf9137d1f4b164fdf6c33522484790e2d13` 为祖先）· 管理基线 `origin/main` `4ee3676`

## 状态

**准备与离线验证完成；真实四模型付费实验未开始。** 未对任何模型做能力、费用或优劣结论；未产生真实候选、未评分、未排名。

## 1. Provider 与接入核实（DSH 0.2.2-rc.5）

- 已配置 provider：仅 `deepseek-official`（API key write-only；未读取凭据文件内容）。
- 可路由实际模型：`deepseek-flash`（显示 DeepSeek-V4.1-Flash；off/low/high/max，默认 high；text+image，内置 context 1,048,576）。
- `deepseek-v4-pro`：安装包内置 catalog 有（text-only），本会话路由拒绝，需作者在 GUI 授权；不是模型不存在。
- Kimi `moonshotai` / GLM `zai`：安装包有 provider 端点/env 声明，但**未配置**；model id、上下文、推理档、视觉/工具能力、价格均 unknown（禁止猜）。
- 接入方式：DeepSeek 官方 API key；第三方内置 Provider（moonshotai/zai 等）；自定义 OpenAI Chat/Responses、Anthropic、Gemini 协议；reasoning levels/image 在模型配置声明；Skill 与 provider 解耦，可用 native load 或 explicit read fallback（M21 已实测 fallback 记录方式）。
- 计费：DSH 无账单接口，provider 官方账单为准；当前预算 0，费用 unknown（不是 0）。

## 2. Codex M22-C 工具独立验证（免费离线）

- `unittest discover`：**25/25 通过**（`evaluations/m22/evidence/dsh/dsh-unittest.log`）。
- `offline_demo.py` mock：24 模拟 job，real_requests=0，real_cost=0，视觉能力阻塞 2，确认瞬态重试 1（`evidence/dsh/offline-demo-dsh.json`）。
- 0 预算门禁：
  - 4 个 pending profiles（flash/pro/Kimi/GLM）冻结 bundle、生成 plan；
  - 无审批 ledger：`charged=0`、`unknown_attempts=0`；
  - `preview` 所有 job 均 blocked（capability unverified / pricing+caps unknown），无 reservation；
  - `prepare` 因工作区在 Git 内被拒（工具要求私有工作区在 Git 外）。
  - 证据：`evaluations/m22/evidence/dsh/{preview.json,plan.json,status.json,models.json,prepare-blocked.txt}`。
- 未发出真实 API 请求；未把 mock/模拟当真实；未启用 DSH headless 真实会话；未读取/打印 key。

## 3. 固定输入/成本/安全准备

- 合成 T01/T02/T03 任务、模型无关 prompt、T03 expected 仅本地 gitignore + SHA256（`dsh-prep/` 只含可公开任务，无答案内容）。
- 成本门禁表/预算 0、request 上限、币种/费率待作者批准后补；无预算不调用。
- 未提交上游全文、未批准素材、真实映射、API key、raw 输出；`evaluations/m22/.gitignore` 覆盖本地 runs/expected/mapping。

## 4. 未执行原因与下一步

- 阻塞：Kimi/GLM 未配置 key；DeepSeek Pro 本会话未授权；预算批准 0；真实 DSH 票据工作区/回执需作者与执行端确认；M21 V2 作者审美未评，T05 正式分镜对照不具备前置。
- 作者授权后：配置 provider/模型并记录真实 id+capability+pricing+caps → 新 plan/ledger（同一冻结 bundle）→ 每模型独立 DSH 会话、同题同输入、无 router → R0 文本/工具/视觉门禁 → R1 T01–T03 → 匿名评分 → 费用以 provider 账单结算 → R2 复验；最终只在作者评分后给分阶段选型建议。
- 默认手动选择模型，不启用自动 router；不合并 main；不调用 Codex。

## 5. 与 M21 的关系

M21 V2 已完成独立技术验收（SC001/SC002 各 0 Blocker/0 Major；详见 `M21_storyboard_v2_acceptance.md`），但作者审美评分与旧素材整身表情差分未关闭。T05 可先做结构小样，不得把结构通过当视觉通过。
