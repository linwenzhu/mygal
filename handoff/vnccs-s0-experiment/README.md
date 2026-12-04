# W11 · VNCCS 同一角色表情差分实验（test_only / 许可待核对）

本目录是 W11 专项的隔离实验交付，**不覆盖** `handoff/windows-s0/`、`docs/windows/W01–W07` 与 W12 的既有内容，也不代表作者已批准任何素材。所有条目 `test_only: true`、`quality_status: generated`、`license_status: pending`。

## 一句话结论

- **原生 VNCCS 表情：已真实跑通 6/6（技术层面）。** 作者批准安装依赖后，按固定 commit 安装了 ComfyUI-Impact-Pack 9.4 / Impact-Subpack 1.3.6 / ultralytics 8.4.226（23 个 pip 包，76.4 MiB 下载 / 229.1 MiB 磁盘，torch 未替换，未下载 SAM/Z-Image/SeedVR2）。VNCCS 3.4.4 官方 Step 3 两节点图在固定原生 792×1408 底图上真实生成 smile/laugh/angry/sad/surprised（natural=底图），结构/一致性/切换通过；**作者质量审核仍待填**。
- **一致性指标**：原生 5 张生成图在「原生配置 detailer 区域外」RGB 变化 **0.0000%**、alpha bbox/底部锚点偏移 **0**；C 同款编辑边界外 0.028–0.031%；alpha 差异 5.0–5.3k px（原生 matte 边界重键）。A 组同种子全重绘在 mask 外变化 ~99.99%（对照反例）。
- **C 路线**（普通 ComfyUI 局部 inpaint + 固定底图）：仍保留为对照/备选，**不是 VNCCS 原生**（mask 外 0.0000%、alpha 差异 0、锚点 0）。
- 作者审美/质量审核：**待填**（`blind_scores.csv` 24 行只留评分栏，Agent 未代评）。未获作者审图前不标「原生通过」。

## 目录

| 路径 | 内容 |
|---|---|
| `base/` | A/C 固定中性底图（500×760 RGBA / 640×960 原始与 RGBA 母版） |
| `A_same_seed/` | A 组：同种子 txt2img 全重绘 6 表情 + `raw640/` |
| `B_vnccs/` | **B 组原生 VNCCS**：`sprites_500x760/`（6）、`raw792/`（原生 792×1408 母版）、`faces/`、`native_stages/`（原生去背中间产物）、`plus_500x760/`（B+ 后处理变体）、`attempts/attempt2_stronger_despill/`（第二次调参证据）、CharacterCreator 头部裁切/请求体/依赖结构 JSON、README |
| `C_inpaint/` | C 组：固定底图 + 预定义脸 mask 局部 inpaint 6 表情 + `raw640/`、`raw_comfy_crop/` |
| `masks/` | A/C 预定义脸 mask（原始/膨胀/羽化/ComfyUI 输入/叠加）与 `mask_definition.json` |
| `workflows/` | 实际提交的 ComfyUI API 图：A/C 首版、原生 B（含源 RGBA 与 attempt2）、首版 attempts |
| `logs/` | 环境证据、A/C 首版逐次运行、**原生 B 逐次运行/安装/指标/人脸 bbox/B+**、盲评映射、RenPy 分析、失败 attempt |
| `previews/` | A/C 原有对照、**原生 B 全身/脸部/热图/GIF、A/B/C 总览、B+ 对比**、`blind/`（A vs C）与 `blind_native/`（A vs B 原生）盲评图对、`attempts/` 失败样例 |
| `scripts/` | 全部可复现脚本（A/C 首版 + 原生 B + 依赖调研）与命令说明 |
| `renpy_test/` | 临时 Ren'Py 8.6.2 工程源码与 25 张实机切换截图（A/B/C 三路线，独立工程） |
| `metrics.csv` | 18 行：A/C 首版 12 行（数值未改）+ **B 原生 6 行（route=B_vnccs）** |
| `blind_scores.csv` | 作者盲评表 24 行（A vs C 12 + A vs B 原生 12；随机 S1/S2，分数留空） |
| `manifest.yaml` / `checksums.sha256` | 31 个主资产元数据 + 232 个文件 SHA256（LF 字节；根 `.gitattributes` 固定换行） |

