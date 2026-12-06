# M25-D · 最小多模型创作流水线：单链成功、GLM 审稿链在修订门禁失败

> **2026-12-06 M25-R1 后续**：旧 M 候选的 L023 为 hard，旧候选未冻结；作者开 L023 专项后，新候选保留 L023 原文、只改 L013，finalize accepted。M 现在有可阅读终稿，但仍无分镜/试玩；S 的 B 仍可玩。详见 [M25-R1 验收](M25_R1_revision_approval_acceptance.md)。不能据此宣布两条流水线均完成。

2026-12-05 · 任务书 [M25-D](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m25_macos_dsh_pipeline.md) · 固定包 `62ad2d86e9453038b9044427aea2de0ab61fb84d` · 分支 `feature/m22-dsh-eval` · 预算 USD 2.00 · Ren'Py `8.6.2.26112614`

## 结论

**S 单模型链（Kimi 审稿→Kimi 修订→Kimi 分镜）完成并可玩；M 多模型链（GLM 审稿→Kimi 修订→Kimi 分镜）在修订门禁失败，未生成终稿/分镜。** GLM 审稿漏掉一处 major 时间矛盾（F02，recall 3/4）；Kimi 修订随后改了该漏报位置 L013，确定性 gate 判为“问题单未授权的剧情/散文改动”并 blocked。按任务书不重试、不替换、不绕过，M 链保留失败。因此本轮没有可比的 A/B 终稿质量对照，只有 S 链一个可玩候选；作者评分只针对可玩的 B。真实费用估算约 **USD 0.971（非高峰）/1.108（峰价）**，低于 USD 2.00 批准上限；实际账单 unknown。

## 1. 固定包与零费用验收

- M25-C `62ad2d8`；M25/M24/M21 测试 **60 passed**；`control.py` 离线控制两条链均可跑，`model_requests=0`。
- 固定 SC001、共同合成初稿、私有 truth、V2 素材/编译/实机；4 处客观控制缺陷（知识、时间、分支事实、持物归属），不是审美判断。
- read 模式；每阶段独立 subagent、同一 task/roles/Skill；模型可读工作区，但未写回锁定工作区，无父改写；记录 25 个 provider 响应 + 5 个 title/metadata 请求（usage 未入主统计，预留约 $0.005）。

## 2. 两链结果

| 链 | 审稿 | 修订 | 分镜 | 结果 |
| --- | --- | --- | --- | --- |
| S | Kimi：4 TP / 0 FP / 0 FN，precision 1.0，recall 1.0 | Kimi：accepted；4 处修正；strict 48 | Kimi：first attempt playable，0 repair；2 paths / 92 checks / 0 diagnostics | **完成** |
| M | GLM：3 TP / 0 FP / 1 FN，precision 1.0，recall 0.75；漏 F02（major 时间矛盾） | Kimi：**blocked**，`unauthorized plot or prose change at SC001_L013` | 未运行 | **失败，保留** |

### S 链

- 审稿 4 条全中；修订接受，4 个已知缺陷均有对应修改；strict `48`，两条路线 `35/36`。
- 分镜首次即 playable，无确定性修复；fact review `confirmed`；2 paths、92 checks、0 diagnostics。
- 这是本轮唯一可玩/可阅读的终稿。

### M 链

- GLM 审稿发现 F01/F03/F04，但把 L014 的读感写成 style，未把 L013 的“半分钟 vs 十秒”列为 objective，漏 F02。
- Kimi 修订在 L013 把它改成十秒；该位置不在问题单中，`m25` 修订 gate 判为 unauthorized change，整份修订 blocked。没有冻结终稿，也没有分镜。
- 这是“审稿漏报 + 修订越权”的联合失败，不是可修复的渲染问题；gate 的拒绝是正确行为。没有用 S 稿替换、没有重抽、没有人工补改。

## 3. 审稿客观指标

