# W11 复现脚本与命令

所有脚本在本机以 `F:\MyGal-AI\work\venv\Scripts\python.exe`（Python 3.12，numpy/Pillow/onnxruntime/pyyaml）运行；ComfyUI 相关脚本通过 HTTP 调用 `http://127.0.0.1:8188`，**不修改 VNCCS/ComfyUI 源码**。

## 环境事实采集

```powershell
# 记录 ComfyUI/VNCCS 版本、节点注册、模型中心清单、权重哈希、GPU/RAM
python scripts/collect_env_evidence.py
# -> work/w11-experiment/logs/w11_1_environment_evidence.json
```

## B 组（原生，会失败并保留原始错误）

```powershell
# 需要先把真实 CharacterCreator 输出放到 S0_TEST_B 的 Sprites/Casual/Neutral/pose_01.png
python scripts/attempt_native_emotions.py
# -> logs/native_emotions_attempt1.log.json（含完整 traceback）
```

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
