# M23 · 多模型 GAL 剧本创作评测（DSH 就绪阶段）

本轮为 **零付费准备**：没有生成任何真实候选，没有作者评分，没有排名。M23 新增预算为 **0 USD**，等待作者批准成本方案；Codex M23 固定题包/工具 SHA 尚未交付。

## 已完成

- 三候选实际本机模型目录/状态核对：`deepseek-official/deepseek-flash`、`kimi-custom/kimi-k3.1-pro` 可用；`glm-custom/glm-5.4` 已配置但账号可用性/官方费率未证；DeepSeek Pro 本会话未授权，排除。
- 写作 Skill：`mygal-avg` 固定源内容 `1dfc5c4`，本地 `.agents/skills/mygal-avg/SKILL.md` hash 与源一致；native load 成功。Oh Story 0.1.30 的 `story-short-write`/`story-review`/`story-deslop` 路径已记录。
- 复用 M22-C `2e014bf` 离线工具：25/25 单测、24 个 mock job、0 真实请求/0 费用；作为工具链 dry-run，不冒充 M23 固定题包。
- 成本计划：6 首稿上限、DeepSeek/Kimi 官方费率、规划 caps、估算；GLM 费率与账号 caps 未证，**不能计算 6 样本总预算**。
- 匿名阅读模板/空白总分表/阻塞与机器摘要。

## 目录

- `readiness/model-capabilities.json`、`skill-evidence.json`
- `readiness/cost-plan.{md,json}`、`dry-run.md`、`blockers.md`
- `readiness/anonymous-packet-template.md`、`blind-scores-template.csv`
- `readiness/machine-summary.json`

## 执行前提（未满足）

1. Codex M23 固定题包/runner SHA 经指挥审阅；
2. 作者批准预算、币种、请求次数/单模型上限与标题/元数据/瞬态预留；
3. GLM-5.4 官方费率、账号可用性/caps 与 DeepSeek/Kimi 实际账单规则核实；
4. 单模型评测与 R3 Router 隔离（关闭 delegate/禁止 `@mygal-route`，独立新 Session，模型不包装改写）；
5. 统一加载同一 `mygal-avg` Skill 版本、固定题包/输入、每模型每题一次首稿，不重抽/不人工润色。

在这些条件满足前，不发送任何 M23 模型请求。
