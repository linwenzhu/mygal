# M25-D · 最小多模型创作流水线：零请求就绪与费用申请

2026-12-05 · 任务书 [M25-D](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m25_macos_dsh_pipeline.md) · 执行分支 `feature/m22-dsh-eval` · 基线 `f50fae137046b7a791bf6127930d69eca91c68d1` · M25-C 尚未交付 · 真实模型请求 **0**

## 结论

**M25 已开始零请求准备，但尚不能执行真实流水线。** 本地模型/Skill/工具已核实，两链与费用申请已写；阻塞是 **M25-C 固定包未到**、**M25 预算未批准**、**共同初稿未定**（M23 Kimi 稿与 SC001 素材不兼容）、**私有 truth 未冻结**。未生成新初稿、审稿、修订或分镜，未发送真实 M25 请求。

## 1. 基线与交付状态

- M25-D 基线 `f50fae1`；M24-C `436eb8d`；M21 `b379fb7`；M23-R1 `ad02d21`。
- `feature/m21-codex-toolchain` 当前仍为 `436eb8d`，没有 `evaluations/m25` 或 `M25_codex_pipeline_handoff.md`；M25-C 固定包/审阅 SHA 未到。
- M25 新增真实调用预算未批准；本报告只交零费用就绪，不假装流水线已完成。

## 2. 本地环境与模型

| 项 | 实际 |
| --- | --- |
| DSH | `0.2.2-rc.5` |
| Kimi | `kimi-custom/kimi-k3.1-pro`，M23/M24 实际成功 |
| GLM | `glm-custom/glm-5.4`，探针/写作/分镜实际成功 |
| DeepSeek | `deepseek-official/deepseek-flash`，日常编排/工程，不另设创作链 |
| Ren'Py | `8.6.2.26112614` |
| 分镜工具 | M24 `m24.py`/M21 编译器/实机工具；M25-C 固定包未到，尚未接入 |

Skill 锁已记录在 `evaluations/m25/evidence/dsh/skill-locks.json`：mygal-avg `f48bfd5e…`、story-short-write `0e417848…`、story-review `b3fda663…`、story-deslop `fc65fb43…`、mygal-storyboard-v2 `b3988a5b…`、mygal-storyboard-review `918b8bf9…`。

## 3. 共同初稿兼容性（关键发现）

- M23 Kimi 稿 `K-W01`（727 CJK、Q/F、地图室）与 `K-W02`（687 CJK、L/M、花房）均完整，raw sha `2eeb68ba…`/`890e917a…`。
- M24 SC001 冻结素材只有 `CHR_TEST_A/B`、阅览室日/夜和 3 条音频；没有地图室/花房背景，也没有 Q/F/L/M 立绘。
- 直接把 K-W01/K-W02 套到 SC001 素材需要改角色/场景，等同于新写基线，不能算“复用 Kimi 初稿”；新生成素材不在本轮授权内。
- **建议 Codex M25-C 固定包提供使用 A/B 阅览室素材的短合成 prose 初稿**（保留两个合法路线），或明确授权匹配 Q/F/L/M 的新内部测试素材。DSH 在固定包到达前不改写 K-W01/K-W02，也不把改角色稿冒充原稿。

## 4. 两链方案（待固定包/预算）

- **S 单模型**：共同初稿 → Kimi 独立审稿 → Kimi 一次修订 → Kimi 一次 V2 分镜 → 同一确定性检查/实机。
- **M 多模型**：共同初稿 → GLM 独立审稿 → Kimi 一次修订 → Kimi 一次 V2 分镜 → 同一确定性检查/实机。
- 两链共用同一基础稿、审稿规范、修订机会、素材/事件能力、输出契约；审稿/修订/分镜各自独立会话，不泄露模型名、另一链内容或私有 truth。
- 审稿最小结构：问题 ID、严重程度、原文证据/位置、冲突事实、修订建议；区分客观错误与风格建议。
- 修订只按对应审稿报告一次；保留修改前后、逐问题已修/未修/新错误、冻结事实与分支契约。
- 分镜复用 M24 工具；只允许 M25-C 验证过的共享状态收束确定性修复，最多一次；原稿/诊断/diff/新 hash 分列；语义歧义或需补剧情/资产则 blocked，不用 LLM 反复修。
- 匿名交付：两链终稿阅读 + Ren'Py 可玩 A/B，随机编号；作者只给 0–100 或序数；评分前不揭盲。

