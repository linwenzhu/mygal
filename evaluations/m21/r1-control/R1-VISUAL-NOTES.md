# R1 实机画面抽查记录（真实 Ren'Py 帧）

工具：Ren'Py 8.6.2.26112614，真实工程 `.local/m20/repair-r1/builds/{A,B,C}/project`，逐句角色回调截图（`m20_visual.rpy`）+ `state.jsonl` 真实 `renpy.get_image_bounds`。

## 已亲自查看的帧（不是脚本推断）

- A/frame-001（SC001_L001）：日间背景，A 左 B 右，两人均完整、无重叠、未遮对白框；下边对话框正常。
- A/frame-020（SC001_L029 附近）：仍双人左右，间距充足；未见位移/缩放异常。
- A/frame-035（SC001_L047 附近）：夜景背景，双人仍在左右固定位，均微笑表情，身体/位置未见跳变，画面无重叠。
- 同一 state.jsonl 记录：lin bounds `[284,320,500,760]`，zhou `[1136,320,500,760]`，两者不相交；`showing=["lin","zhou"]`。
- 截图来自真实引擎逐句回调（`renpy.screenshot`），非静态拼图；帧文件与日志均在 `frames-*/`。

## 仍需人工/后续确认

- B/C 组帧未逐张目视（已保留同样 3 张关键帧与 state.jsonl）；只由 `_m20_ok()` 运行时 bbox 断言与 state 机器检查。
- “表情自然度/是否该在此处换表情”仍需作者审美判断；本记录只说明技术几何与明显跳变检查。
- 旧素材自身表情差分问题见 `evaluations/m21/asset-consistency.md`；R1 数据修复不能替代素材修复。
