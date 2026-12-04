# W11 · VNCCS 同一角色表情差分专项验收（S0 Windows）

2026-12-04（Asia/Shanghai）。执行端：Windows DeepSeek Harness（Flash High）。任务书：`docs/tasks/windows_vnccs_expression.md`（origin/main）。本轮基线分支 `feature/s0-windows-assets` @ `e5259e7`，**未 commit/push、未合并 main、未调用 Codex、未上传任何公开渠道、未覆盖 `handoff/windows-s0/` 与既存 `docs/windows/W01–W07`、W12**。

## 结论先行（按任务书验收分级）

| 分级 | 判定 |
|---|---|
| 原生 VNCCS 实际 6 表情 + 结构/切换 + 指标 + 作者质量审核 | **未通过（外部依赖阻塞，未擅自安装）** |
| 原生失败但独立局部编辑/后处理路线验证成功 | **满足**：C 路线在本地 6 GiB GPU 上真实跑通 6 表情，mask 外 0 变化、alpha 差异 0、锚点偏移 0 |
| 两者都不行 | 不适用 |

**综合结论：一致性技术可行；VNCCS 原生表情路线未通过，需要作者/ChatGPT 决策是否授权安装 ComfyUI-Impact-Pack 后重跑原生，或接受 C 作为 S0 的替代方案。** 本专项不能默认结项，也不能宣称 VNCCS 原生通过；作者审美/质量审核全部待填（Agent 未代评）。

## 1. W11.1 真实环境、上游流程与实际生成证据

### 1.1 版本与注册

| 项 | 实测值 | 证据 |
|---|---|---|
| ComfyUI | 0.47.0，Python 3.12.10，torch 2.14.1+cu126 | `logs/w11_1_environment_evidence.json` |
| VNCCS | **3.4.4**，git HEAD `425ecd901deb4e87de067077ce8b0b24ac4a36e0`（2026-12-02，MIT） | 同上；`git -C custom_nodes/vnccs log -1` |
| 注册节点 | 21 个 VNCCS/Emotion 节点在 `/object_info` 注册：`EmotionGeneratorV2`（VNCCS Emotion Studio）、`VNCCS_EmotionsGenerator`、`VNCCS_CharacterGenerator`、`VNCCS_ClothesGenerator`、`VNCCS_CharacterCloneGenerator`、`VNCCS_ControlCenter`、`VNCCS_Pipe`、`VNCCS_PoseManager`、`VNCCS_BackgroundGenerator/Creator`、`VNCCS_AdditionalPoses(Generator)`、`VNCCS_CGCreator`、`VNCCS_MaskExtractor`、`VNCCSChromaKey`、`VNCCS_QWEN_Encoder`、`VNCCS_Flux_Klein_Encoder`、`VNCCS_WorldMirrorV2*`、`VNCCSSamplerSchedulerPicker`、`VNCCSStylePreviewTest` | 同上 |
| 上游 Step 3 工作流 | 3.4 README 仍引用 `VNCCS_3.2_Step3_CharacterEmotions.json`；其真实结构就是 `EmotionGeneratorV2 → VNCCS_EmotionsGenerator` 两节点 | `custom_nodes/vnccs/workflows/`、README「Step 3: Character Emotions」 |
| GPU | RTX 3060 Laptop 6144 MiB，驱动 561.09 | `system_stats`/nvidia-smi |
| RAM | 17,023,950,848 B（≈15.9 GiB） | `system_stats` |

### 1.2 模型中心组件与已装权重

- VNCCS 模型中心（`control_center.json`）：9 个主模型、4 个 CLIP、5 个 VAE、13 个 LoRA。Illustrious 类 checkpoint 有 `ILFlatMix`、`Newgrounds Mix v2.0`、`WAI Illustrious SDXL v1.70`；另有 Flux Klein 9B、MiniMax H3、Qwen Image 2.1（QI2）与 Anima Base 组件。
- **本机实际安装并用于本专项的权重**（其余模型中心组件未下载）：