| 链 | TP | FP | FN | precision | recall | serious missed | style |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| S | 4 | 0 | 0 | 1.0 | 1.0 | — | 0 |
| M | 3 | 0 | 1 | 1.0 | 0.75 | F02 | 2 |

- 仅 4 个控制缺陷、一个场景；不能据此给 GLM/Kimi 普适审稿排名。
- 但在这轮最小流水线里，**GLM 审稿不足以单独作为修订门禁**；漏掉一个 major 后，修订无法合法补齐。

## 4. 作者体验与评分

- 作者包：`.local/m25/author/`；**B** 可阅读/可玩（S 链）；**A** 为 M25-R1 批准的 M 阅读稿，无分镜/试玩。
- A 链失败说明在 `A-失败说明.md`；未把失败稿伪装成终稿，未重抽。
- 作者只给 B 一个 0–100 总分/备注；`scores.csv` 只含 B。A 不评分。A/B 与 S/M 映射在评分锁定前不公开。
- 评分锁定后再揭盲；一条链失败时不做 A/B 质量胜负结论。

## 5. 费用（usage 估算，不是账单）

| 阶段 | provider 响应 | title | 估算 USD |
| --- | ---: | ---: | ---: |
| S Kimi 审稿 | 6 | 1 | 0.213364 |
| S Kimi 修订 | 3 | 1 | 0.089768 |
| S Kimi 分镜 | 5 | 1 | 0.177670 |
| M GLM 审稿 | 7 | 1 | 0.208800 |
| M Kimi 修订 | 4 | 1 | 0.143896 |
| 子模型小计 | 25 | 5 | **0.833498** |
| 父会话编排（M25 开始后 53 responses） | — | — | 0.137059 非高峰 / 0.274118 峰价 |
| **M25 all-in** | — | — | **0.970557 非高峰 / 1.107616 峰价** |

- 未运行 M 分镜，因此比原申请少一个分镜任务；批准上限 **USD 2.00** 未超。
- 实际 Provider 账单 unknown；GLM 按 CNY 7.2 折算；title usage 未入主统计，按 $0.005 预留。
- 不含更早 M23/M24 费用；旧专项未挪用。

## 6. 生产建议（单场景，小样本）

1. **本场景可用单模型 Kimi 链**：独立审稿→一次修订→一次分镜→确定性 gate→Ren'Py；它是本轮唯一走通且可玩的链。
2. **GLM 审稿不单独作为唯一 reviewer**：它漏了 major 时间矛盾；如保留多模型，需要第二个独立 reviewer 或人工复核，且修订仍只能改问题单内的位置。
3. **保留确定性 gate**：它正确阻止了 L013 未授权修改，避免“审稿漏报被修订悄悄补上”造成不可追溯；不因某链失败而放宽。
4. 正式生产仍由作者确认企划、剧本定稿、资产和追加修复额度；本轮不外推 M26 或批量生产。

## 7. 限制

- 只有一个 SC001 场景、4 个合成控制缺陷、一次审稿/修订；样本小，不能宣布普适模型优劣。
- M 链没有终稿，无法比较 S/M 的最终文本质量；失败原因是流程/审稿漏报，不等于 GLM 文笔差。
- S 分镜虽 playable，但音频未实听、动作中间帧/叠化中间态/旧素材债仍存在；技术可玩不等于审美通过。
- 作者尚未给 B 分数；评分锁定前不揭盲 A/B/S/M 映射。

## 8. 交付

- 本报告；`evaluations/m25/evidence/dsh/`（`run-summary.json`、`review-metrics.json`、`cost.json`、`author-entry.md`、`machine-summary.json`、`readiness.md`、`cost-application.json`、`baseline-compatibility.md`、`skill-locks.json`）。
- 作者入口：`.local/m25/author/`（B 可玩；A 为 R1 批准阅读稿，无试玩）。
- 私有原稿/truth/映射/会话日志/账单：`.local/m25/private/`，不提交。
- 固定包 M25-C `62ad2d8`；只 push `feature/m22-dsh-eval`，不合并 main。
