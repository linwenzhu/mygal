# B 组 · 原生 VNCCS 路线记录（未通过 / 依赖阻塞 / 等待安装授权）

结论：**原生 VNCCS 6 表情未产出，B 路线按最新审阅调度暂停**。该版本 VNCCS 的 Step 3 表情流程缺外部节点包；本目录保留真实提交、运行历史与原始报错，不把普通工作流冒充 VNCCS。

## 已真实验证的原生部分

| 项 | 结果 |
|---|---|
| 安装与注册 | VNCCS 3.4.4，git HEAD `425ecd901deb4e87de067077ce8b0b24ac4a36e0`，21 个 VNCCS 节点在 `/object_info` 注册（见 `../logs/w11_1_environment_evidence.json`） |
| CharacterCreator 真实出图 | `POST /vnccs/preview_generate` 成功，792×1408、绿背景，耗时 38.7 s（run1）/ 34.8 s（run2）；**按最新审阅要求，原生全身预览不入库，仅保留头部裁切、请求体、日志与头部对照预览** |
| 复跑一致性 | 同请求同 seed 复跑构图/角色一致，但**非逐像素相同**（mean abs diff 1.3854，max 197），说明该预览管线不保证比特级确定性 |
| 官方 Step 3 节点图 | 官方 `VNCCS_3.2_Step3_CharacterEmotions.json`（3.4 README 仍引用）就是 `EmotionGeneratorV2 → VNCCS_EmotionsGenerator` 两节点；已按其结构重建 API 图并真实提交（`native_emotions_attempt1.graph.json`） |
| 原生表情执行结果 | 节点 404 执行完成，节点 405 `VNCCS_EmotionsGenerator` 抛错：`RuntimeError: Required node 'UltralyticsDetectorProvider' is not available`（见 `../logs/native_emotions_attempt1.log.json` 完整 traceback） |
| 副作用 | VNCCS `ensure_runtime_model` 在报错前自动下载了固定的 `face_yolov8m.pt`（52,026,019 B，SHA256 `717923c1…`），未入库 |

## 依赖缺口（已按最新调度核清，**未安装**）

关键修正：VNCCS 需要的两个节点来自**两个不同的包**，不是只装 Impact Pack 就够。

| 节点 | 提供方 | 固定版本/commit | 许可 |
|---|---|---|---|
| `FaceDetailer`（+ 可选 `SAMLoader`） | ComfyUI-Impact-Pack | `9.4` @ `7185cc86a2552fbc2b50f5d1161c8396055474e6` | **GPL-3.0** |
| `UltralyticsDetectorProvider` | **ComfyUI-Impact-Subpack**（上游 README 明确分开安装） | `1.3.6` @ `b4bf952cde06df01eb3deff27d6dc6a9fc9d464a` | **AGPL-3.0** |
| 检测推理库 | ultralytics（PyPI） | `8.4.226`（满足 Subpack `>=8.3.162`） | **AGPL-3.0** |
| 人脸检测器 | `bbox/face_yolov8m.pt`（固定 revision `53cc19de…`） | 已在本地 | apache-2.0 |
| SAM 权重（可选） | `sam_vit_b_01ec64.pth` | **不装**（`use_sam=false` 不需要） | Apache-2.0 |

- 实际 Python 依赖（Impact Pack + Subpack requirements，去重后）：`segment-anything`、`scikit-image`、`piexif`、`transformers`、`opencv-python-headless`、`scipy`、`numpy`、`dill`、`matplotlib`、`ultralytics`。
- 本机已满足 `torch 2.14.1+cu126`、`torchvision 0.29.1+cu126`、`numpy 2.5.4`、`scipy 1.18.1`、`transformers 5.21.0`、`opencv-python 5.1.0.95` 等；pip dry-run 会新增 **23 个包**：**下载 76.4 MiB / 安装 229.1 MiB**（最大项 `polars-runtime-32` 48.9/156.3 MiB），**不会替换 torch/torchvision**。
- 计划跳过 `opencv-python-headless`（5.1.0.95 wheel 47,789,463 B），因为本机 `opencv-python` 已提供 cv2，避免重复安装/覆盖。
- 节点包 checkout 实测约 5.9 MiB（GitHub API 的 178.6 MiB 是含历史的仓库对象大小）；**新模型权重 0 B**（face 检测器已在本地；SAM 375 MB 不下载，需建 `custom_nodes/skip_download_model` 阻止安装脚本自动下载）。
- **总新增磁盘约 235 MiB。**

## 6 GiB 显存风险（授权后首测配置）

VNCCS 默认 `emotion_generation.guide_size=max_size=1536`，FaceDetailer 会把脸部 crop 放大到最高 **1536×1536（≈2.36 MP）**；本机 Illustrious 采样整卡峰值已 5.43–5.60 GiB，默认值很可能 OOM。授权后首测必须把 `guide_size/max_size` 降到 **768**（失败再试 1024 / 640）、batch 1、先只跑微笑。

## 文件

- `B_charactercreator_neutral_headcrop.png`：原生 CharacterCreator 输出的**头部裁切**（按审阅要求不公开全身预览）
- `B_charactercreator_preview.request.json`：实际请求体（character_info + gen_settings）
- `native_emotions_attempt1.graph.json`：实际提交的 Step 3 API 图
- `environment_gap.json`：依赖/许可/体积/兼容性/安装与终止条件的结构化记录（本轮更新）
- `../logs/native_emotions_attempt1.log.json`：完整原始报错与 traceback
- `../logs/native_charactercreator_run1.log.json`、`../logs/native_charactercreator_rerun.log.json`：两次真实出图日志
- `../previews/native_headcrop_run1_vs_run2.png`：两次原生出图的头部对照
- 完整依赖方案（版本/来源/许可/依赖/体积/安装步骤）：`docs/windows/W11_native_dependency_plan.md` 与 `../logs/native_dependency_research.json`

## 当前状态

- **未安装任何新依赖**，未改 ComfyUI/系统权限，未下载 SAM/大模型，未重跑 A/C。
- 等待作者选择：**批准安装并只复测 B**，或 **明确接受 C 作为 S0 替代**。未获授权前 B 保持暂停（见 `docs/windows/W11_native_dependency_plan.md` §7）。
