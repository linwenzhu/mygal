# M20-R1 交接（DSH 侧，2026-12-05）

状态：**进行中的确定性演出修复数据与实验工具，已停止继续修改共同渲染器/编译器/Skill**（按 M21-D：核心工具移交 Codex）。本目录只作为交接与证据，不代表视觉验收通过。

## 已完成

- `tools/repair_scene_v2.py`：把 M20 三组 SC001 scene.yaml 修为显式状态数据（段首双人状态、去重、禁用绝对动画、表情仅对可见角色、双 center 冲突消解、背景前置），原始 M20 YAML 不改。
- `tools/render_scene_v2.py`：基于旧 `render_scene.py` 的最小安全渲染补丁（expression 不得隐式创建角色、动画仅允许加性角色动画）。
- `tools/staging_check.py`：用真实 sprite alpha bbox + slot transform 做静态双路线模拟，检查重叠/出界/分支汇合状态一致；负例待补进 tests。
- `tools/build_r1.py`：构建三组隔离工程 + R1 匿名入口（映射在 `.local/m20/repair-r1/anonymous/map.local.json`，gitignore）。
- 产出：`state/{A,B,C}-SC001-r1.yaml`、`state/*-state-trace.csv`、`defects.csv`、`evidence/*-struct.txt`、`evidence/frames-A/`（A 组 stay 路线逐句真实帧 + `state.jsonl` 真实 bounds）。
- 实测：A/B/C 三组均 lint 0、strict 48/48、scene.yaml `validate_storyboard` 通过、`validate_assets` 10 项通过；A 组 `r1.stay` 4 断言通过并捕获 35 个真实逐句帧（bounds 记录显示 lin/zhou 无重叠）。
- 已确认关键真实几何：Ren'Py 下 slot_left/right 的 500 宽立绘 bounds 为 x=284/1136（非 384/1536），`center` 为 710，center 与 right 会重叠——旧 staging 模型需按 Ren'Py 实际 xalign 语义校正（Codex 接手）。

## 未完成 / 未验证

- B/C 组的 Ren'Py 测试、逐句帧与匿名入口实测未跑完（工具与工程已生成）。
- 负例（双 center、隐藏角色重显、错误表情角色、背景换后丢人、动画位移残留、分支串场）尚未落成自动测试。
- 素材自身表情跳变尚未量化/分离（见 M21-D 素材一致性报告）。
- 旧 `render_scene.py` 的绝对动画语义只是数据层绕过，不是核心编译器修复。
- R1 匿名入口未构建最终试玩包、未做两路线+跨进程读档复测。

## 交接路径

- 原始 M20 九份与工具：`evaluations/m20/`（fixed 7eb7eb5）；旧工具 `evaluations/m20/tools/`。
- 本交接：`evaluations/m20/repair-r1/`；本地构建/匿名入口在 `.local/m20/repair-r1/`（不入库）。
- 复现：`uv run --locked python evaluations/m20/repair-r1/tools/build_r1.py --runtime .local/m20/runtime --out .local/m20/repair-r1/builds --work evaluations/m20/repair-r1`。
- 已知未解决问题与最小证据：`UNRESOLVED.md`。
