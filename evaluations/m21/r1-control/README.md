# R1 视觉控制样例与逐句证据（DSH 独立数据，非核心工具）

来源：`feature/m20-r1` `33370b3` 的修复数据与实验工具；固定 runtime 8abf492、Ren'Py 8.6.2.26112614。

## 已验证（真实引擎）

- 三组 SC001 各 35 帧逐句真实截图 + `state.jsonl` 真实 `renpy.get_image_bounds`（A/B/C 各 35 句；本目录只放各 3 张关键帧，完整帧在本地 `.local/m20/repair-r1/evidence/`）。
- 三组 `r1.stay` 4/4、`return_load` 3/3、`save_and_rollback+preferences` 7/7 断言通过（日志 `A/B/C-stay.log` 等）；跨进程存读档、回滚重选、自动/快进覆盖。
- 匿名 R1 入口：v1 两路线+跨进程读档、v2/v3 冒烟通过（日志 `entry-*.log`）。
- 真实几何修正：left/right 500px 立绘 bounds 为 x=284 / 1136，center=710 与 right 重叠；R1 数据已拒绝任何“双人时 center”的站位（B/C 设计原有 center 移动降级为静态并记入 defects）。
- 亲眼查看 A 组 frame-001/020/035：双人左右分离、不遮对白框、夜景切换后站位保持、微笑表情替换未见身体位置跳变（详见 `R1-VISUAL-NOTES.md`）。

## 未完成

- B/C 关键帧只保留未逐张目视；表情自然度仍需作者。
- 核心编译器终态/分支状态断言、逐句完整帧校验由 Codex 接手，本目录不改其代码。

## 目视抽查（本次）

- 已查看 B/frame-020 与 C/frame-035：双人左右分离、无重叠、未遮对白框；C 结尾夜景+微笑表情与站位无异常。A 组 001/020/035 已查看。
- B/C 其余逐句帧未逐张目视；完整帧与 state.jsonl 在分支证据（每句 35 帧）与本地 `.local/m20/repair-r1/evidence/`。
