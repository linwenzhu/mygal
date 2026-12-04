# B 组 · 原生 VNCCS 路线（已真实跑通 6/6，作者质量审核待填）

结论：**原生 VNCCS 3.4.4 表情流程已在本地 6 GiB 环境真实跑通。** 作者批准安装依赖后，官方 Step 3 两节点图（`EmotionGeneratorV2 → VNCCS_EmotionsGenerator`）在固定原生 792×1408 底图上生成了 smile/laugh/angry/sad/surprised 五种表情，natural 使用原生底图；结构、指标与 Ren'Py 切换通过，**作者质量审核未完成，未标「原生通过」**。

## 依赖与安装（作者授权后执行，可复现）

| 项 | 固定值 |
|---|---|
| ComfyUI-Impact-Pack | `9.4` @ `7185cc86a2552fbc2b50f5d1161c8396055474e6`（GPL-3.0） |
| ComfyUI-Impact-Subpack | `1.3.6` @ `b4bf952cde06df01eb3deff27d6dc6a9fc9d464a`（AGPL-3.0） |
| ultralytics | `8.4.226`（AGPL-3.0，满足 Subpack `>=8.3.162`） |
| pip 依赖 | 离线 wheel 安装 23 包，实测 **76.4 MiB 下载 / 229.1 MiB 安装**；torch/torchvision 未被替换（2.14.1+cu126 / 0.29.1+cu126） |
| 模型 | `face_yolov8m.pt`（52,026,019 B，apache-2.0）此前已存在；创建 `custom_nodes/skip_download_model`，**未下载 SAM 375 MB / SeedVR2 / Z-Image** |
| 证据 | `../logs/native_dependency_install.json`、`../logs/native_dependency_pip_install.log`；方案与许可见 `docs/windows/W11_native_dependency_plan.md` |

## 原生流程与产物

1. 原生 CharacterCreator 预览 792×1408（绿背景）为底图；按审阅要求整图不入库，仅保留头部裁切 `B_charactercreator_neutral_headcrop.png` 与头部对照 `../previews/native_headcrop_run1_vs_run2.png`。
2. 用 VNCCS 自身 `VNCCSChromaKey` 把底图转为透明源（`Sprites/Casual/Neutral/pose_01.png`，RGBA；工作流 `../workflows/B_native_source_rgba.api.json`）。
3. 原生 Step 3：`../workflows/B_native_*.api.json`，Illustrious-XL-v0.1、seed 77002、26 steps、CFG 5.5、`guide_size=max_size=768`（默认 1536 在 6 GiB 下风险高）、batch 1、`use_sam=false`。
4. 实际运行记录（`../logs/B_native_*.record.json` / `.log.json`）：
   - attempt0：RGB 绿背景源，smile 69.29 s，输出 alpha 全 255（过程证据）；
   - **attempt1（最终）**：RGBA 源，smile 66.24 s + laugh/angry/sad/surprised 一次任务 142.91 s；GPU 峰值 5528/5595 MiB，RAM 14.8/14.9 GiB；
   - attempt2（未采用）：增强 despill/matte 复跑 5 表情 118.59 s，fringe 无改善、编辑边界外变化反而增大，保留为调参证据。

| 文件 | 内容 |
|---|---|
| `sprites_500x760/B_<emotion>.png` | 原生六表情 500×760 RGBA，bottom-center，等比缩放、premultiplied LANCZOS |
| `raw792/B_<emotion>_792x1408_rgba.png` | 原生分辨率母版（natural = 原生透明底图） |
| `faces/` | 原生 Faces 输出（5 张） |
| `native_stages/` | 原生去背中间产物 `emotion_000N_bg_remove_01.png`（4 张） |
| `plus_500x760/B_plus_<emotion>.png` | B+ 后处理变体（绿色 fringe despill，仅头部区域，**非原生**） |
| `attempts/attempt2_stronger_despill/` | 第二次调参输出（未采用） |
| `B_charactercreator_neutral_headcrop.png` | 原生 CharacterCreator 头部裁切（全身整图不入库） |
| `B_charactercreator_preview.request.json`、`native_emotions_attempt1.graph.json`、`environment_gap.json` | 原始请求/首个失败尝试图/依赖记录（历史） |

## 原生一致性指标（vs 原生 792×1408 底图）

- 评估 mask（由固定底图几何确定，与生成无关）：face detector bbox (314,166)–(590,440)；C 同款编辑边界 = 膨胀 12 px + 羽化 σ10；原生配置 detailer 区域 = 膨胀 50 px + 羽化 20。
- 结果：**原生配置 detailer 区域外 RGB 变化 0.0000%**；C 同款边界外 0.028–0.031%（MAE 0.0004–0.0006）；face bbox 外 6.17–6.25%；**alpha 差异 5,042–5,330 px**（原生 matte 边界重键）；**alpha bbox / 底部锚点偏移 0**；变化区域稳定在 `[277,129,627,477]`；mask 覆盖率：face bbox 17.42%、C 同款 10.92%、原生 detailer 20.18%。
- 完整数据 `../metrics.csv`（route=`B_vnccs`）与 `../logs/B_native_metrics.json`。

## 预览与切换

- `../previews/B_native_fullbody.png`、`B_native_face_zoom.png`、`B_native_diff_heatmap.png`、`switch_B_native.gif`、`B_native_ABC_overview.png`、`B_plus_vs_native_face_zoom.png`；
- Ren'Py 8.6.2 临时工程按固定站位/同尺寸连续切换：表情帧渲染 bbox 全部 `[529,93,1068,899]`（无跳动），natural 循环帧逐像素一致，中文对白正常换行；截图 `../renpy_test/screenshots/b_*.png`（9 张）、`../previews/renpy_switch_B_native.gif`、分析 `../logs/renpy_switch_analysis.json`；
- 盲评 A vs B 原生：`../previews/blind_native/pair_*.png`（随机 S1/S2，映射 `../logs/blind_mapping.csv`，分数留在 `../blind_scores.csv`）。

## 仍存限制（待作者判断）

1. 部分发丝边缘有青色/绿色 fringe 与轻微 matte 边界；B+ despill 仅减轻颜色，不是原生结果。
2. 6 GiB 显存下使用 `guide_size/max_size=768`；默认 1536 未验证（需更大显存）。
3. alpha 与原生底图有 5.0–5.3k px 差异（matte 边界重键），bbox/锚点一致。
4. 原生画幅 792×1408 与 A/C 的 640×960 底图不同，指标各自对基准比较。
5. 作者质量/审美审核未完成之前，本路线不标「通过」；许可（GPL-3.0/AGPL-3.0/apache-2.0）待复核。
