# W11 复现脚本与命令

所有脚本在本机以 `F:\MyGal-AI\work\venv\Scripts\python.exe`（Python 3.12，numpy/Pillow/onnxruntime/pyyaml）运行；ComfyUI 相关脚本通过 HTTP 调用 `http://127.0.0.1:8188`，**不修改 VNCCS/ComfyUI 源码**。

## 环境事实采集

```powershell
# 记录 ComfyUI/VNCCS 版本、节点注册、模型中心清单、权重哈希、GPU/RAM
python scripts/collect_env_evidence.py
# -> work/w11-experiment/logs/w11_1_environment_evidence.json
```

## B 组（原生 VNCCS，已获作者授权安装依赖后跑通）

依赖固定版本（详见 `docs/windows/W11_native_dependency_plan.md`，安装证据 `logs/native_dependency_install.json`）：

```powershell
# 0) 必须先创建空文件，防止安装脚本自动下载 375 MB SAM 等
New-Item -ItemType File -Force F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\custom_nodes\skip_download_model
# 1) 固定 commit 两个节点包（shallow，HEAD 即固定 commit）
git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Impact-Pack  <ComfyUI>/custom_nodes/ComfyUI-Impact-Pack      # 9.4 @7185cc8
git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Impact-Subpack <ComfyUI>/custom_nodes/ComfyUI-Impact-Subpack   # 1.3.6 @b4bf952
# 2) 离线 wheel 安装 23 个 pip 包（torch 不替换；wheel 缓存在 work/w11-deps/wheels，不入库）
python_embeded\python.exe -m pip install --no-index --find-links work/w11-deps/wheels -r work/w11-deps/req_resolved.txt
# 3) 重启 ComfyUI 后确认 FaceDetailer / UltralyticsDetectorProvider 已注册
```

原生生成（源立绘必须是 RGBA；792×1408 原生底图 -> VNCCSChromaKey 透明源）：

```powershell
# a) 用 VNCCS 自身 ChromaKey 生成透明源（写 Sprites/Casual/Neutral/pose_01.png 前备份原图）
python scripts/native_source_rgba.py

# b) 评估用 face bbox（与原生检测器同模型，用于指标 mask）
python ComfyUI_windows_portable\python_embeded\python.exe scripts/detect_native_face.py

# c) 原生六表情：natural=底图；先微笑，再其余（guide_size/max_size=768）
python scripts/run_native_emotions.py smile --tag rgba
python scripts/run_native_emotions.py laughing angry sad surprised --tag rgba
# 第二次调参（未采用）：python scripts/run_native_emotions.py smile laughing angry sad surprised --tag attempt2 --bg-tweak

# d) 原生 500×760 RGBA 导出 + 一致性指标 + 预览 + 盲评图对（A vs B）
python scripts/export_b_native_metrics.py

# e) B+ 绿色 fringe despill 后处理变体（非原生）
python scripts/build_b_plus.py

# f) Ren'Py 加入 B 六表情并分析切换
python scripts/analyze_renpy_native.py
```

历史失败记录（依赖缺失时首次尝试）：`python scripts/attempt_native_emotions.py` → `logs/native_emotions_attempt1.log.json`（完整 traceback，保留不删）。

原生 CharacterCreator 真实出图（VNCCS 自带 preview API）：

```powershell
python "C:\Users\86155\Documents\Codex\2026-12-04\files-pasted-by-the-user-mygal\work\mygal\scripts\windows\vnccs_preview.py" `
  "F:\MyGal-AI\work\s0-assets\vnccs\B_preview.request.json" `
  "F:\MyGal-AI\work\w11-experiment\raw\B_native_preview_rerun.png" `
  "F:\MyGal-AI\work\w11-experiment\logs\B_native_preview_rerun.log.json"
```

## A 组（同种子 txt2img，6 表情补齐）

```powershell
python scripts/run_a_txt2img.py laugh angry sad surprised
# natural/smile 复用既有 raw：B_neutral_final.png / B_smile_final.png
```

## C 组（普通 ComfyUI masked inpaint）

```powershell
# 1) 预定义固定 face mask（生成前一次性定义，膨胀 12 px、羽化 sigma 10）
python scripts/build_masks.py

# 2) 3x 脸 crop + SetLatentNoiseMask inpaint（最终配置：smile 0.72 / laugh 0.78 / 其余 0.75）
python scripts/run_c_inpaint_crop.py smile laugh angry sad surprised
# 失败配置留档：--tag trialN / --denoise / --scale
# 全画布 VAEEncodeForInpaint 失败配置：python scripts/attempts/run_c_inpaint_fullcanvas.py smile --tag trial1

# 3) 固定底图合成 + 共享 alpha + 500x760 导出 + 指标与预览（约 9 s，含 u2net CPU）
python scripts/export_and_metrics.py
```

## 盲评与交付

```powershell
python scripts/build_blind_eval.py      # previews/blind/ 与 blind_scores.csv（分数留空）
python scripts/build_manifest.py        # manifest.yaml + checksums.sha256
```

## Ren'Py 实机切换（独立临时工程）

```powershell
# 工程位于 work/w11-experiment/renpy/w11_sprite_test（由 Ren'Py SDK 示例工程复制，
# 换 simhei 中文字体，脚本见 renpy_test/script.rpy）。
# 该脚本自动逐表情显示、截图、显示中文对白、最后 renpy.quit()。
& 'F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\renpy.exe' 'F:\MyGal-AI\work\w11-experiment\renpy\w11_sprite_test'
# -> screenshots/*.png 16 张；总耗时约 17 s
python scripts/analyze_renpy.py         # 站位稳定性 + 中文渲染 + 拼版
```

## 关键固定参数

| 参数 | 值 |
|---|---|
| checkpoint | `Illustrious-XL-v0.1.safetensors`，SHA256 `3e15ba00387db678ab4a099f75771c4f5ac67fda9e7100a01d263eaf30145aa9` |
| 去背 | `u2net.onnx`，SHA256 `8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491`，CPU onnxruntime |
| 画布 | 生成 640×960；导出 500×760 RGBA bottom-center；共享 alpha 来自固定中性底图 |
| seed / steps / cfg / sampler / scheduler | 77002 / 26 / 5.5 / euler_ancestral / normal |
| C 局部 inpaint | 3× 脸 crop（CROP 200,80,456,336 → 768×768）；`SetLatentNoiseMask`；denoise 0.72–0.78 |
| 负向词 | `worst quality, low quality, watermark, text, signature, logo, multiple views, extra fingers, bad hands, cropped head, child` |

## 注意

- 脚本只读取本地权重，不下载新节点/权重；B 组尝试中的 `face_yolov8m.pt` 是 VNCCS 运行时自行下载的固定文件，未入库。
- 无任何上传/公开分发动作；无密钥。
