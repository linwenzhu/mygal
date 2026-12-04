# 临时 Ren'Py 8.6.2 切换实验（test_only）

目的：用**独立临时工程**验证 6 种表情在同一固定站位、同一尺寸下连续切换是否跳动/遮挡，以及中文对白布局。**没有修改正式游戏代码、没有改冻结集成包。**

- 工程来源：Ren'Py SDK 示例工程 `F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\the_question` 复制到 `F:\MyGal-AI\work\w11-experiment\renpy\w11_sprite_test`（临时目录，不入库），删除原脚本资源，只保留 GUI 框架。
- 中文字体：`C:\Windows\Fonts\simhei.ttf` 复制到工程 `game/fonts/`，`gui.rpy` 的 text/name/interface 字体改为 `fonts/simhei.ttf`。
- 站位：`transform w11_stand: xalign 0.5, yalign 1.0, zoom 0.85`，所有表情使用同一 transform 与同一 500×760 画布；窗口 1280×720（截图输出 1600×900 物理分辨率）。
- 流程（`script.rpy`）：C 组 6 表情逐帧切换 → 中文对白 → 回切 natural/surprised → A 组 6 表情对照 → 中文对白 → **B 组原生 VNCCS 6 表情对照 → 中文对白 → 回切** → `renpy.quit()`。每帧由 `renpy.screenshot()` 自动截图。
- 结果：25 张截图（`screenshots/`，A/C 首版 16 张 + 原生 B 9 张）；表情帧的渲染 bbox：A/C 为 `[529, 93, 1068, 899]`，**B 也为 `[529, 93, 1068, 899]`（1 个唯一值，无跳动）**；`c_01`/`b_01` 与循环回来的 `c_08`/`b_08` 像素级相同；中文名框与对白正常换行（见 `c_07_dialogue_zh.png`、`a_07_dialogue_zh.png`、`b_07_dialogue_zh.png`）。
- 注意事项：本工程用 Ren'Py 默认模板的 say screen，对白框背景样式与 MyGal 正式 UI 不同；本实验只验证字体/换行/站位/切换，不代表正式界面观感。
- 分析数据：`../logs/renpy_switch_analysis.json`（含 a/b/c 三路线）；拼版预览：`../previews/renpy_switch_contact_sheet_all.png`（A/B/C 合并）、`../previews/renpy_switch_B_native.gif`（原生 B 切换 GIF）。

复现命令见 `../scripts/README.md`。
