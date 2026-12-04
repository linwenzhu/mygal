# W01 Windows 环境实测

检测日期：2026-12-04（Asia/Shanghai）。原始证据见 `logs/hardware.json`、`logs/nvidia-smi-initial.txt`。

| 项目 | 实测 |
|---|---|
| 系统 | Windows 11 家庭版 中文版，10.0.26200 / build 26200 |
| CPU | Intel Core i7-11800H @ 2.30GHz |
| 物理内存 | 系统可见 16,624,952 KiB，约 15.85 GiB |
| GPU | NVIDIA GeForce RTX 3060 Laptop GPU |
| 专用显存 | **6144 MiB（6 GiB）**，初始占用 2124 MiB |
| NVIDIA 驱动 | 561.09；nvidia-smi 显示最高 CUDA 12.6 |
| CUDA Toolkit | PATH 中存在 v12.2 的 nvcc；与 PyTorch 自带 CUDA runtime 分开验证 |
| C 盘 | 总计 509,409,751,040 bytes；初始剩余 41,978,654,720 bytes |
| E 盘 | 总计 475,898,310,656 bytes；初始剩余 93,443,788,800 bytes |
| F 盘 | 总计 524,287,995,904 bytes；初始剩余 116,165,976,064 bytes |
| Python | py 启动器报告无注册解释器；发现 Anaconda Python 3.13.9，未装 torch，不用于本次生产 |
| Git | 2.45.2.windows.1 |
| uv | 0.12.3 |
| Node.js | 22.22.0 |
| FFmpeg | 初始 PATH 未发现，后续单独准备 |

## 网络与安装策略

沙箱内 CIM 查询失败，提升执行权限后成功取得上述硬件信息。直连 GitHub clone 连接重置，curl 超时；使用 Windows 已有代理 `127.0.0.1:7890` 后成功 clone 项目及上游源码，访问 GitHub 发布 API 和 Hugging Face 模型 API。

选用官方 ComfyUI v0.47.0 的 `nvidia_cu126` 便携包（1,999,512,675 bytes），不选需要更新 CUDA runtime 的默认包。下载和解压位于 `F:\MyGal-AI`，与 Git 仓库分离。第一轮只下载 Illustrious XL v0.1 官方 checkpoint（6,938,040,760 bytes），开启低显存和 CPU 卸载，单图单批次，不装不需要的 LoRA。ACE-Step 使用独立 Python 3.12 环境，不与 ComfyUI 共用 Python。图像和音乐推理顺序执行。

在 C/E/F 顶层、常见下载目录及已有 Python 路径的有限检查中未发现 ComfyUI 安装；未进行全盘递归扫描，因此不声称整台机器绝无其他环境。`E:\lora-models` 仅发现空训练日志。

## 仓库状态

从远程最新 main `e4b5899` 克隆，初始工作区干净，远程仅 main，已有文件为 `docs/dependency_research.md`。创建独立分支 `feature/s0-windows-assets`，保留原文件；不改公共配置、游戏核心或剧本系统。当前不存在游戏包，Windows 游戏验收等待双机集成。

CUDA 可用性和实际生成结果以最终验收报告及后续日志为准；nvidia-smi 的 CUDA 字段本身不代表 PyTorch 已可运行。