## 三组区别（务必区分）

| 组 | 做法 | 身体/服装一致性 | 是否 VNCCS 原生 |
|---|---|---|---|
| A | 同种子 txt2img 只改表情词 | 差：整图重绘，mask 外 ~99.99% 像素变化 | 否 |
| B | **原生 VNCCS Step 3（EmotionGeneratorV2→VNCCS_EmotionsGenerator，Impact Pack FaceDetailer）** | 好：原生 detailer 区域外 0.0000%，锚点 0；alpha 边界有 5k 像素重键差异 | **是** |
| B+ | B 原生输出 + 绿色 fringe despill 后处理 | 同 B | 否（后处理变体） |
| C | 固定中性底图 + 预定义脸 mask + 普通 ComfyUI inpaint + 合成 | 好：C 编辑边界外 0.0000%，alpha 差异 0 | 否，普通 ComfyUI |

## 关键指标（各自基准坐标，可见像素）

| 组 | 编辑/配置边界外 RGB 变化 | 严格原始脸 mask/bbox 外 | mask 外 MAE | alpha 差异像素 | bbox/底部锚点偏移 |
|---|---|---|---|---|---|
| A（640×960） | 99.99% | 99.99% | 18.8–33.3 | 0 | 0 |
| B 原生（792×1408） | **0.0000%**（原生 detailer 区域外） | 6.17–6.25% | 0.0004–0.0006 / 0.61–0.74 | **5,042–5,330** | **0** |
| C（640×960） | **0.0000%**（羽化编辑边界外） | 6.15–6.30% | 0.0 / 0.59–0.71 | **0** | **0** |

> B 与 A/C 的底图/画幅不同（原生 792×1408 vs 640×960），因此 B 指标按原生底座几何计算（人脸检测 bbox + C 同款膨胀羽化 / 原生配置 50 px+20 羽化），不是像素级同底图对照。详见 `metrics.csv`、`logs/B_native_metrics.json`、`logs/B_native_face_bbox.json`。

## 盲评

- `previews/blind/pair_<emotion>.png`：A vs C，随机 S1/S2；
- `previews/blind_native/pair_<emotion>.png`：**A vs B 原生**，随机 S1/S2；
- 映射在 `logs/blind_mapping.csv`（评审时不要打开）。请在 `blind_scores.csv` 填 `score_0_100`、`severe_defects`、`pass_fail`、`reviewer_notes`；24 行分数栏现为空。**Agent 不代评分、不自行判通过。**

## 复现

见 `scripts/README.md`。关键前提：ComfyUI 0.47.0 在 `http://127.0.0.1:8188`、checkpoint `Illustrious-XL-v0.1.safetensors`（SHA256 `3e15ba00…`）、`u2net.onnx`、VNCCS 3.4.4 @ `425ecd9`、Impact Pack 9.4 @ `7185cc8`、Subpack 1.3.6 @ `b4bf952`、ultralytics 8.4.226、Ren'Py 8.6.2 SDK。权重与 wheel 不入库。

## 限制 / 待决策

1. **作者质量审核未完成**：原生 B 部分发丝边缘有青色/绿色 fringe、matte 边界与局部五官形状待作者判断；未审图前不标「原生通过」。B+ 只是后处理变体，非原生。
2. 6 GiB 显存：原生默认 `guide_size/max_size=1536` 未采用，本次用 768；更高质量采样需更大显存复测。
3. B 的 alpha 与原生底图有 5.0–5.3k 像素差异（原生 matte 边界重键）；如需与底座 alpha 逐像素一致需额外后处理。
4. A/C 与 B 底图不同，指标各自对基准比较，不能混同。
5. 许可：Impact-Pack GPL-3.0、Subpack/ultralytics AGPL-3.0 已进入本机生产链（未随游戏分发）；全部素材 `test_only: true`、`license_status: pending`，合规与审美由作者复核。
6. 原生 CharacterCreator 整图含内衣上装（模型真实输出），整图不入库、不追加公开传播；仅头部裁切 + 日志 + 头部对照。
7. 本目录按最新指令**未 commit/push**，交主 agent 集成；未改 `handoff/windows-s0/`、`docs/windows/W01–W07`、W12。