| 用途 | 文件 | 大小 | SHA256 |
|---|---|---|---|
| 生成 checkpoint | `Illustrious-XL-v0.1.safetensors` | 6,938,040,760 B | `3e15ba00387db678ab4a099f75771c4f5ac67fda9e7100a01d263eaf30145aa9`（与 HF OnomaAIResearch LFS 一致，见 W06） |
| 去背 | `u2net.onnx` | 175,997,641 B | `8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491` |
| 原生表情流程检测器 | `models/ultralytics/bbox/face_yolov8m.pt` | 52,026,019 B | `717923c19b3f4bbf5250b728f1fa6b2cb72a33aed1d236ea9caf0e21ad943e5f`（VNCCS 固定 revision `53cc19de…` 自动下载，未入库） |

### 1.3 实际生成证据（native CharacterCreator，真实出图）

`POST /vnccs/preview_generate`（VNCCS CharacterCreator 原生入口）用 `B_preview.request.json`（角色 S0_TEST_B，Illustrious，seed 12042026，26 steps，CFG 5.5，euler_ancestral/normal，614 target）真实产图：

| 运行 | 输出 | 尺寸 | 耗时 | 说明 |
|---|---|---|---|---|
| run1 | `B_vnccs/B_charactercreator_neutral_run1_792x1408.png` | 792×1408 | 38.721 s | 真实绿背景立绘，非配置探针 |
| run2（复跑） | `B_vnccs/B_charactercreator_neutral_run2_792x1408.png` | 792×1408 | 34.842 s | 同请求同 seed：构图/角色一致，**非逐像素相同**（全图 mean abs diff 1.3854，max 197） |

说明：CharacterCreator 出图是**整张新画**，不是表情差分；本专项把它作为「VNCCS 原生能真实出图」的证据与 B 组底图来源，**没有把它当作 6 表情结果**。

### 1.4 原生 Step 3 情绪流程：真实提交与原始错误

按官方两节点工作流重建 API 图（`handoff/vnccs-s0-experiment/B_vnccs/native_emotions_attempt1.graph.json`），输入：角色 `S0_TEST_B`（把真实 CharacterCreator 绿背景图放为 `Sprites/Casual/Neutral/pose_01.png`，角色档案与出图请求对齐）、`Illustrious`、seed 77002、表情 `smile/laughing/angry/sad/surprised`、默认 `emotion_generation` 配置。真实提交 `/prompt`，13.04 s 后服务器报错：

```
node 405 VNCCS_EmotionsGenerator: RuntimeError: Required node 'UltralyticsDetectorProvider' is not available
```

完整 history/traceback：`logs/native_emotions_attempt1.log.json`。原因是 VNCCS 3.4.4 的 `VNCCS_EmotionsGenerator._run_emotion_generation_one()` 通过 `_call_comfy_node("UltralyticsDetectorProvider"/"FaceDetailer")` 调用 **ComfyUI-Impact-Pack** 节点，而本机只装了 VNCCS（`custom_nodes/` 下仅 `vnccs`），`/object_info` 中 `UltralyticsDetectorProvider`、`FaceDetailer`、`SAMLoader` **均不存在**。VNCCS 的 `requirements.txt` 未声明这一节点依赖。

**依赖报告（未安装，等作者许可）**：

| 依赖 | 用途 | 许可 | 体积 | 备注 |
|---|---|---|---|---|
| ComfyUI-Impact-Pack | `UltralyticsDetectorProvider`、`FaceDetailer`（`use_sam=true` 另需 `SAMLoader`） | GPL-3.0 | GitHub 仓库约 179 MiB + pip 依赖 | 需重启 ComfyUI |
| ultralytics | 检测器推理 | AGPL-3.0 | pip 包 | 未安装 |
| face_yolov8m.pt | 固定人眼检测器 | apache-2.0 | 52,026,019 B | VNCCS 已自动下载到本地，未入库 |
| sam_vit_b_01ec64.pth | 仅 `use_sam=true` | Apache-2.0 | 未下载 | 默认关闭，可不装 |

显存：本专项实测 Illustrious 采样峰值整卡 5.43–5.60 GiB；装检测器预计再增约 0.3–0.8 GiB，6 GiB 卡需实测。按 W11 任务书「若必需新依赖/权重，先报告体积、许可、显存要求并请求作者许可」，**本轮未安装**，故 B 组原生 6 表情结果为「阻塞」，不是「失败于算法」。

## 2. W11.2 对照实验设置

