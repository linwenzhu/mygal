# M23 · 多模型 GAL 剧本创作评测就绪报告（DSH）

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `3aed7f3` · 新增 M23 预算 **0 USD** · 无真实模型请求

## 结论

**零费用就绪与 Codex M23 固定工具 dry-run 完成，真实评测 blocked。** 已冻结 W01/W02、验证 native/read Skill 模式、跑通 mock/匿名/评分流程；未生成任何 M23 候选、未调用真实模型、未评分。用户“批准继续”已记录，但未给出可执行的确切预算金额，GLM 费率/账号 caps 仍未知，单模型与 Router 隔离的实际执行尚未开始。

## 1. 候选模型（本机非敏感目录）

| 模型 | Provider/ID | 状态 |
| --- | --- | --- |
| DeepSeek Flash | `deepseek-official/deepseek-flash` | 本会话可用；官方 1M context、max output 384K；off/low/high/max |
| Kimi K3.1 Pro | `kimi-custom/kimi-k3.1-pro` | 作者配置；R3 两次真实委派已验证 child route/response；实际账单未核 |
| GLM-5.4 | `glm-custom/glm-5.4` | 作者配置、R4 已修正；账号可用性/官方费率/硬 caps unknown |
| DeepSeek Pro | `deepseek-official/deepseek-v4-pro` | 内置 catalog 但本会话未授权，**排除**，不凑数 |

## 2. 写作 Skill 证据

- 固定内容 `1dfc5c4` 的 `mygal-avg`：本地 `.agents/skills/mygal-avg/SKILL.md` sha256 `f48bfd5e02bd4dd893490e606eaeca0ac75a6de391ef3de07cea6a9637c1ca1d`，与源一致；本会话 native load 成功。
- `mygal-avg` 引用的 Oh Story 0.1.30 `story-short-write`、`story-review`、`story-deslop` 路径与 hash 记录于 `evaluations/m23/readiness/skill-evidence.json`。
- 实际评测时每模型必须相同 Skill/版本；native load 或显式 read fallback 分别记录，不把 prompt 写 Skill 名当加载。

## 3. 题目/工具

- Codex M23 固定题包已交付：`e098f90`；W01/W02 已冻结，native/read 两种 Skill 模式。
- 已用固定工具执行离线 pipeline：freeze native/read、6 个 mock job 全部 ok、12/12 M23 单元测试、rc5 Skill smoke 2/2 PASS；真实请求 0。manual-dsh plan 的所有真实 job 仍因 provider capability/pricing/caps 未证而 blocked。
- 计划：W01/W02 各 650–850 汉字；每模型每题独立新 Session、一次首稿、无审稿/修订/重抽；单模型评测关闭 R3 Router/delegate，禁止 `@mygal-route`，父模型不包装润色。

## 4. 成本计划（未批准）

- 计划最多 3×2=6 首稿；M23 固定包 caps：input 32,768 / output 4,096 tokens/请求，1 请求/样本，retry=0；实际 caps 必须由 runner 强制，prompt 约束不算。
- 官方费率：DeepSeek Flash peak cache-miss input $0.30/M、output $1.20/M（off-peak 半价）；Kimi K3.1 Pro input $2/M、output $10/M、cache-write 5m $2/M。GLM-5.4 官方费率 unknown。
- 仅 token 估算：DeepSeek 2 题约 $0.0295；Kimi 2 题约 $0.2130；4 题小计 $0.2425；加 25% 标题/元数据/瞬态预留约 $0.3031。GLM 2 题无法计算，**6 题总预算不能给出**。
- 实际费用必须以 Provider 账单为准；usage 估算单列。当前预算 0，不发送请求；R1 未决 `/models` 计费仍挂账。

## 5. 匿名与评分

- 已准备空匿名模板/评分表；尚未有真实候选，因此没有可读匿名稿、没有映射、没有分数。
- 真实执行后：仅去掉来源信息、保留正文；随机编号；作者只给 0–100 总分/严重问题/可选备注；映射本地 gitignore；评分锁定后才揭盲；不预设排名。

## 6. 阻塞

1. Codex M23 固定交付 `e098f90` 已到，但管理审阅/执行调度与固定 SHA 发布仍需确认；
2. 新预算 0；GLM 官方费率、账号 caps 与 6 样本总上界未证；
3. 单模型与 Router 隔离的实际评测 profile/关闭方式未实测；
4. 标题/元数据/缓存/推理计费与 R1 `/models` 未决费用未核清；
5. 尚无真实候选/作者评分。
6. 当前 Agent 的模型路由仅允许 deepseek-official；Kimi/GLM 需作者在 Desktop GUI 新建独立 Session，Agent 不能通过 subagent 路由代跑，也不能用 R3 Router 包装。用户“批准继续”未给出确切金额/GLM caps，故不开始付费首稿。

## 7. 交付

- `evaluations/m23/`（README、readiness 证据、模板）
- 本报告；分支 `feature/m22-dsh-eval`（未合并 main）
- 未调用 Codex 子 Agent；未读取/提交 key、真实私密稿、完整配置或盲评映射。
