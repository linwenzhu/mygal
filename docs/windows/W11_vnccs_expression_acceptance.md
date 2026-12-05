# W11 · VNCCS 同一角色表情差分专项验收（S0 Windows）

2026-12-04 → 2026-12-05（Asia/Shanghai）。执行端：Windows DeepSeek Harness（Flash High）。任务书：`docs/tasks/windows_vnccs_expression.md`（origin/main）。基线分支 `feature/s0-windows-assets`（首版实验由主 agent 集成提交 `f35ada0`/`2c3355b`；本轮原生 B 复测与交付在本工作区完成，**按最新指令未 commit/push**）。最新审阅：origin/main `56eea48`（`docs/reviews/2026-12-04-s0-w11-w12-m19.md`）。**未合并 main、未调用 Codex、未上传公开渠道、未覆盖 `handoff/windows-s0/` 与既存 `docs/windows/W01–W07`、W12。**

## 0. 最新状态（作者批准安装依赖后，2026-12-05）

- 作者明确「批准安装」后，已按获批方案安装并固定：**ComfyUI-Impact-Pack 9.4 @`7185cc86a2552fbc2b50f5d1161c8396055474e6`（GPL-3.0）** + **ComfyUI-Impact-Subpack 1.3.6 @`b4bf952cde06df01eb3deff27d6dc6a9fc9d464a`（AGPL-3.0）** + **ultralytics 8.4.226（AGPL-3.0）** 等 23 个 pip 包；用本地 wheel 离线安装，**torch 2.14.1+cu126 / torchvision 0.29.1+cu126 未被替换**；创建 `custom_nodes/skip_download_model`，**未下载 SAM（375 MB）/SeedVR2/Z-Image（18.96 GB）**；ComfyUI 重启后 `FaceDetailer`、`UltralyticsDetectorProvider`、`SAMLoader` 已在 `/object_info` 注册。安装证据：`handoff/vnccs-s0-experiment/logs/native_dependency_install.json`。
- **原生 VNCCS 表情已真实跑通：6 种 = natural（原生 792×1408 底图）+ smile/laugh/angry/sad/surprised（原生生成）**。使用 VNCCS 3.4.4 官方 Step 3 两节点图（`EmotionGeneratorV2 → VNCCS_EmotionsGenerator`），固定底图/seed 77002，`guide_size/max_size=768`（6 GiB 适配）。逐次耗时 66.24 s（smile 单张）与 142.91 s（4 表情一次任务），GPU 整卡峰值 5528/5595 MiB，RAM 峰值 14.6/14.9 GiB。
- 结构/一致性/切换技术验证通过：原生 5 张生成图相对原生底图，**配置的原生 detailer 编辑区域外 RGB 变化 0.0000%**，C 路线同款膨胀+羽化编辑边界外 0.028–0.031%，alpha 差异 5.0–5.3k px（原生 matte 边界重键），alpha bbox/底部锚点偏移 0；Ren'Py 8.6.2 临时工程 6 表情连续切换无跳动、中文对白正常。
- **仍待作者质量审核**：原生输出在部分发丝边缘有青色/绿色 fringe 与轻微 matte 边界，B+（后处理降 fringe）仅为变体；**未获作者审图与许可复核前，不能标「原生通过」**。

## 1. 结论先行（按任务书验收分级）

| 分级 | 判定 |
|---|---|
| 原生 VNCCS 实际 6 表情 + 结构/切换/指标 + 作者质量审核 | **已真实生成 6/6；结构、一致性、切换通过；作者质量审核待填 → 尚未判定「原生通过」** |
| 原生失败但独立局部编辑/后处理路线验证成功 | 原生已跑通，本行不再触发；C 作为对照保留（技术可行，非原生） |
| 两者都不行 | 不适用 |

**综合结论：原生 VNCCS 表情路线在 6 GiB 本地环境已真实跑通，技术指标与 Ren'Py 切换通过；剩余门禁是作者审美/质量审核与许可复核（Impact-Pack GPL-3.0 / Subpack+ultralytics AGPL-3.0）。未代评、未自动批准。** C 路线（普通 ComfyUI 局部 inpaint + 固定底图，非 VNCCS）继续作为对照/备选保留。

## 2. W11.1 真实环境、依赖安装与原生生成证据

### 2.1 环境与注册