固定测试角色 **CHR_TEST_B / S0_TEST_B**（同前面 S0 的 B 组角色：短深蓝发、绿眼、卡其风衣、黑高领、蓝牛仔）。所有组统一：640×960 生成画布 → 共享 alpha → 500×760 RGBA bottom-center 导出；同 checkpoint、同 seed 77002、26 steps、CFG 5.5、euler_ancestral/normal、同负向词；表情集合 = 自然（底图）、微笑、大笑、生气、悲伤、惊讶。

| 组 | 实际做法 | 状态 |
|---|---|---|
| A | 同种子 txt2img 全重绘，仅改表情词。natural/smile 复用既有 raw（`B_neutral_final.png`/`B_smile_final.png`），新生成 laugh/angry/sad/surprised | **6/6 完成** |
| B | 原生 VNCCS Step 3（CharacterCreator→EmotionsGenerator） | **阻塞**：缺 Impact-Pack，未产出；没有用普通工作流冒充 |
| C | 仅因 B 不可用而做：固定中性底图 + 预定义脸 mask + 普通 ComfyUI masked inpaint + 固定底图合成 | **6/6 完成**（自然=底图，其余 5 种真实 inpaint） |

### A 组

- 复用：natural = `raw/B_neutral_final.png`、smile = `raw/B_smile_final.png`（与已交付 `zhou-neutral.png`/`zhou-smile.png` 逐像素相同，已验证）；额外 uneasy 复用样本存在但不在六表情集内。
- 新生成 4 张：laugh/angry/sad/surprised（prompt 见 `logs/A_*.record.json`）。产出 `A_same_seed/A_*.png` 与 `raw640/` 原始分辨率。
- 去背与共享 alpha：`u2net.onnx` 对固定底图算一次 alpha（feather 2），所有 A 图共用；复算 `B_neutral_final → remove_bg` 与已交付 `zhou-neutral.png` **逐像素相同**，证明 alpha 与旧素材一致。

### C 组（普通 ComfyUI，不冒充 VNCCS）

- 预定义 mask：在**生成前**于 640×960 固定坐标系定义脸部圆角矩形（258,134–388,286，圆角 34），覆盖眉/眼/鼻/嘴与有限面颊；膨胀 12 px、羽化 sigma 10，保存原始/膨胀/羽化/ComfyUI 输入/叠加可视化与 `mask_definition.json`。**生成后未扩大 mask 掩饰漂移。**
- 工作流：`ImageCrop`（固定 200,80–456,336 脸区）→ `ImageScale` 3×（768×768）→ `VAEEncode` + `SetLatentNoiseMask`（只在固定 mask 内加噪）→ KSampler（denoise：smile 0.72、laugh 0.78、其余 0.75）→ `VAEDecode` → 缩回 → 固定底图按羽化 mask 合成 → 共享 alpha → 500×760。
- 失败/调整过程如实保留（`workflows/attempts/`、`logs/attempts/`、`previews/attempts/`）：
  1. 全画布 `VAEEncodeForInpaint` denoise 0.55：出图但脸部整体变暗发闷（脸颊均值 RGB≈(250,216,186)→(154,125,96)），不可用；
  2. 2× 脸 crop + `VAEEncodeForInpaint` denoise 0.60：`VAEEncodeForInpaint` 会把 mask 区域先压成 0.5 灰再编码，denoise<1 时输出一块平灰脸，不可用；
  3. 2× crop + `SetLatentNoiseMask` denoise 0.65：身份保住但表情太弱；denoise 0.80（2×）：脸部出现发带/五官崩坏；
  4. 3× crop + `SetLatentNoiseMask` denoise 0.72/0.75/0.78：最终采用，6 表情可用。
- 透明导出：500×760 RGBA，bottom-center（alpha bbox 底部为最后一行、水平中心与底图一致），保留 640×960 原始母版（`raw640/`）与 ComfyUI 原始 crop 输出（`raw_comfy_crop/`）。
- **B 与 B+ 的区分**：B 原生无输出，故没有 B_composited 产物，也没有把 C 的结果标成 B。

## 3. W11.3 一致性与质量指标

指标在固定 640×960 坐标系、按可见像素（alpha>0）计算；“mask 外”分别对**预定义原始脸部 mask** 与**实际羽化编辑边界**统计。完整逐表情数据见 `metrics.csv`。

