# M21 · MyGal 分镜 Skill V2 与实机验收（DSH）

本分支以 Codex M21-C `b379fb7e07acc1bf68686071749b81969a1cd38e` 为祖先：Codex 提供 P0 共同演出层/编译器/校验器与两套 Skill（`tools/`、`skills/`、`tests/`、`fixtures/`、`HANDOFF.md`，未改动）；DSH 独立完成 V2 使用、创作、独立审查、实机验收与作者试玩准备。

## 本轮产出

- `SC001/v2/`：7 镜/68 事件；`emotional-beats.md`、`scene.yaml`、`storyboard.md`、`state_trace.csv`、`asset_requests.yaml`、`run.json`、`notes.md`、`review-1.md`、`review-2.md`、`scene-round1.yaml`（修订前快照）。
- `SC002/v2/`：11 镜/52 事件；同规格设计/检查/两轮审查/修订；`review-1.md`、`review-2.md`。
- `evidence/dsh/SC001-v2/`、`SC002-v2/`：真实 Ren'Py 8.6.2.26112614 逐句帧抽样、lint/path/save/load 日志；完整帧在本地。
- `evidence/dsh/playtest.md`：V2 单版本、SC002、内部 V2 vs R1-C 对照入口与限制（映射本地 gitignore）。
- `inputs/`、`r1-c/`、`r1-control/`、`m19-anonymous/`、`m20-handoff/`、`asset-consistency.md`、`asset-hashes.csv`：M21-D 独立准备与证据。
- `metrics.csv`、`blind_scores.csv`；验收报告 `docs/macos/deepseek/M21_storyboard_v2_acceptance.md`。

## 状态

- SC001 V2 技术通过：0 Blocker/0 Major（独立审查两轮），strict 48、lint、两路线、存读档、回滚/auto 通过；已知 2 Minor（rain 时长、旧素材整身差分）。
- SC002 V2 技术通过：0 Blocker/0 Major；单路线 path1 35/35；未采集存档/读档。
- 不宣称审美通过/表情视觉通过（素材债）；R1-C 对照入口有 1 条遗留测试断言失败，作者仅体验 V2 单版本。
- M22-D 见独立分支 `feature/m22-dsh-eval`；四模型真实调用仍 blocked。
