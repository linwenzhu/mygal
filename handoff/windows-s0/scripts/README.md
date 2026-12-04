# S0 Windows 素材复现脚本

这些脚本是本轮（Windows 提交 `6e76047`）实际使用或用于生成/后处理的闭源工具链入口，便于复核。均在本机 `F:\MyGal-AI` 下运行；绝对路径按本机设定，跨机器需改路径。

## 环境

- ComfyUI v0.47.0 便携版 Python：`F:\MyGal-AI\ComfyUI_windows_portable\python_embeded\python.exe`（torch 2.14.1+cu126）。
- ACE-Step 1.5 独立环境：`F:\MyGal-AI\ace-env\Scripts\python.exe`（torch 2.7.1+cu128，ace_step-1.5.0）。
- 后处理 venv：`F:\MyGal-AI\work\venv\Scripts\python.exe`（numpy 2.5.5、pillow 13.0.0、soundfile 0.14.0、onnxruntime 1.32.0、pyyaml）。
- ffmpeg/ffprobe：`F:\MyGal-AI\tools\ffmpeg\ffmpeg-master-latest-win64-gpl\bin`（N-129501）。
- 权重：`F:\MyGal-AI\models\Illustrious-XL-v0.1.safetensors`（外挂于 ComfyUI `extra_model_paths.yaml`）、`F:\MyGal-AI\models\u2net.onnx`、`F:\MyGal-AI\ace-checkpoints\`。

## 复现顺序

1. **背景**：`build_workflow.py` 生成 txt2img 图 → `comfy_generate.py` 提交到 `http://127.0.0.1:8188`。
   - 日景：1152×648，seed 12042028。
   - 夜景：以日景为底 img2img（seed 12042032，denoise 0.82）+ `bg_finalize.py --night` 做确定性冷暖调色与 1920×1080 放大。
2. **立绘**：`build_workflow.py` 生成 640×960 txt2img（同角色固定 seed：A=77001、B=77002，仅改表情词）→ `remove_bg.py` 用 u2net 去背，表情变体以中性图 alpha 边界复用（`--alpha-src`）→ 缩放 500×760。
3. **BGM**：`ace_generate_bgm.py` 生成 45 s 器乐（seed 12042026）→ `audio_finalize.py` 0.75 s 互补交叉淡化循环 + libopus 128 kbps 立体声 48 kHz。
4. **SFX**：`sfx_gen.py` 确定性 numpy/FFT 合成按键与雨声。
5. **清单**：`build_manifest.py` 扫描交付文件重算 SHA256、尺寸/时长并写 `manifest.yaml`/`licenses.yaml`。
6. **权重核对**：`hash_weights.py` 输出各权重 SHA256（见 `docs/windows/W06_weights_versions.md`）。

## 说明

- 立绘是**同种子 txt2img + 共用 alpha**，不是冻结身体的局部 inpaint；未使用 VNCCS 完整 CharacterCreator→Emotions 管线出最终图（见 `docs/windows/VNCCS_verification.md`）。
- 夜景由日景 img2img + 调色派生，参数不能替代逐像素同机位证明。
- 所有素材 `test_only:true`、`generated/pending`，未经作者与许可审核前不得标 approved 或公开发布。