| 项 | 实测值 |
|---|---|
| ComfyUI | 0.47.0，Python 3.12.10，torch 2.14.1+cu126，CUDA 可用 |
| GPU / RAM | RTX 3060 Laptop 6144 MiB（驱动 561.09）/ 17,023,950,848 B（≈15.9 GiB） |
| VNCCS | 3.4.4，git HEAD `425ecd901deb4e87de067077ce8b0b24ac4a36e0`（MIT） |
| 注册节点 | 安装后 `/object_info` 共 1334 个节点；VNCCS 21 个 + Impact Pack/Subpack 的 `FaceDetailer`、`UltralyticsDetectorProvider`、`SAMLoader` 均存在 |
| VNCCS 表情依赖 | VNCCS `requirements.txt` 未声明节点依赖；实际需要 Impact Pack（`FaceDetailer`）+ Impact Subpack（`UltralyticsDetectorProvider`）两个包 |

### 2.2 获批安装记录（作者授权后执行）

| 项 | 结果 |
|---|---|
| 节点包 | Impact-Pack `9.4` @`7185cc86a2552fbc2b50f5d1161c8396055474e6`；Subpack `1.3.6` @`b4bf952cde06df01eb3deff27d6dc6a9fc9d464a`（shallow clone，HEAD 与固定 commit 一致） |
| pip 包 | 离线 wheel 安装 23 包（ultralytics 8.4.226、scikit-image 0.26.0、matplotlib 3.11.2、segment-anything 1.0、piexif、dill、polars 2.2.0 等）；**实测下载 76.4 MiB / 安装 229.1 MiB** |
| torch 影响 | **未替换**（dry-run 与实际安装均确认；仍 2.14.1+cu126 / 0.29.1+cu126） |
| 模型下载 | 创建 `custom_nodes/skip_download_model`；**未下载 SAM 375 MB**；`face_yolov8m.pt`（52,026,019 B，SHA256 `717923c1…`，apache-2.0）此前已由 VNCCS 自动下载；**未下载 SeedVR2 / Z-Image / qwen_3_4b 等大模型** |
| 许可 | Impact-Pack GPL-3.0；Subpack AGPL-3.0；ultralytics AGPL-3.0；face detector apache-2.0；均 `license_status: pending`，需作者/法务复核 |
| 持久化证据 | `handoff/vnccs-s0-experiment/logs/native_dependency_install.json`、`logs/native_dependency_pip_install.log`、`work/w11-deps/wheels/`（本地 wheel 缓存，不入库） |

### 2.3 原生 CharacterCreator 出图与透明底图

- `POST /vnccs/preview_generate` 真实出图 792×1408 绿背景（run1 38.72 s / run2 34.84 s；同请求同 seed 非逐像素一致，mean abs diff 1.3854）。按审阅要求整图不入库，仅头部裁切 `B_vnccs/B_charactercreator_neutral_headcrop.png` 与头部对照 `previews/native_headcrop_run1_vs_run2.png`。
- VNCCS 情绪流程需要 **RGBA 源立绘**；用 VNCCS 自身 `VNCCSChromaKey` 节点（screen_matte/straight_rgba，非外部 u2net）把原生底图转为透明源：792×1408 RGBA，背景 alpha=0 536,938 px、部分透明 9,703 px。工作流 `workflows/B_native_source_rgba.api.json`。

### 2.4 原生 Step 3 表情流程（真实执行）

官方 Step 3 工作流就是 `EmotionGeneratorV2 → VNCCS_EmotionsGenerator` 两节点。实际提交的 API 图（`workflows/B_native_*.api.json`）参数：Illustrious-XL-v0.1、seed 77002、26 steps、CFG 5.5、euler/normal、角色 S0_TEST_B/Casual、`guide_size=max_size=768`（VNCCS 默认 1536，6 GiB 下需降低）、batch 1、`use_sam=false`。

| 运行 | 内容 | 耗时 | GPU 峰值（整卡） | RAM 峰值 | 结果 |
|---|---|---|---|---|---|
| 原生 attempt0 | smile，源为 RGB 绿背景（未转 RGBA） | 69.29 s | 5458 MiB | 14,630 MiB | 成功但输出 alpha 全 255（资产不可直接透明使用），保留为过程证据 |
| 原生 attempt1（最终） | smile（RGBA 源） | 66.24 s | 5528 MiB | 14,844 MiB | **成功**，透明 sprite |
| 原生 attempt1（最终） | laugh+angry+sad+surprised 一次任务 | 142.91 s | 5595 MiB | 14,918 MiB | **4/4 成功** |
| 原生 attempt2（未采用） | 5 表情，增强 despill/matte 参数 | 118.59 s | — | — | 成功但 fringe 无改善、编辑边界外变化反而增大（0.43–0.54%），**不采用**，保留证据 |

