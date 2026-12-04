# M04 · DSH 真实文学创作与审稿流程（SC002 候选）

2026-12-04 · 分支 `feature/s0-macos-content`

## 目的与边界

用现有测试夹具完成一次真实的“创作 → 独立审稿 → 修订 → 冻结候选”流程，验证 DSH 端能否在不接入正式剧情状态、不覆盖 SC001 基准稿与现有 A/B/C 对照的前提下产出可审稿、可结构化的中文 AVG 场景。

- 输入：`story/fixtures/scenes/SC002.md`（日常互动）、`story/fixtures/characters.md`、`story/writing_style.md`、`storyboard/schema/capabilities.yaml`、SC001 冻结稿（只引用共享事实）
- 输出目录：`evaluations/dsh/SC002/`
- 未改动：`story/fixtures/scripts/SC001.yaml`、`storyboard/scenes/SC001.*`、`storyboard/comparison/*`、`game/*`
- 结论：**通过**（技术流程与可控性）；审美由作者裁决，未做正式批准。

## 实际调用链

| 步骤 | 实际调用 | 证据 |
| --- | --- | --- |
| 写作 | `skill` 加载 `$mygal-avg` 与 `$story-short-write`，按 AVG 适配弱化网文导语/爽点/钩子，保留分段写作与设定检查 | 会话遥测 [evidence/session-tool-calls.txt](evidence/session-tool-calls.txt) |
| 初稿 | 35 行、686 汉字（细纲 650–850），每行带稳定 ID `SC002_L001–L035` | [SC002 初稿](../../../evaluations/dsh/SC002/DSH-SC002-draft.md) |
| 独立审稿 | 主审 solo 直审 + 插件 `oh_story_role`（`consistency-checker`）复审 | [审稿记录](../../../evaluations/dsh/SC002/DSH-SC002-review.md) |
| 措辞诊断 | 加载 `$story-deslop`，运行 `story-review` / `story-deslop` 的去味与退化脚本，全部 exit 0 | [evidence/deslop-diagnostics.txt](evidence/deslop-diagnostics.txt) |
| 修订 | 采纳 2 处必须改 + 3 处建议改；不采纳项写明理由；只一轮，未用满两轮上限 | 审稿记录“必须改 / 建议改” |
| 结构化 | 由修订稿生成源稿 YAML（同一 ID、同文本、两段 `sc002_intro → sc002_end`） | [SC002.yaml](../../../evaluations/dsh/SC002/SC002.yaml) |
| 分镜 | 原版 `$renpy-storyboard` 与适配 `$mygal-storyboard` 基于同一源稿各出一份 | [M07](M07_storyboard_dsh.md) |

## 独立审稿的实际发现与处理

独立角色复审（真实模型子会话）指出：

1. **必须改 · 时间线**：SC001 共享事实是“外面天黑”，SC002 开头“窗外的光斜进来”若解释为当晚续场会冲突。处理：把 SC002 明确为第二天下午（L001 加“第二天下午”），傍晚转夜在 L027 完成。
2. **必须改 · 事实倒退**：L024“我只是来还东西的”与 SC001 已归还磁带冲突。处理：改为“我东西已经还完了。”
3. 建议改（采纳）：周宁未问先擦 → 先说明再动手；L015 读心式判断 → 只留递橡皮动作；“留门”权限无依据 → 改为“明天早点来”，并避免提前给空卡安排用途。
4. 不采纳并说明：L007 是心声不是开口解释；“借阅袋”在 SC001_L003 已出现，是共享道具。

这组发现说明插件角色复审不是走过场：它捕捉到了主审初读容易放过的冻结事实摩擦。

## 状态隔离核对

- 候选稿状态为 `reviewing`、用途 `internal_test`，位于 `evaluations/dsh/`，**没有**归档到 `story/approved/`，**没有**写 `story/` 正式连续性或 `追踪/`。
- `git status` 中 `story/`、`storyboard/scenes/SC001.*`、`game/` 均未变化（见验收报告）。
- 作者确认前不进入正式剧情记忆；与 AGENTS.md 约定一致。

## 结果

- 修订稿 686 汉字，覆盖细纲要素质：第一次共同整理借书卡、周宁居中字迹、林遥从桌角推卡、两处小失误、窗边空卡、结尾“没填完的放一起”。
- 两段结构线性无选择，未新增作者未批准的分支；SC001 两条路线的专属事实（听雨录音、补标签）均未出现。
- 后续可把 SC002 作为 S1 九篇盲评的候选素材，但**不作为 S1 正式评分**，也未预填 `evaluations/blind_scores.csv`。
