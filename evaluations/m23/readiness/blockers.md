# M23 就绪阻塞

> 2026-12-05 复检：Codex 题包 `e098f90` 已交付并在 DSH 侧完成 12/12 单元测试、6 个 mock、rc5 native smoke 2/2；冻结工作区已生成；官方候选与作者评分仍为 0，另有 4 篇旁路预览。第 1、7 条按复检更新。

1. Codex M23 固定题包/工具已交付 `e098f90`；DSH 侧已核对 source lock 与 fixture lock，W01/W02 冻结工作区（`.local/m23/manual/`、根 `m23-manual/`）已就绪，task/Skill 哈希与 `bundle-native` 锁一致。
2. M23 新预算为 0；6 样本总费用不能计算（GLM-5.4 官方费率与 account caps unknown）。
3. GLM 连通性已由一次最小探针验证（`glm-custom/glm-5.4` 返回 `OK`，usage 14,740/40）；余额/额度/持续可用性仍未核；DeepSeek Pro 未授权，不能作为第四候选。
4. 单模型评测必须与 R3 Router 隔离；关闭 R3 managed row / 禁止显式 delegate 的方案尚未在实际评测 profile 验证。
5. 标题/元数据 LLM、缓存/推理计费、R1 未决 `/models` 请求仍可能产生额外费用；未核清前不得发请求。
6. 官方评测候选仍为 0；已生成 4 篇 agent 隔离旁路预览（D-W01/K-W01/D-W02/K-W02，均为 subagent 子会话，prompt 带 harness 后缀，非官方 ledger），详见 readiness 报告第 8 节。
7. 路由现状（2026-12-05 复检）：`list_subagent_models` 已可见 `deepseek-official`、`kimi-custom`、`glm-custom`；M23-R1 已接受四篇为探索性内部样本，不要求作者重跑；原严格 ledger 仍 blocked，不得用 R3 Router/subagent 包装冒充正式单模型票据。
8. 原“批准继续”未给出确切官方预算金额；GLM-5.4 官方费率已查到（input 8 / output 28 / cache hit 2 CNY/M），连通性已由一次探针验证，但额度/caps 仍 unknown；官方严格首稿未开始，4 篇预览见第 6、10 条。
9. 手动批次与官方 ledger 的缺口：`manual-plan.json` 的 6 个 job 仍 blocked；本地实测 `init` 可建 ledger，但 `prepare W01__deepseek-flash` 被 `reserve` 以 `DSH provider/model capability not verified; pricing or enforceable request caps unknown` 拒绝，无法生成 ticket，因而不能走固定 `import` 落账。作者手动/旁路样本只能作证据预览，除非先解除 blocked 并获批预算/费率。
10. 4 篇旁路预览虽结构/字数合规、两个 Skill 事件与零工具调用可证，但 prompt SHA 与冻结 `task.md` 不一致（subagent harness 追加 final-answer 说明；两篇另有参考段落单字差异），且 outputTokens 均超过 4096 cap；因此不能 `import`，不能冒充官方 M23 样本。
