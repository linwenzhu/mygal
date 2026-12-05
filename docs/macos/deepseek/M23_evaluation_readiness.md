# M23 · 多模型 GAL 剧本创作评测就绪报告（DSH）

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `3aed7f3` · 新增 M23 预算 **0 USD** · 官方 ledger 0 请求；4 篇旁路预览（见第 8 节）

## 结论

**零费用就绪与 Codex M23 固定工具 dry-run 完成，官方评测仍 blocked；另已完成 4 篇旁路预览（非官方）。** 已冻结 W01/W02、验证 native/read Skill 模式、跑通 mock/匿名/评分流程；官方候选 0、未评分。4 篇旁路预览由 agent 隔离会话生成，结构/字数合规，但 prompt 与冻结 task 不完全一致，不能 import/ledger；详见第 8 节。用户“批准继续”已记录，但未给出可执行的确切预算金额，GLM 费率/账号 caps 仍未知，单模型与 Router 隔离的实际执行尚未开始。

## 1. 候选模型（本机非敏感目录）

| 模型 | Provider/ID | 状态 |
| --- | --- | --- |
| DeepSeek Flash | `deepseek-official/deepseek-flash` | 本会话可用；官方 1M context、max output 384K；off/low/high/max |
| Kimi K3.1 Pro | `kimi-custom/kimi-k3.1-pro` | 作者配置；R3 两次真实委派已验证 child route/response；实际账单未核 |
| GLM-5.4 | `glm-custom/glm-5.4` | 作者配置、R4 已修正；连通性与两篇 batch2 已验证（G-W01/G-W02，686/790 CJK；usage 20,853/31,015 与 20,913/32,187；两篇 CNY 2.104）；官方费率 8/28/2 CNY/M；余额/额度/硬 caps unknown；仍未进官方 ledger |
| DeepSeek Pro | `deepseek-official/deepseek-v4-pro` | 内置 catalog 但本会话未授权，**排除**，不凑数 |

## 2. 写作 Skill 证据

- 固定内容 `1dfc5c4` 的 `mygal-avg`：本地 `.agents/skills/mygal-avg/SKILL.md` sha256 `f48bfd5e02bd4dd893490e606eaeca0ac75a6de391ef3de07cea6a9637c1ca1d`，与源一致；本会话 native load 成功。
- `mygal-avg` 引用的 Oh Story 0.1.30 `story-short-write`、`story-review`、`story-deslop` 路径与 hash 记录于 `evaluations/m23/readiness/skill-evidence.json`。
- 实际评测时每模型必须相同 Skill/版本；native load 或显式 read fallback 分别记录，不把 prompt 写 Skill 名当加载。

## 3. 题目/工具

- Codex M23 固定题包已交付：`e098f90`；W01/W02 已冻结，native/read 两种 Skill 模式。
- 已用固定工具执行离线 pipeline：freeze native/read、6 个 mock job 全部 ok、12/12 M23 单元测试、rc5 Skill smoke 2/2 PASS；官方请求 0。manual-dsh plan 的所有真实 job 仍因 provider capability/pricing/caps 未证而 blocked。
- 计划：W01/W02 各 650–850 汉字；每模型每题独立新 Session、一次首稿、无审稿/修订/重抽；单模型评测关闭 R3 Router/delegate，禁止 `@mygal-route`，父模型不包装润色。

## 4. 成本计划（未批准）

- 计划最多 3×2=6 首稿；M23 固定包 caps：input 32,768 / output 4,096 tokens/请求，1 请求/样本，retry=0；实际 caps 必须由 runner 强制，prompt 约束不算。
- 官方费率：DeepSeek Flash peak cache-miss input $0.30/M、output $1.20/M（off-peak 半价）；Kimi K3.1 Pro input $2/M、output $10/M、cache-write 5m $2/M。GLM-5.4 官方费率 unknown。
- 仅 token 估算：DeepSeek 2 题约 $0.0295；Kimi 2 题约 $0.2130；4 题小计 $0.2425；加 25% 标题/元数据/瞬态预留约 $0.3031。GLM 2 题无法计算，**6 题总预算不能给出**。
- 实际费用必须以 Provider 账单为准；usage 估算单列。官方预算 0；4 篇预览已发生（见第 8 节），不追加请求；R1 未决 `/models` 计费仍挂账。

## 5. 匿名与评分

- 已准备空匿名模板/评分表；官方候选 0。2026-12-05 另生成 4 篇旁路预览匿名包（见第 8 节），仍无作者分数。
- 真实执行后：仅去掉来源信息、保留正文；随机编号；作者只给 0–100 总分/严重问题/可选备注；映射本地 gitignore；评分锁定后才揭盲；不预设排名。

## 6. 阻塞

> 以下为首次就绪时记录；2026-12-05 复检更新见第 8 节与 `blockers.md`（第 6 条路由状态已变化）。

1. Codex M23 固定交付 `e098f90` 已到并被 M23-R1 复用；原严格 ledger 调度仍未批准；
2. 新预算 0；GLM 官方费率、账号 caps 与 6 样本总上界未证；
3. 单模型与 Router 隔离的实际评测 profile/关闭方式未实测；
4. 标题/元数据/缓存/推理计费与 R1 `/models` 未决费用未核清；
5. 官方候选/作者评分 0；4 篇旁路预览见第 8 节。
6. 首次就绪时 Agent 的模型路由仅允许 deepseek-official；复检时 `list_subagent_models` 已含 Kimi/GLM，但 M23 仍要求每模型独立 Session，Agent 不得用 subagent 包装冒充单模型。用户“批准继续”未给出确切金额/GLM caps，故不开始官方付费首稿。

## 7. 交付

- `evaluations/m23/`（README、readiness 证据、模板）
- 本报告；分支 `feature/m22-dsh-eval`（未合并 main）
- 未调用 Codex 子 Agent；未读取/提交 key、真实私密稿、完整配置或盲评映射。

## 8. 2026-12-05 旁路预览（非官方）

- 作者口头授权后，DSH 用 4 个 `subagent` 隔离会话跑 D-W01/K-W01/D-W02/K-W02；每篇一次，两个 Skill 事件齐全，零工具调用，结构/字数合规（727/727/697/687 CJK）。
- 限制：subagent harness 在 task 末尾追加 final-answer 说明；D-W01 与 K-W02 各有一个参考段落单字差异；prompt SHA 与冻结 `task.md` 不一致；outputTokens 8,267/7,732/15,019/6,767 均超过 4096 cap。因此不是官方 M23 样本，不能走 `import`/ledger。
- 成本（usage × 官方费率，不是账单）：DeepSeek Flash 2 篇约 $0.0408（缓存读保守按输入价）；Kimi K3.1 Pro 2 篇约 $0.2063；合计约 $0.2471。父会话编排 token 未计。
- 2026-12-05 追加：GLM-5.4 连通性探针返回 `OK`（usage 14,740/40，约 CNY 0.122），随后 G-W01/G-W02 两篇补测完成（686/790 CJK，usage 20,853/31,015 与 20,913/32,187，两篇 CNY 2.104 / USD 0.292；加探针 CNY 2.226 / USD 0.309）；batch2 匿名包已生成；仍非官方 ledger，余额/额度/output cap 未核。
- 匿名作者包在本地 `.local/m23/preview/author/`；映射/原始输出/usage 在 `.local/m23/preview/vault/`；未提交 Git。
- **2026-12-05 M23-R1 管理决定**：接受四篇为第一轮探索性内部样本，不要求作者重跑；原严格 ledger 仍为 0 票据，不把预览当正式票据。详见 `M23_R1_internal_writing_acceptance.md`。
