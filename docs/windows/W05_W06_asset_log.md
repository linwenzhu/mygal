# W05–W06 素材生产日志（S0 Windows）

日期：2026-12-04（Asia/Shanghai）。本文件记录真实生成结果；审美与许可复核仍待作者。

## 环境

- GPU：NVIDIA GeForce RTX 3060 Laptop GPU，6144 MiB（6 GiB），驱动 561.09。
- 图像：ComfyUI v0.47.0 便携版（torch 2.14.1+cu126），checkpoint `Illustrious-XL-v0.1.safetensors`（6.46 GB，`F:\MyGal-AI\models`，经 `extra_model_paths.yaml` 外挂，不入 Git）。
- 去背：`u2net.onnx`（175.9 MB），onnxruntime CPU 推理，脚本 `work/s0-assets/scripts/remove_bg.py`。
- 音乐：ACE-Step 1.5 turbo（`ace-checkpoints/acestep-v15-turbo`，int8 weight-only，CPU 卸载），脚本 `ace_generate_bgm.py`。
- 音效：确定性 numpy/FFT 合成，脚本 `sfx_gen.py`。
- 音频编码：ffmpeg/ffprobe（静态构建，`F:\MyGal-AI\tools\ffmpeg`），libopus。

## 图像结果

| asset_id | 文件 | 规格 | 生成方式 | 种子 |
|---|---|---|---|---|
| SPR_TEST_A_CASUAL_NEUTRAL | characters/lin-neutral.png | 500×760 RGBA | Illustrious 640×960 txt2img + u2net 去背 + LANCZOS | 77001 |
| SPR_TEST_A_CASUAL_SMILE | characters/lin-smile.png | 500×760 RGBA | 同种子换表情词；共用中性图 alpha 边界 | 77001 |
| SPR_TEST_B_CASUAL_NEUTRAL | characters/zhou-neutral.png | 500×760 RGBA | Illustrious 640×960 txt2img + u2net 去背 + 缩放 | 77002 |
| SPR_TEST_B_CASUAL_UNEASY | characters/zhou-uneasy.png | 500×760 RGBA | 同种子换表情词；共用中性图 alpha 边界 | 77002 |
| SPR_TEST_B_CASUAL_SMILE | characters/zhou-smile.png | 500×760 RGBA | 同种子换表情词；共用中性图 alpha 边界 | 77002 |
| BG_TEST_ROOM_DAY | backgrounds/room-day.webp | 1920×1080 WebP q92 | Illustrious 1152×648 txt2img + LANCZOS 放大 | 12042028 |
| BG_TEST_ROOM_NIGHT | backgrounds/room-night.webp | 1920×1080 WebP q92 | 日景 img2img（denoise 0.82）night 转换 + 确定性夜景调色 | 12042032 |

同角色表情共用同一 alpha 边界：表情变体由同一中性图的 alpha 蒙版导出（见 remove_bg 的 `--alpha-src`），因此透明边界逐像素一致；身体/构图由同种子约束保持一致。逐帧像素级身体一致性未做 inpaint 修复，属 `generated` 级测试素材。

## 音频结果

| asset_id | 文件 | 规格 | 时长 | 方式 |
|---|---|---|---|---|
| BGM_TEST_DAILY | audio/daily.opus | Opus 48 kHz 立体声 128 kbit/s | 44.2565 s（循环版） | ACE-Step 1.5 turbo 45 s 器乐，0.75 s 互补交叉淡化循环，峰值归一 -2 dB |
| SFX_TEST_TAPE | audio/tape.wav | WAV PCM16 48 kHz 单声道 | 0.22 s | numpy 合成机械按键短响 |
| SFX_TEST_RAIN | audio/rain.opus | Opus 48 kHz 单声道 | 2.5065 s | numpy 合成磁带沙沙 + 细雨，预混低音量小扬声器质感 |

原始文件保留：`handoff/windows-s0/audio/BGM_TEST_DAILY_RAW.wav`（ACE-Step 原始 45 s）。归一后的循环母带 `BGM_TEST_DAILY_LOOP.wav` 为中间产物，保留在本地交付区 `work/s0-assets/final/audio/`，可由 `audio_finalize.py` 从 RAW 复现，未入 Git 以控制仓库体积。工作流与运行日志在 `handoff/windows-s0/workflows/`（含提交图、history、GPU 采样）。

## 计时与显存（实测日志见 logs/）

- 单张 640×960 立绘：约 19–20 s，整卡采样峰值约 5.5 GiB。
- 单张 1152×648 背景：约 30–38 s。
- ACE-Step：模型加载约 1108 s（int8 量化 + CPU 卸载占主导），45 s 音频扩散约 3.3 s，VAE 分块解码约 2 s，整任务约 19 min；Torch 峰值见 `logs/bgm.json`。
- 图像与音乐分时执行，不并发抢占显存。

## 未完成 / 待作者

- 立绘为技术夹具，不确立正式人物设计；A angry、额外表情、双人 CG 属扩展，未做。
- 夜景为日景配准的 img2img 派生，窗外已暗、室内灯暖；是否作为正式夜景待作者审美复核。
- 全部素材 `test_only: true`、`quality_status: generated`、`license_status: pending`；未自行标记 approved。

## 关联

- 权重哈希与工具版本：`docs/windows/W06_weights_versions.md`、`logs/weights_sha256.json`。
- 许可来源与内部/公开发行分级：`docs/windows/W07_rights_licenses.md`。
- VNCCS 安装/调用证据与未完成说明：`docs/windows/VNCCS_verification.md`。
- 复现脚本：`handoff/windows-s0/scripts/`。
