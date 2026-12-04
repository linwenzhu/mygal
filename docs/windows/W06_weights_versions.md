# W06 权重哈希与工具版本（S0 Windows）

生成日期 2026-12-04。原始本地哈希日志：`docs/windows/logs/weights_sha256.json`。权重不入 Git，仅记录哈希与来源。

## 权重（本地实算 SHA256）

| 用途 | 文件 | 大小 (bytes) | 本地 SHA256 | 官方/上游对照 |
|---|---|---|---|---|
| 图像 checkpoint | `Illustrious-XL-v0.1.safetensors` | 6,938,040,760 | `3e15ba00387db678ab4a099f75771c4f5ac67fda9e7100a01d263eaf30145aa9` | 与 HF LFS 哈希一致；`logs/illustrious-checksum.json` 记 `matches_official: true` |
| 去背权重 | `u2net.onnx` | 175,997,641 | `8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491` | 来自 danielgatis/rembg 发布资源；该发布无官方校验文件，此为本地固定哈希 |
| 音乐 DiT | `acestep-v15-turbo/model.safetensors` | 4,787,825,604 | `3f6e0797fad420a39bd33979eb6e840e30989e34a3794e843d23b60ec6e422d7` | 与 HF `ACE-Music/Ace-Step1.5` LFS 哈希一致 |
| 音乐 VAE | `vae/diffusion_pytorch_model.safetensors` | 337,431,388 | `da17edb604c40deaf09e9b24974e590d1ca83a374070e5d0884cfa4bed9a99b0` | 与 HF LFS 一致 |
| 文本编码器 | `Qwen3-Embedding-0.6B/model.safetensors` | 1,191,586,416 | `0437e45c94563b09e13cb7a64478fc406947a93cb34a7e05870fc8dcd48e23fd` | 与 HF LFS 一致 |

来源固定版本：

- Illustrious：`OnomaAIResearch/Illustrious-xl-early-release-v0`，revision `dca0dac303e6dc4b0c31d8001bc685b89b5d0204`。
- ACE-Step：`ACE-Music/Ace-Step1.5`，revision `19671f406d603126926c1b7e2adc169acbcade22`（模型卡 license: mit）。
- u2net：`https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx`（rembg 发布资源，源码仓库 MIT；权重许可见 W07）。

## 工具版本

| 工具 | 版本 |
|---|---|
| ComfyUI | 0.47.0（`comfyui_version.py`） |
| ComfyUI Python / torch | 3.12.10 / 2.14.1+cu126 |
| ACE-Step | ace_step 1.5.0；Python 3.12.13；torch 2.7.1+cu128 |
| onnxruntime | 1.32.0 |
| numpy | 2.5.5 |
| soundfile (libsndfile) | 0.14.0 |
| Pillow | 13.0.0 |
| PyYAML | 6.0.4 |
| ffmpeg / ffprobe | N-129501-g48f73e9288-20261204（BtbN win64 GPL 构建） |
| VNCCS | 3.4.4（ComfyUI 自定义节点） |
| Ren'Py SDK | 8.6.2.26112614 |
| GPU | NVIDIA GeForce RTX 3060 Laptop 6 GiB；驱动 561.09 |

## 说明

- 权重文件仅在本地生产机，未提交仓库；以上哈希用于复核复现环境是否同一权重。
- ffmpeg 仅作为编码/探测工具使用，其二进制未随游戏分发；游戏包只含编码后的 Opus/WAV 素材。