产出（`Sprites/Casual/<emotion>/sprite_<emotion>_0001.png` 与 `Faces/...`、`cache/.../emotion_000N_bg_remove_01.png`）已复制为 `B_vnccs/raw792/`、`B_vnccs/faces/`、`B_vnccs/native_stages/`；逐次日志/记录见 `logs/B_native_*.log.json|record.json`。

## 3. W11.2 对照实验设置

固定测试角色 **CHR_TEST_B / S0_TEST_B**（短深蓝发、绿眼、卡其风衣、黑高领、蓝牛仔）。表情集合 = 自然（基准）、微笑、大笑、生气、悲伤、惊讶。

| 组 | 实际做法 | 状态 |
|---|---|---|
| A | 同种子 txt2img 全重绘（natural/smile 复用既有 raw，其余新生成），u2net 去背 + 共享 alpha + 500×760 | 6/6（A 组首版已完成，本轮未重跑） |
| B | **原生 VNCCS 3.4.4 Step 3**：固定原生 792×1408 底图 + VNCCS 原生表情/脸部编辑（Impact Pack FaceDetailer），`guide_size/max_size=768`、seed 77002 | **6/6 已真实跑通**（natural=原生底图，5 张生成） |
| B+ | 对 B 原生输出做绿色 fringe despill 的普通后处理（仅头部区域），**非原生** | 5 张变体，供作者对比 |
| C | 普通 ComfyUI 局部 inpaint + 固定底图合成（预定义脸 mask，非 VNCCS） | 6/6（首版已完成，本轮未重跑） |

**注意底图差异**：A/C 使用 640×960 的 B 角色 txt2img 底图；B 使用 VNCCS CharacterCreator 原生 792×1408 底图（更近的上身构图、不同画幅）。因此 B 指标在**自己的原生坐标基准**上计算（任务书允许「底图不同只能各自对其基准比较」），不与 A/C 做像素级同底图对照。

### 原生 B 输出

- `B_vnccs/sprites_500x760/B_<emotion>.png`：500×760 RGBA、bottom-center、等比缩放（高 760、水平居中），由 792×1408 原始母版 premultiplied LANCZOS 导出；
- `B_vnccs/raw792/B_<emotion>_792x1408_rgba.png`：原生分辨率母版；
- `B_vnccs/faces/`：原生 Faces 输出；`B_vnccs/native_stages/`：原生去背中间产物；
- `B_vnccs/plus_500x760/B_plus_<emotion>.png`：B+ 后处理变体。

## 4. W11.3 一致性与质量指标

指标按「可见像素（alpha>0）」在各自基准坐标计算；A/C 在 640×960 底座坐标，B 在 792×1408 原生底座坐标。B 的评估 mask 由固定底图几何确定（与生成无关）：原生人脸检测器 `face_yolov8m` 检出 face bbox (314,166)–(590,440)；**C 同款编辑 mask** = 该 bbox 膨胀 12 px + 羽化 σ10；**原生配置编辑区域** = bbox 膨胀 50 px（`bbox_dilation`）+ 羽化 20（`noise_mask_feather`）。完整数据见 `metrics.csv`（18 行：A/C 各 6 + B 6）。

| 组 | mask 外可见像素 RGB 变化（实际编辑边界外） | 严格原始脸 mask 外 | mask 外 MAE | alpha 差异像素 | bbox 偏移 | 底部锚点偏移 |
|---|---|---|---|---|---|---|
| A 6 表情 | **99.989–99.997%** | 99.989–99.997% | 18.80–33.30 | 0 | 0 | 0 |
| B 原生 6 表情 | **0.0000%**（原生配置 detailer 区域外） | 6.17–6.25%（face bbox 外） | 0.0004–0.0006 / 0.61–0.74 | **5,042–5,330** | **0** | **0** |
| C 6 表情 | **0.0000%**（C 羽化编辑边界外） | 6.15–6.30% | 0.0 / 0.59–0.71 | **0** | **0** | **0** |