| 组 | mask 外可见像素 RGB 变化（羽化编辑边界外） | 同项（严格原始脸 mask 外） | mask 外 MAE | alpha 差异像素 | bbox 偏移 | 底部锚点偏移 | 编辑带内变化 |
|---|---|---|---|---|---|---|---|
| A 6 表情 | **99.989–99.997%** | 99.989–99.997% | 18.80–33.30 | 0 | 0 | 0 | 99.98–100% |
| C 6 表情 | **0.0000%** | 6.15–6.30% | 0.0 / 0.59–0.71 | **0** | **0** | **0** | 99.79–99.97% |

- C 的 500×760 导出 alpha bbox 与底图完全一致：`[80, 0, 418, 759]`，导出底部锚点偏移 0、水平中心偏移 0、导出 alpha 差异 0。
- C 对严格原始脸 mask 的 6.15–6.30% 变化全部落在生成前已定义的 12 px 膨胀环内（MAE 0.59–0.71，属预定编辑带，不是身体漂移）；对实际编辑边界外为 0.0000%。
- mask 覆盖率：原始 3.09%、膨胀后 4.30%、羽化带 7.11%（占 640×960）。
- **A 组**指标证明同种子整图重绘会造成全身级变化（99.99% 可见像素都在变），与已交付 S0 立绘的性质一致；这不能当作局部表情差分通过。
- 质量观察（技术层面，供作者判断，不代评）：C 组身体/服装/姿态/画布/alpha 与底图完全一致，六种表情可区分；局部合成在肤色调不一致处可能留下轻微羽化边界；A 组六图之间身体、衣纹、手部、头部大小均有可见漂移。**审美、遮罩痕迹可接受度与是否通过由作者填写 `blind_scores.csv`。**
- 生成预览：`previews/fullbody_A_vs_C.png`、`previews/face_zoom_A_vs_C.png`、`previews/diff_heatmap_A.png`、`previews/diff_heatmap_C.png`、`previews/switch_A_same_seed.gif`、`previews/switch_C_inpaint.gif`。
- 盲评：`previews/blind/pair_<emotion>.png`（仅 S1/S2 随机标签，映射在 `logs/blind_mapping.csv`），`blind_scores.csv` 只留作者填写栏位，**Agent 未评任何分数、未判通过**。

## 4. W11.4 运行、资源与复现

逐次记录（分辨率/seed/prompt/负向词/模型/工作流/耗时/GPU/RAM/成功失败）见 `logs/*.record.json` 与 `logs/*.log.json`（含服务器完整 history）。

| 运行 | 耗时 | GPU 峰值（整卡采样） | RAM 峰值（整机采样） | 结果 |
|---|---|---|---|---|
| 原生 CharacterCreator run1 / run2 | 38.72 s / 34.84 s | — / — | — / — | 成功（792×1408） |
| 原生 Step 3 表情尝试 | 13.04 s | — | — | 失败：缺 `UltralyticsDetectorProvider` |
| A laugh / angry / sad / surprised | 19.18 / 21.07 / 21.08 / 21.12 s | 5483–5596 MiB | 13,882–14,481 MiB | 4/4 成功 |
| C smile / laugh / angry / sad / surprised | 17.18 / 17.10 / 17.12 / 17.08 / 16.07 s | 5480–5573 MiB | 13,843–13,992 MiB | 5/5 成功 |
| C smile 复跑（同配置） | 17.18 s | 5573 MiB | 13,898 MiB | **与原结果逐像素相同（0/65536 像素差异）** |
| 导出+指标+预览（u2net CPU + 12 张 500×760 + 图表） | 9.3 s | — | — | 成功 |
| Ren'Py 实机切换（16 张截图） | ≈17 s | — | — | 成功 |

