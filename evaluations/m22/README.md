# M22-D · DSH 多模型评测（准备完成，真实调用 blocked）

按 `docs/tasks/m22_multimodel_evaluation.md`。本目录是 DSH 侧非付费准备与执行记录；核心 runner/匿名工具由 M22-C（Codex）交付，当前远端尚无 `feature/m22-codex-eval`，本分支先做独立准备。

## 当前事实

- DSH 0.2.2-rc.5，仅配置 `deepseek-official`；本会话可路由 `deepseek-flash`（V4.1-Flash，off/low/high/max，text+image）。
- `deepseek-v4-pro` 内置于安装包 catalog（text-only，context 1,048,576）但本会话路由未授权。
- Kimi（moonshotai）/GLM（zai）Provider 尚未配置；model id/推理/视觉/价格均 unknown，禁止猜。
- 新增付费预算 **0**；未发生任何真实 API 调用，费用 unknown（不是 0）。

## 交付物

- `provider-capabilities.md`：Provider 接入方式、实际可用模型、推理/视觉/Skill 兼容、计费方式与证据。
- `cost-estimate.md`：预算门禁、待审批表、计划请求数与上限（当前 0 执行）。
- `plan.md`：R0/R1/R2 计划、模型槽位、公平性与重试规则。
- `prompts/`、`tasks/`：T01 大纲、T02 剧本（650–850 汉字）、T03 审稿（含预设错误）；模型无关 prompt。
- `expected/` 与映射仅本地 gitignore；公共仓库只放 expected 的 SHA256（待 T03 内容变化后更新）。
- `blind-scores-template.csv`、`metrics.csv`：仅表头，等待实际运行/作者评分。
- `locks/`：输入与 expected 哈希。
- 待 Codex：`tools/`、`fixtures/`、`tests/`、`HANDOFF.md`、`router-study.md`；DSH 不重复开发。

## 阻塞

1. Kimi/GLM 未配置 key；不得读取/打印 key。
2. DeepSeek Pro 本会话未授权；需作者在 GUI 选择/授权。
3. 预算 0，未批准请求次数/币种/上限。
4. M22-C 评测工具未交付，无法按固定 runner 执行；当前只有手工单会话的可行调用路径（flash），但预算门禁未过，不执行。
5. M21 V2 独立验收仍在进行，完成后作为 T05 前置；当前 M22 不宣称分镜选型。

## 安全

- 未读取/打印凭据，未提交上游全文/未批准素材/真实映射/expected 内容；expected 文件只存在本地。
- 不调用 Codex、不调用其他模型偷偷参与、不合并 main、不发布内部包。