## 5. 私有 truth 计划（待 baseline）

固定 baseline 后，在测试副本设置 **3–5 处可独立验证的客观缺陷**，原稿保留，truth 只在本地：

1. 人物知识越界（角色说了当时不知道的事实）。
2. 时间/因果矛盾（先后顺序与冻结事实冲突）。
3. 分支事实错误（某路线引用另一路线专有动作/结果）。
4. 固定设定/道具归属矛盾。
5. 可选：审稿建议会破坏冻结事实的负例（用于验证“不能乱改”）。

审美争议不设为客观错误；truth 不进入审稿/修订/分镜上下文；TP/FP/FN、precision/recall、严重错误漏报和有效新增问题由本地验收端核对，不用问题数量定胜负。

## 6. 费用申请（未批准）

| 阶段 | 预计 USD |
| --- | ---: |
| Kimi 审稿 | 0.06–0.12 |
| GLM 审稿 | 0.05–0.10 |
| Kimi 修订 ×2 | 0.20–0.36 |
| Kimi 分镜 ×2 | 0.30–0.50（M24 实测单份约 0.187） |
| 子模型小计 | **0.61–1.08** |
| 工具循环/父编排 | 0.25–0.40 |
| 合计（未加预留） | **0.86–1.48** |
| +25% 预留 | **1.08–1.85** |

- 申请硬上限 **USD 2.00**；币种 USD，GLM 按 CNY 7.2 折算；含工具循环/父编排估计，不含实际 Provider 账单差异。
- 估算基于 M24 实测（Kimi 分镜约 $0.187、GLM 分镜约 $0.471、父编排约 $0.195/82 responses）；M25-C baseline 长度未知，属**初步申请**。
- 不使用 M23 单测<2、M24 $1 或 USD5 Router 专项作为 M25 授权；未批准前不调用收费模型。

## 7. 阻塞

1. **M25-C 固定包未交付**：无 baseline/工具/HANDOFF；DSH 不能接入或 dry-run 完整流程。
2. **M25 预算未批准**：申请 USD 2.00，等待明确批准。
3. **共同初稿未定**：K-W01/K-W02 与 SC001 素材不兼容；需 Codex 固定 A/B 阅览室短稿或新素材授权。
4. **私有 truth 未冻结**：baseline 未定，无法设置 3–5 处客观缺陷。
5. **GLM 审稿能力未验证**：不能预设多模型优于单模型。

## 8. 下一步

1. 等 Codex 推送 M25-C 固定 SHA；审阅 HANDOFF 与 baseline/工具。
2. 用固定包准备 fixture/truth、两链工作区、Skill 锁、dry-run 编译/双路线/实机/匿名入口。
3. 提交最终 readiness + 精确费用；作者批准后，各链一次审稿/修订/分镜。
4. 不调用 Codex 子 Agent、不合并 main、不挪用 USD5/M23/M24 预算、不提前 M26。

## 9. 交付

- 本报告；`evaluations/m25/evidence/dsh/`（`readiness.md`、`cost-application.json`、`baseline-compatibility.md`、`skill-locks.json`、`machine-summary.json`）。
- 原始 K-W01/K-W02、truth/映射、会话/账单后续只留本地 gitignored；公开只保留脱敏证据。
- 本次真实 M25 请求 0、费用 0；M25-C/预算到位后再更新为实测报告。