- 耗时拆分：ComfyUI 冷启动首跑（checkpoint 首次加载）26.7 s；模型常驻后的热跑 16–21 s（A 19.2–21.1 s、C 16.1–17.2 s），即同一 checkpoint 加载约 5–10 s、单次采样+解码约 10–17 s；导出（u2net CPU alpha + 12 张 500×760 + 全部图表）9.3 s；RenPy 启动+16 截图 ≈17 s。
- GPU：nvidia-smi 0.5 s 整卡采样（含桌面/其他进程），非 torch 峰值；RAM：`GlobalMemoryStatusEx` 0.5 s 整机采样。采样序列在每份 `*.log.json` 的 `samples` 字段。
- 复现：见 `handoff/vnccs-s0-experiment/scripts/README.md`。关键固定参数：checkpoint/`u2net` 哈希、seed 77002、26 steps、CFG 5.5、euler_ancestral/normal、统一负向词；不保证跨机器逐像素确定（本机同配置微笑复跑逐像素一致，但原生 CharacterCreator 复跑不一致）。
- Ren'Py：独立临时工程（SDK 8.6.2 `the_question` 复制，非正式游戏），6 表情固定站位/同尺寸连续切换 + 中文对白。结果：表情帧渲染 bbox 全部为 `[529,93,1068,899]`（1 个唯一值，无跳动；A/C 均如此），`c_01_natural` 与循环回 `c_08_loop_natural` 像素级相同，中文正常渲染换行（simhei）；对白框覆盖下半身、不遮脸，未发现站位跳动或表情切换遮挡（截图见 `c_07_dialogue_zh.png`）。截图 16 张在 `renpy_test/screenshots/`，分析在 `logs/renpy_switch_analysis.json`。

## 5. 失败、限制与待决策

1. **原生 VNCCS 表情未通过**：缺 ComfyUI-Impact-Pack（及 ultralytics），需作者批准后安装再跑；license 注意 Impact-Pack 为 GPL-3.0、ultralytics 为 AGPL-3.0，是否可接受需作者/法务判断。
2. C 是**普通 ComfyUI 局部 inpaint + 后处理**，不是 VNCCS；若采用只能作为 S0 临时替代，不能标成「VNCCS 通过」。
3. C 的编辑边界与原始脸 mask 之间有预定膨胀带；若作者要求“严格原始 mask 外 0 变化”，可把编辑 mask 直接声明为原始矩形（但会牺牲边缘融合），本实验按预先保存的羽化边界统计为 0.0000%。
4. 原生 CharacterCreator 整图含内衣上装（模型真实输出）；`test_only`、许可未定，**公开仓库/公开发行前需作者确认**（handoff 中同时给了头部裁切版）。
5. 未做：其它角色批量、服饰/姿态差分、BGM/背景、正式游戏接入；均不在本专项范围。

## 6. 推荐路线（待作者决策）

- **优先**：作者批准安装 Impact-Pack + ultralytics 后，用同一 S0_TEST_B 底图重跑原生 Step 3 六表情，本实验的 mask/指标/盲评/RenPy 工程可直接复用做原生对照。
- **备选**：若短期不接受新依赖，可把 C 路线作为 S0「一致性表情差分」的临时技术方案交作者审；必须继续标注「非 VNCCS 原生」。
- 不建议：继续用 A 组同种子重绘充当表情差分（身体漂移 99.99% 可见像素，指标不合格）。

## 7. 人工审核待填（Agent 未代评）

- [ ] 作者审 `previews/fullbody_A_vs_C.png`、`face_zoom_A_vs_C.png`、`previews/blind/pair_*.png`
- [ ] 在 `handoff/vnccs-s0-experiment/blind_scores.csv` 填 0–100 分、严重缺陷、是否通过
- [ ] 决定：安装 Impact-Pack 跑原生 / 接受 C 作为替代 / 专项阻塞
- [ ] 许可复核：Illustrious 条款、Impact-Pack GPL-3.0、ultralytics AGPL-3.0、face_yolov8m apache-2.0；全部 `license_status: pending`
- [ ] 决定原生 CharacterCreator 预览（含内衣上装）是否允许进入公开仓库/发行

## 8. 本轮产出

- 本报告：`docs/windows/W11_vnccs_expression_acceptance.md`
- 实验交付：`handoff/vnccs-s0-experiment/`（README、`base/`、`A_same_seed/`、`B_vnccs/`、`C_inpaint/`、`masks/`、`workflows/`、`logs/`、`previews/`、`renpy_test/`、`scripts/`、`metrics.csv`、`blind_scores.csv`、`manifest.yaml`、`checksums.sha256`）
- 全部条目 `test_only: true`、`quality_status: generated`、`license_status: pending`；权重/缓存/密钥未入库；文件 SHA256 见 `checksums.sha256`（150 个文件，约 32.8 MB）。
- 未修改/覆盖 `handoff/windows-s0/`、`docs/windows/W01–W07`、W12；未 commit/push；等待主 agent 集成与作者审核。