- B 的「C 同款编辑边界外」为 0.028–0.031%（MAE 0.0004–0.0006），说明原生编辑基本局限在脸部；「原生配置 detailer 区域外」为 **0.0000%**，证明身体/服装/姿态/构图逐像素保持。
- B 的 alpha 差异 5,042–5,330 px：原生管线在脸部 crop 边界重新做 chroma-key，导致 matte 边界与源 alpha 不同；alpha bbox 与底部锚点偏移均为 0，500×760 导出 alpha bbox `[92,39,408,759]`、底部锚点偏移 0（导出 alpha 差异 2,448–2,586 px 由等比缩放插值放大）。
- B 的变化 bbox 稳定为 `[277,129,627,477]`（792×1408 坐标），只有脸部/发际区域变化。
- mask 覆盖率：B face bbox 17.42%、C 同款膨胀羽化带 10.92%、原生 detailer 区域 20.18%（占 792×1408）。
- **质量观察（技术层面，待作者判断）**：原生 6 表情可区分（微笑/大笑/生气/悲伤/惊讶），身体与服装完全保持；但部分发丝边缘有青色/绿色 fringe 与轻微 matte 边界（原生去背/边界重键副作用），B+ despill 可减轻颜色但非原生；C 的局部合成在肤色差异处有轻微边界。**审美与是否通过由作者填写 `blind_scores.csv`，Agent 未代评。**
- 预览：`previews/B_native_fullbody.png`、`B_native_face_zoom.png`、`B_native_diff_heatmap.png`、`switch_B_native.gif`、`B_native_ABC_overview.png`、`B_plus_vs_native_face_zoom.png`；A/C 原有预览保留。
- 盲评：`blind_scores.csv` 共 24 行 = A vs C 12 行（`previews/blind/`）+ **A vs B 原生 12 行（`previews/blind_native/`）**，随机 S1/S2 标签，映射在 `logs/blind_mapping.csv`，**分数栏留空**。

## 5. W11.4 运行、资源与复现

- 逐次记录：`logs/B_native_*.record.json`（含分辨率/seed/prompt/负向词/模型/工作流/耗时/GPU/RAM/服务器 status）与 `logs/B_native_*.log.json`（含完整 history/error）；历史失败的 `logs/native_emotions_attempt1.log.json` 保留。
- 安装耗时：节点包 clone + 离线 pip + ComfyUI 重启一次完成；实测磁盘增量约 235 MiB（229.1 MiB pip + 5.9 MiB 节点包，另已有 52 MB face detector）；未计模型加载。
- 原生运行 GPU 采样：nvidia-smi 0.5 s 整卡采样（含桌面），RAM `GlobalMemoryStatusEx` 0.5 s 整机采样；原生单张 66.24 s、4 张任务 142.91 s（含首次模型加载与逐张 detailer）。
- 复跑：原生 attempt2 复跑 5 表情成功（配置调整记录），但质量无改善未采用；C 微笑同配置复跑逐像素一致（首版证据）。
- Ren'Py：临时工程（SDK 8.6.2，独立副本）加入 B 原生 6 表情，按固定站位/同尺寸连续切换 + 中文对白，自动截图 9 张（`renpy_test/screenshots/b_*.png`）。分析：B 表情帧渲染 bbox 全部 `[529,93,1068,899]`（唯一值，无跳动）；natural 循环帧逐像素一致；中文对白正常换行（simhei）。A/B/C 三路线合并拼版 `previews/renpy_switch_contact_sheet_all.png`、B 切换 GIF `previews/renpy_switch_B_native.gif`、分析日志 `logs/renpy_switch_analysis.json`。
- 复现：`handoff/vnccs-s0-experiment/scripts/README.md`（新增原生 B 步骤：安装固定 commit、`run_native_emotions.py`、`export_b_native_metrics.py`、`build_b_plus.py`、`analyze_renpy_native.py`）。

## 6. 失败、限制与待决策

1. **仍待作者质量审核**：原生 B 已真实出图 6/6，但发丝边缘青色 fringe、matte 边界与局部五官形状（如 angry 嘴部、sad 眼型）需作者判断是否达到「无明显瑕疵」。未获作者审图前不标「原生通过」。
2. 6 GiB 显存约束：VNCCS 默认 `guide_size/max_size=1536` 在 6 GiB 下风险高，本次降至 768 才稳定；更高采样尺寸未验证（若作者追求更高质量，需在更大显存机器或降低 batch 下复测）。
3. alpha 差异 5.0–5.3k px 来自原生 matte 边界重键；如要求与底座 alpha 逐像素一致，需额外 matte 处理（会引入后处理）。
4. A/C 与 B 底图/画幅不同：A/C 为 640×960 文本重绘/局部 inpaint，B 为原生 792×1408；指标各自对基准比较，**不是像素级同底图对照**。
5. 许可：Impact-Pack GPL-3.0、Subpack/ultralytics AGPL-3.0 已进入本机生产链（未随游戏分发），合规判断待作者/法务；全部实验素材 `test_only: true`、`license_status: pending`。
6. **内容提示**：原生 CharacterCreator 与表情整图/立绘含内衣上装（VNCCS 模型真实输出，非本意服装）。为保留 W11 原生 6/6 的技术证据，`B_vnccs/raw792/`、`sprites_500x760/`、`previews/` 等整图已随实验目录入库；全部 `test_only: true`、仅内部测试、**不用于公开发行**。若作者要求公开仓库不保留整图，可删除整图、仅留头部裁切/脸部 crop/指标/日志（注意：历史提交仍含原文件，不改写历史无法彻底撤回）。
7. 未做：其它角色批量、服装/姿态差分、BGM/背景、正式游戏接入。

