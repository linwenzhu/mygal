# B 组 · 原生 VNCCS 路线记录（未通过 / 依赖阻塞）

结论：**原生 VNCCS 6 表情未产出。** 该版本 VNCCS 的 Step 3 表情流程没有被跑通，原因是缺少外部节点包，而不是配置探针失败；本目录保留了真实提交、运行历史与原始报错，不把普通工作流冒充 VNCCS。

## 已真实验证的原生部分

| 项 | 结果 |
|---|---|
| 安装与注册 | VNCCS 3.4.4，git HEAD `425ecd901deb4e87de067077ce8b0b24ac4a36e0`，21 个 VNCCS 节点在 `/object_info` 注册（见 `../logs/w11_1_environment_evidence.json`） |
| CharacterCreator 真实出图 | `POST /vnccs/preview_generate` 成功，`B_neutral_native_charactercreator_792x1408.png`（792×1408，绿背景），耗时 38.7 s（run1）/ 34.8 s（run2） |
| 复跑一致性 | 同请求同 seed 复跑构图/角色一致，但**非逐像素相同**（mean abs diff 1.3854，max 197），说明该预览管线不保证比特级确定性 |
| 官方 Step 3 节点图 | 官方 `VNCCS_3.2_Step3_CharacterEmotions.json`（3.4 README 仍引用）就是 `EmotionGeneratorV2 → VNCCS_EmotionsGenerator` 两节点；已按其结构重建 API 图并真实提交（`native_emotions_attempt1.graph.json`） |
| 原生表情执行结果 | 节点 404 执行完成，节点 405 `VNCCS_EmotionsGenerator` 抛错：`RuntimeError: Required node 'UltralyticsDetectorProvider' is not available`（见 `../logs/native_emotions_attempt1.log.json` 完整 traceback） |
| 副作用 | VNCCS `ensure_runtime_model` 在报错前自动下载了固定的 `face_yolov8m.pt`（52,026,019 B，SHA256 `717923c1…`），未入库 |

## 依赖缺口（未安装，需作者决策）

| 依赖 | 说明 | 许可 | 体积 |
|---|---|---|---|
| ComfyUI-Impact-Pack | 提供 `UltralyticsDetectorProvider`、`FaceDetailer`（`use_sam=true` 时还需 `SAMLoader`） | GPL-3.0 | GitHub 仓库约 179 MiB + pip 依赖 |
| ultralytics | 检测器推理库（未安装） | AGPL-3.0 | pip 包 |
| face_yolov8m.pt | 固定 revision `53cc19de…`，已自动下载到本地 | apache-2.0 | 52,026,019 B |
| sam_vit_b_01ec64.pth | 仅 `use_sam=true` 时需要，默认关闭 | Apache-2.0（Meta SAM） | 未下载 |

显存：本次实测 Illustrious 管线采样峰值 5.43–5.60 GiB（整卡采样，含桌面）；加装检测器预计再增约 0.3–0.8 GiB，6 GiB 卡需实测确认。

**未安装原因**：W11 任务书要求“若必需新依赖/权重，先报告体积、许可、显存要求并请求作者许可”。本轮无法取得作者许可，故只记录缺口；详细结构见 `environment_gap.json`。

## 文件

- `B_charactercreator_neutral_run1_792x1408.png`、`run2…png`：真实原生 CharacterCreator 输出（整图含内衣上装，test_only、许可待定，公开前需作者确认）
- `B_charactercreator_neutral_headcrop.png`：头部裁切，便于快速查看
- `B_charactercreator_preview.request.json`：实际请求体（character_info + gen_settings）
- `native_emotions_attempt1.graph.json`：实际提交的 Step 3 API 图
- `environment_gap.json`：依赖/许可/体积/报错结构化记录
- 运行日志见 `../logs/native_emotions_attempt1.log.json`、`../logs/native_charactercreator_run1.log.json`、`../logs/native_charactercreator_rerun.log.json`
