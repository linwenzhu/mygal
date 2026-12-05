# M22-D · DSH 多模型评测阶段报告

**状态：准备完成，真实付费调用未开始（预算 0）。**

- 分支 `feature/m22-dsh-eval`，基线 `origin/main` `4ee3676`。
- Provider 核实：DSH 0.2.2-rc.5；仅 `deepseek-official` 已配置；`deepseek-flash` 实测可路由（off/low/high/max，text+image）；`deepseek-v4-pro` 内置但本会话未授权；Kimi/GLM 未配置，实际 model id/推理/视觉/价格 unknown。
- 接入方式：DeepSeek 官方 API key、第三方内置 Provider（moonshotai/zai）、自定义 OpenAI/Anthropic/Gemini 协议；凭据 write-only、DSH 不保存 key 明文；Skill 与 provider 解耦，native load 与 read fallback 均可。
- 计费：DSH 无账单接口，费用以 provider 账单为准；当前预算为 0，无请求、无费用结论；不假设费率。
- 已准备：合成 T01/T02/T03 输入、模型无关 prompt、expected 本地隔离 + SHA256、匿名评分模板、metrics、成本门禁、计划。
- 阻塞：Kimi/GLM key、DeepSeek Pro 授权、预算批准、M22-C runner/HANDOFF 未到。
- 未调用 Codex、未调用其他模型、未泄露 key、未合并 main。
- 后续：固定 commit 到达后在其 worktree 按计划执行；M21 V2 验收完成后再开展 T05 分镜对照。