## 7. 推荐路线（待作者）

- **原生 B 已可作 S0 表情差分主路线**：建议作者先审 `B_vnccs/sprites_500x760/`、`previews/B_native_fullbody.png`、`previews/B_native_face_zoom.png`、`previews/blind_native/`；如判定 fringe 可接受，则 W11 以「原生通过（技术+切换）+ 作者审核通过」结项。
- 若作者认为 fringe/局部瑕疵不可接受：可在同原生管线内调 `bg_remove`/matte 参数（受 6 GiB 限制，最多再 1–2 轮）或改用更大显存复测；也可采用 B+ 后处理变体，但必须标注「非纯原生」。
- C 路线继续作为备选对照（技术可行、非 VNCCS 原生）；A 仅作漂移反例。

## 8. 人工审核待填（Agent 未代评）

- [ ] 审 `previews/B_native_fullbody.png`、`B_native_face_zoom.png`、`B_native_diff_heatmap.png`、`previews/blind_native/pair_*.png` 与 `B_vnccs/sprites_500x760/`
- [ ] 在 `blind_scores.csv` 填 A/C 与 A/B 两组的 0–100 分、严重缺陷、是否通过（24 行，分数栏现为空）
- [ ] 判定原生 B 质量门禁：通过 / 需重跑调参（指明可接受的 fringe 程度）/ 接受 B+ 后处理 / 退回 C 方案
- [ ] 许可复核：Illustrious、Impact-Pack GPL-3.0、Impact-Subpack AGPL-3.0、ultralytics AGPL-3.0、face_yolov8m apache-2.0；全部 `license_status: pending`
- [ ] 确认原生整图/立绘仅作 `test_only` 内部技术证据、不用于公开发行；如要求公开仓库不保留整图，另行指示移除（历史已含，需接受不改写历史）

## 9. 本轮产出（handoff/vnccs-s0-experiment/，233 个文件）

- 报告：本文件 + `docs/windows/W11_native_dependency_plan.md`（依赖方案，已更新为安装+结果）
- `B_vnccs/`：原生 500×760 六表情、792×1408 母版、Faces、原生去背中间产物、B+ 变体、attempt2 证据、headcrop、请求体/依赖结构 JSON
- `A_same_seed/`、`C_inpaint/`、`base/`、`masks/`：首版 A/C 成果（未改动）
- `workflows/`：A/C 首版 + 原生 B 全部 API 图（含源 RGBA、attempt2）
- `logs/`：A/C 首版、原生运行/安装/指标/人脸 bbox/B+、RenPy 分析、盲评映射
- `previews/`：A/C 原有、原生 B 全身/脸部/热图/GIF、A/B/C 总览、盲评图对（A/C 与 A/B）、RenPy 截图拼版
- `renpy_test/`：临时工程脚本 + 25 张实机截图（A/B/C）
- `scripts/`：全部复现脚本（含原生 B 与依赖调研）
- `manifest.yaml`（31 个主资产）/`checksums.sha256`（232 个文件，LF 字节；根 `.gitattributes` 固定该目录 `-text`，新 checkout 校验 0 mismatch）
- `metrics.csv`（18 行：A/C 12 + B 6，新增 `route=B_vnccs` 行，A/C 数值未改）、`blind_scores.csv`（24 行，分数留空）
- 全部条目 `test_only: true`、`quality_status: generated`、`license_status: pending`；权重/wheel/缓存/密钥未入库；未改 `handoff/windows-s0/`、`docs/windows/W01–W07`、W12；**未 commit/push**（按最新指令交主 agent）。

