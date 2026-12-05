# M24 · 分镜对照准备清单（只准备，不生成）

2026-12-05 · 依据 [M23-R1](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m23_r1_internal_writing.md) §5 · 等待 ChatGPT 正式下发 M24

## 目的

在作者评分/GLM 预算审批期间，把 M24 需要的固定输入、契约、运行时验收和 M21 遗留限制列清。**本轮不生成分镜、不调用模型、不改游戏代码、不开展 M25。**

## 固定输入与既有证据

- M21 V2 报告：[M21_storyboard_v2_acceptance.md](https://github.com/linwenzhu/mygal/blob/feature/m21-storyboard-v2/docs/macos/deepseek/M21_storyboard_v2_acceptance.md)。
- SC001：冻结 `SC001.yaml` 47 行/48 文本选项/两路线；V2 7 镜/68 事件；line 47/47 各一次、46 条文本逐字一致；两路线走 `sc001_end`。
- SC002：35 行；V2 11 镜/52 事件；单路线实机 35/35。
- V2 契约：[contract.md](https://github.com/linwenzhu/mygal/blob/feature/m21-storyboard-v2/evaluations/m21/skills/mygal-storyboard-v2/references/contract.md) 与 [storyboard-schema.md](https://github.com/linwenzhu/mygal/blob/feature/m21-storyboard-v2/evaluations/m21/inputs/storyboard-schema.md)；`schema_version: 2`；shot/line/segment/choice/jump 必须引用冻结源稿。
- Skill：Codex 固定 `mygal-storyboard-v2` / `mygal-storyboard-review`（SKILL/reference hash 见 M21 报告与 upstream lock）；DSH 侧曾 native load 失败并按显式 read fallback，M24 必须重新记录实际 load/read 方式，不能凭自述。
- 工具：Codex `b379fb7` 的编译器/校验器；`m21.py check`、`strict`、`lint`；Ren'Py `8.6.2.26112614`。
- 运行时证据：两路线、存读档、preferences+rollback、逐句真实帧（SC001 76 帧、SC002 35 帧）、真实几何/可见框/中缝/无重叠。

## M21 遗留限制（M24 不得当作已关闭）

1. **素材债**：旧 500×760 表情图 alpha 轮廓一致，但 RGB 是整身/服装变化（A_SMILE 231,662 px；B_UNEASY 195,272；B_SMILE 195,283）；与 `assets.md`“同画布/身体”不符。正式出片前需 Windows 按“仅脸部变化”返工。
2. **审美**：作者未对 SC001/SC002 V2 给 0–100 分；不得宣称视觉审美通过。
3. **音频**：未实听；rain 单次 2.5s 覆盖不到 L022 后“十秒”停顿。
4. **SC002**：单路线，未采集存读档；close_up/dissolve 无中段帧。
5. **动作中间帧**：只有首/尾/抽样帧，未覆盖全部动作中间态。
6. **R1-C 对照**：`preferences_rollback` 有 1 条 legacy 断言失败，不能宣称有效盲评对照；作者只体验 V2 单版本。
7. **素材 Note**：A 缺 uneasy、道具/标签/钟声无素材、夜景亮度读感、离场无走位/关灯等未关闭前，相关镜头不计“视觉通过”。

## M24 执行前检查清单（获批后逐项打勾）

- [ ] 冻结同一短剧本、期望 line/choice ID、路线与结束条件；不在 M24 改台词或分支。
- [ ] 冻结同一素材集与 hash、能力表/事件注册表；列出缺素材替换需求；不改 V2 契约。
- [ ] 固定同一 Skill 版本与同一 prompt/题面；所有候选同条件；记录实际 load/read 和模型身份，不混模型。
- [ ] 只生成两个候选分镜（或任务书指定数量）；每候选一次，不审稿、不润色、不自动重试。
- [ ] `m21.py check` 0 diagnostics；编译 `storyboard.md`/`state_trace.csv` 与场景一致；`strict`/`lint` 通过。
- [ ] Ren'Py 8.6.2.26112614 实机：两路线、存读档、rollback、逐句帧、可见框/中缝/遮挡/表情动机。
- [ ] 音频实听；缺素材/动作中间帧单独列 Note，不并入“视觉通过”。
- [ ] 作者 0–100 总分/备注；映射本地隔离；评分锁定前不揭盲、不排名。
- [ ] 报告 M21 遗留限制与 M24 新差异；不声称正式视觉验收通过，不提前启动 M25。

## 非目标

- 不生成新分镜/新剧本，不调用付费模型，不改 `game/`、`tools/`、公共 schema。
- 不重跑 M21 的 SC001/SC002，不复活 R1-C 盲评。
- M24 的模型、样本数、预算、评分口径等由 ChatGPT 正式任务书确定。
