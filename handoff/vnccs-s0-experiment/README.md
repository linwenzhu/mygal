# W11 · VNCCS 同一角色表情差分实验（test_only / 许可待核对）

本目录是 W11 专项的隔离实验交付，**不覆盖** `handoff/windows-s0/`、`docs/windows/W01–W07` 与 W12 的既有内容，也不代表作者已批准任何素材。所有条目 `test_only: true`、`quality_status: generated`、`license_status: pending`。

## 一句话结论

- **VNCCS 原生表情流程：未通过（环境依赖阻塞）。** VNCCS 3.4.4 已实装并能通过 `/vnccs/preview_generate` 真实出图（792×1408，同机复跑 34.8 s），但官方 Step 3 的 `VNCCS_EmotionsGenerator` 需要 ComfyUI-Impact-Pack 的 `UltralyticsDetectorProvider` / `FaceDetailer` 节点，本机未安装，节点图实际执行在 13 s 时返回原始错误 `RuntimeError: Required node 'UltralyticsDetectorProvider' is not available`。按 W11 任务书，新依赖需先报告体积/许可/显存并取得作者许可，本轮**未擅自安装**。
- **C 路线（普通 ComfyUI masked inpaint + 固定底图合成）：技术可行。** 6 种表情（自然=底图、微笑、大笑、生气、悲伤、惊讶）全部产出 500×760 RGBA；固定编辑 mask **外**可见像素 RGB 变化 **0.0000%**、alpha 差异 **0**、bbox/底部锚点偏移 **0**。这只是“一致性技术可行”的证据，**不是 VNCCS 原生通过**。
- 作者审美/质量审核：**待填**（`blind_scores.csv` 只留评分栏，Agent 未代评）。

## 目录

| 路径 | 内容 |
|---|---|
| `base/` | 固定中性底图（500×760 RGBA / 640×960 原始与 RGBA 母版） |
| `A_same_seed/` | A 组：同种子 txt2img 全重绘 6 表情 + `raw640/` 原始分辨率 |
| `B_vnccs/` | B 组：原生 VNCCS 真实 CharacterCreator 出图、Step 3 节点图与原始错误、依赖缺口清单；**原生 6 表情未产出** |
| `C_inpaint/` | C 组：固定底图 + 预定义脸 mask 局部 inpaint 6 表情 + `raw640/` 透明母版 + `raw_comfy_crop/` ComfyUI 原始输出 |
| `masks/` | 预定义脸 mask（原始 / 膨胀 / 羽化 / ComfyUI 输入 / 叠加可视化）与 `mask_definition.json`（生成前固定，未事后扩大） |
| `workflows/` | 实际提交的 ComfyUI API 节点图（A、C 最终版，`attempts/` 含失败配置） |
| `logs/` | 环境证据、每次运行记录与服务器 history、GPU/RAM 采样、盲评映射、RenPy 分析、`attempts/` 失败运行 |
| `previews/` | 全身/脸部对照表、差异热图、切换 GIF、RenPy 截图拼版、`blind/` 盲评图对、`attempts/` 失败样例 |
| `scripts/` | 全部可复现脚本与命令说明 |
| `renpy_test/` | 临时 Ren'Py 8.6.2 工程源码与 16 张实机切换截图（独立工程，不改正式游戏） |
| `metrics.csv` | A/C 两组逐表情一致性指标 |
| `blind_scores.csv` | 作者盲评表（随机 S1/S2，分数栏留空） |
| `manifest.yaml` / `checksums.sha256` | 条目元数据与全部文件 SHA256 |

## 三组区别（务必区分）

| 组 | 做法 | 身体/服装一致性 | 是否 VNCCS 原生 |
|---|---|---|---|
| A | 同种子 txt2img 只改表情词（S0 旧方法） | 差：整图重绘，身体/衣纹/手部都会变 | 否 |
| B | VNCCS CharacterCreator + Step 3 EmotionsGenerator | 未产出 | 是，但**被依赖阻塞** |
| C | 固定中性底图 + 预定义脸 mask + 普通 ComfyUI inpaint + 固定底图合成 | 好：编辑 mask 外 0 变化 | 否，普通 ComfyUI 工作流 |

## 关键指标（vs 固定中性底图，640×960 坐标系，可见像素）

| 组 | mask 外可见像素 RGB 变化 | mask 外 MAE | alpha 差异像素 | bbox/底部锚点偏移 | 编辑带内变化 |
|---|---|---|---|---|---|
| A（6 表情） | **99.99%** | 18.8–33.3 | 0 | 0 | ~100% |
| C（6 表情） | **0.0000%**（羽化编辑边界外） | 0.0 | **0** | **0** | 99.79–99.97% |

> 对“严格原始脸部矩形 mask”外的变化，C 为 6.15–6.30%，全部落在**生成前已定义**的 12 px 膨胀环内（MAE 0.59–0.71）；这不是漂移，也不存在事后扩 mask。详见 `masks/mask_definition.json` 与 `metrics.csv`。

## 盲评

`previews/blind/pair_<emotion>.png` 每张只标 `S1`/`S2`，谁是谁的记录在 `logs/blind_mapping.csv`（评审时不要打开）。请在 `blind_scores.csv` 填：`score_0_100`、`severe_defects`、`pass_fail`、`reviewer_notes`。**Agent 不代评分、不自行判通过。**

## 复现

见 `scripts/README.md`。关键前提：ComfyUI 0.47.0 在 `http://127.0.0.1:8188`、checkpoint `Illustrious-XL-v0.1.safetensors`（SHA256 `3e15ba00…`）、`u2net.onnx`、VNCCS 3.4.4 @ `425ecd9`、Ren'Py 8.6.2 SDK。权重不入库。

## 限制 / 待决策

1. 原生 VNCCS 表情路线需要装 ComfyUI-Impact-Pack（GPL-3.0，仓库约 179 MiB）+ `ultralytics`（AGPL-3.0）；`face_yolov8m.pt`（52,026,019 B，apache-2.0）已由 VNCCS 在本次尝试中自动下载到本地 `models/ultralytics/bbox/`，未入库。是否安装新依赖或更换替代路线需作者/ChatGPT 决策，本实验**未安装**。
2. C 组是局部后处理，非 VNCCS；若作者接受为 S0 临时方案，仍需作者审核表情辨识度与遮罩痕迹。
3. 原生 CharacterCreator 预览整图含内衣上装（模型实际输出），`test_only` 且许可未定，**在公开仓库/公开发行前必须由作者确认或改用头部裁切版**。
4. 本目录未做 `git commit`；由主 agent 统一集成。

## 内容敏感性说明（2026-12-04 集成时补充）

- B_charactercreator_neutral_run1_792x1408.png 与 un2 为 VNCCS 原生 CharacterCreator 预览整图，模型真实输出中服装为内衣上装；为控制公开仓库内容，主 agent 集成时**未将这两张整图提交**，仅保留 B_charactercreator_neutral_headcrop.png（头部裁切）与原始错误/日志。完整整图保留在本地工作区，作者如需查看再行提供。
- 因此 checksums.sha256 已移除这两行；其余条目仍全部校验通过。