## 10. 作者决策与 C 表情加强（2026-12-05）

- **作者不采用盲评打分表**，直接给出判断：**整张重绘不可行**——A（同种子整张 txt2img）与 B（原生 VNCCS 整张重绘）都无法保证衣服一致性；要求**必须保证衣服一致性**，真实人物生成时将**逐张表情审核**。
- 因此正式路线收敛为：**固定底图 + 预定义脸部 mask 局部重绘 + 固定底图合成（C 路线）**；A/B 降级为反例与技术记录，不作为生产路线。
- **C 表情加强实验**：同一固定底图、同一 mask/裁切/seed，提高表情权重与 denoise（smile 0.88、laugh 0.92、angry/sad/surprised 0.90），生成 natural（基准）+ 5 表情：
  - 指标：羽化编辑边界外 RGB 变化 **0.0000%**、alpha 差异 **0**、底部锚点/水平中心偏移 **0**（衣服/身体/姿态完全不变）；严格原始脸 mask 外约 6.3–6.5%，均在预定义羽化带内（与旧 C 同口径，非新漂移）。
  - 主观：微笑露齿、大笑张口、生气皱眉瞪眼、悲伤含泪、惊讶睁眼张口，均明显强于旧 C。
  - 产物：脱敏证据 `handoff/vnccs-s0-experiment/C_strong/`（workflows/logs/metrics）；彩色 sprites 与全身/脸部对照在本地 `F:\MyGal-AI\MyGal-S0-评分包\C-加强表情\`。
- **结论**：C 强化版满足「衣服一致性」硬要求，作为后续真实人物表情差分的基线方法；整张重绘（A/B）不采用。

## 11. 发丝安全 mask 修正（2026-12-05）

- **问题定位**：旧 mask（圆角矩形 + `dilate 12px` + `feather σ10`）的上沿与两侧扩进了刘海/侧发，羽化带内的头发被重绘，导致发丝出现蓝色条纹/异常。作者指出「上 2 张较好，但头发有问题，mask 是否有问题」——确认是 mask 覆盖问题。
- **修正**：重建 mask = 脸部框内「非背景且非蓝发」的皮肤/五官区域；膨胀与羽化强制与头发交集为 0（`hair_in_dilated=0`、`hair_in_feather_band=0`）。
- **重跑结果**（同底图/seed/表情强度）：羽化编辑边界外 RGB 变化 **0.0000%**、alpha 差异 **0**、底部锚点/水平中心偏移 **0**、**头发像素改变 0**（6 表情全部）。
- **已知限制**：高倍放大时，刘海与眼睛交界处有轻微接缝（mask 边界处），正常游戏尺寸不明显；若要更平滑需做「含少量发丝的边缘混合」，会牺牲发丝 100% 不变，待作者决定。
- **产物**：脱敏证据 `handoff/vnccs-s0-experiment/C_hairsafe/`（灰度 mask、definition、workflows、logs、metrics）；彩色成品在本地评分包 `F:\MyGal-AI\MyGal-S0-评分包\C-发丝安全版\`。

## 12. VNCCS 原生 + 穿着完整底图（2026-12-05，作者选 B）

- **做法**：用 VNCCS 原生 CharacterCreator 生成的「白衬衫 + 藏青百褶裙 + 棕色乐福鞋」立绘作底图（u2net 去背为 792×1408 RGBA），替换测试角色 `S0_TEST_B` 的 Casual/Neutral（原档已备份并在运行后恢复），再用 VNCCS 原生 Emotions 流程跑 6 表情（156.3 s）。
- **后处理**：发丝像素从底图还原、alpha 统一使用底图 alpha（保证透明边界一致）。
- **指标**：头发像素改变 **0**、下半身/衣服像素改变 **0**、alpha 差异 **0**、bbox/锚点偏移 **0** → 衣服/身体/头发完全一致，只有脸变化。
- **表情**：smile / laughing / angry / sad / surprised 可辨，强度中等；作者可逐张审核，必要时对单个表情加强。
- **产物**：脱敏证据 `handoff/vnccs-s0-experiment/B_clothed/`（workflow、运行日志、metrics、hair mask）；彩色成品在本地评分包 `F:\MyGal-AI\MyGal-S0-评分包\VNCCS-穿着完整版\`。
- **与 C 的差异**：这条路线用 VNCCS 原生 face detailer + 穿着完整底图，衣服一致性与 C 同级；表情质感由 VNCCS/Illustrious 决定，可与 C 路线各自保留、由作者选择。
