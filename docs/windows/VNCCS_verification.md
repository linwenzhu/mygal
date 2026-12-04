# VNCCS 安装/调用证据与未完成说明（S0 Windows）

日期 2026-12-04。结论先行：**VNCCS 3.4.4 已安装、CharacterCreator 配置级探针通过，但完整 CharacterCreator→Emotions→抠图管线未跑通，也未产出最终立绘；本轮交付立绘不是 VNCCS 产物，而是同种子 txt2img + u2net。** 不把同种子 txt2img 宣称为局部 inpaint。

## 已完成的证据

| 项 | 证据 |
|---|---|
| 安装 | ComfyUI 自定义节点目录 `F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\custom_nodes\vnccs` |
| 版本 | `pyproject.toml`：`name = "vnccs"`，`version = "3.4.4"`；副本 `docs/windows/evidence/vnccs/pyproject.toml` |
| 依赖安装 | `docs/windows/logs/vnccs-install.txt`：装入 dulwich 1.2.22、imageio-ffmpeg 0.8.2、json-repair 0.64.10、llvmlite 0.50.0、numba 0.68.1、opencv-python 5.1.0.95、pymatting 1.1.16 |
| 模型中心配置 | `docs/windows/evidence/vnccs/control_center.json`（VNCCS Core Models 清单） |
| CharacterCreator 配置级探针 | `docs/windows/logs/vnccs-profile-probe.json`：S0_TEST_A/B 的 `create.ok = true`、`costume.ok = true`，写出 character config（`background_color: green`、emotions 仅 neutral） |
| 生成配置落盘 | `docs/windows/evidence/vnccs/S0_TEST_A_config.json`、`S0_TEST_B_config.json`；原机 `ComfyUI/output/VNCCS/Characters/S0_TEST_A|B/` 仅 config，无 Sprites 图 |

## 未完成 / 限制

- VNCCS CharacterCreator 探针只证明了**配置写入**，`VNCCS/Characters/S0_TEST_*/` 下没有实际 Sprites/Faces/Sheets 图片，说明完整出图没有完成。
- CharacterCreator → Step2 Clothes → Step3 Emotions（局部表情/抠图/透明边界）的完整管线**未验证**，也未用于最终立绘。
- 本轮交付立绘的实际做法：Illustrious txt2img（同角色固定 seed A=77001 / B=77002，仅改表情词）+ u2net 去背 + 共享中性图 alpha 边界。这只能证明同种子外观相近，**不能证明角色身体/构图逐像素一致**，也不等价于 VNCCS 局部编辑。
- 因此：S2 对照中「真正 VNCCS/局部编辑」链路必须另行验证；当前产物不能作为该链路已通过的证据。

## 供作者参考

现有预览（`handoff/windows-s0/previews/`）已交作者判断；若作者判定不合格，再按固定底图做最小局部编辑返工，不重复整批生成。
