# W11 · 原生 VNCCS 表情依赖补齐方案（只读调研，未安装）

2026-12-04（Asia/Shanghai）。依据最新审阅调度：`docs/reviews/2026-12-04-s0-w11-w12-m19.md`（origin/main `56eea48`）与 `docs/tasks/windows_deepseek.md` 的「最新审阅调度：W11/W12」——**未获作者安装授权前暂停 B；先明确 Impact Pack 及可能拆分子包/ultralytics 的版本、来源、许可、实际依赖和安装体积；仅在授权后有限安装并复测 B。**
本文档是执行端的调研结果与待批安装方案：**本机未安装任何新依赖、未改 ComfyUI、未下载 SAM/大模型、未重跑 A/C、未自行批准或合并 main。**

## 1. 结论先行

1. VNCCS 3.4.4 的 `VNCCS_EmotionsGenerator` 需要 **两个** 上游节点包，不是只装 Impact Pack 就够：
   - `FaceDetailer`（及 `SAMLoader`，仅 `use_sam=true` 时需要）→ **ComfyUI-Impact-Pack**；
   - `UltralyticsDetectorProvider` → **ComfyUI-Impact-Subpack**（上游 README 明确：“not part of the ComfyUI-Impact-Pack … install the ComfyUI-Impact-Subpack separately”）。
2. 已核清精确版本/来源/许可/依赖/体积，可执行安装（见 §4、§6）；实测需新增 **76.4 MiB 下载、约 229.1 MiB 安装磁盘**（不含已被 VNCCS 自动下载的 52 MB 人脸检测器）；**不需要** SAM 375 MB 权重，前提是按 §6 创建 `skip_download_model`。
3. 6 GiB 显存下原生 FaceDetailer 默认 `guide_size/max_size=1536` 会把脸部 crop 放大到最高 1536×1536（≈2.36 MP），**首次授权测试必须先降 `guide_size/max_size`（768 起，失败再 1024/640）**，否则可能 OOM；这是原生 B 能否在 6 GiB 上跑通的主要未验证风险。
4. 等待作者二选一：**（A）批准安装并只复测 B**，或 **（B）明确接受 C 作为 S0 替代**。未获授权前 B 保持暂停。

## 2. 依赖映射（VNCCS 代码 → 上游节点包）

| VNCCS 需要 | 提供方 | 上游依据 | 本机现状 |
|---|---|---|---|
| `UltralyticsDetectorProvider`（bbox 人脸检测） | **ComfyUI-Impact-Subpack** | `modules/subpack_nodes.py`；Impact Pack README 第 8 行明确分开安装 | 未安装 |
| `FaceDetailer`（脸部局部重绘） | **ComfyUI-Impact-Pack** | `modules/impact/impact_pack.py` `class FaceDetailer` | 未安装 |
| `SAMLoader`（可选） | ComfyUI-Impact-Pack | `modules/impact/impact_pack.py` `class SAMLoader` | 未安装；VNCCS 默认 `emotion_generation.use_sam=false`，**不需要** |

VNCCS 3.4.4 的 `requirements.txt` 未声明这两个节点包，只声明 Python 依赖；所以此前只装 VNCCS 时原生表情在 `_call_comfy_node` 处报 `Required node 'UltralyticsDetectorProvider' is not available`（原始 traceback 见 `handoff/vnccs-s0-experiment/logs/native_emotions_attempt1.log.json`）。

## 3. 精确版本、来源与许可（调研时点 2026-12-04）

| 组件 | 版本/固定点 | 来源 | 许可 | 备注 |
|---|---|---|---|---|
| ComfyUI-Impact-Pack | pyproject `9.4`，commit **`7185cc86a2552fbc2b50f5d1161c8396055474e6`**（2026-12-04T00:11:20Z，Main） | `github.com/ltdrdata/ComfyUI-Impact-Pack` | **GPL-3.0** | 无普通 GitHub Release（只有 evidence tag）→ 必须固定 commit |
| ComfyUI-Impact-Subpack | pyproject `1.3.6`，commit **`b4bf952cde06df01eb3deff27d6dc6a9fc9d464a`**（2026-11-25T15:22:46Z，main） | `github.com/ltdrdata/ComfyUI-Impact-Subpack` | **AGPL-3.0** | 提供 `UltralyticsDetectorProvider` |
| ultralytics（pip） | **8.4.226**（满足 Subpack `>=8.3.162`） | PyPI | **AGPL-3.0** | AGPL 传染性需作者/法务确认 |
| face_yolov8m.pt | revision `53cc19de382014514d9d4038601d261a7faa9b7b` | HF `Bingsu/adetailer`（VNCCS/Impact 固定下载） | **apache-2.0** | 52,026,019 B，SHA256 `717923c1…`，**本机已存在**（上次 VNCCS 尝试时自动下载），无需重下 |
| sam_vit_b_01ec64.pth（可选） | — | `dl.fbaipublicfiles.com/segment_anything` | Apache-2.0（Meta SAM） | **375 MB，本次不下载、不需要**（`use_sam=false`） |

许可影响：一旦安装并使用 Impact-Pack/Subpack，Windows 构建链会引入 **GPL-3.0 + AGPL-3.0** 组件（仅本地生产工具，不随游戏分发）；但 AGPL 的合规判断需作者明确，本文档不代为认定。

## 4. 实际依赖与安装体积（已实测，未安装）

### 4.1 Python 依赖

- Impact Pack `requirements.txt`：`segment-anything, scikit-image, piexif, transformers, opencv-python-headless, scipy, numpy, dill, matplotlib`
- Subpack `requirements.txt`：`matplotlib, ultralytics>=8.3.162, numpy, opencv-python-headless, dill`
- 本机已满足（ComfyUI 3.12.10 环境）：`torch 2.14.1+cu126`、`torchvision 0.29.1+cu126`、`numpy 2.5.4`、`scipy 1.18.1`、`pillow 13.0.0`、`psutil 7.2.2`、`PyYAML 6.0.3`、`requests 2.34.2`、`tqdm 4.70.1`、`transformers 5.21.0`、`opencv-python 5.1.0.95`（已提供 cv2）。

`pip 26.3` 在 ComfyUI 自带 Python 上 **dry-run**（`--dry-run --report`，未安装、未改环境）会新增 23 个包：

| 包 | 版本 | 下载/解包实测 |
|---|---|---|
| ultralytics | 8.4.226 | 1.4 / 4.2 MiB |
| scikit-image | 0.26.0 | 11.4 / 21.1 MiB |
| matplotlib | 3.11.2 | 8.9 / 22.2 MiB |
| **polars-runtime-32** | 2.2.0 | **48.9 / 156.3 MiB（最大项）** |
| polars | 2.2.0 | 1.0 / 4.7 MiB |
| fonttools | 4.69.1 | 2.8 / 13.9 MiB |
| 其余 17 个（segment-anything、piexif、dill、contourpy、cycler、imageio、kiwisolver、lazy-loader、nvidia-ml-py、pyparsing、python-dateutil、tifffile、ultralytics-platform、httpx、httpcore、ultralytics-thop、tzdata） | — | 合计约 1.5 / 6.7 MiB |
| **合计** | 23 包 | **下载 76.4 MiB / 安装 229.1 MiB** |

- `opencv-python-headless` 5.1.0.95 win_amd64 wheel 为 47,789,463 B；因本机已有同版本 `opencv-python` 提供 cv2，**计划跳过该包**（否则会重复安装/覆盖 cv2 文件），因此上表未计入。
- **dry-run 的安装列表中没有 torch/torchvision**：不会替换现有 CUDA 12.6 构建。
- 实测 wheel 与 SHA256 清单：`handoff/vnccs-s0-experiment/logs/native_dependency_research.json` 的 `wheels_local_cache_not_committed`（wheel 缓存在本地 `work/w11-deps/wheels/`，**不入库**）。

### 4.2 节点包与仓库体积

- Impact-Pack：固定 commit 的文件 checkout 实测 **5.8 MiB / 246 个文件**（GitHub API 的 178.6 MiB 是含历史的仓库对象大小，不是安装占用；`tests/` 1.8 MiB、`troubleshooting/` 1.4 MiB、`example_workflows/` 1.2 MiB 可忽略不计）。
- Subpack：约 **0.1 MiB**。

### 4.3 总磁盘增量

| 项 | 大小 |
|---|---|
| Python 安装（23 包） | 229.1 MiB |
| 两个节点包 checkout | ≈5.9 MiB |
| 新模型权重 | **0 B**（face_yolov8m.pt 已在本地 52 MB；SAM 375 MB 不装） |
| **合计新增** | **≈235 MiB**（另有 pip 缓存可选清理） |

## 5. 兼容性静态核对（未运行，列为待验证）

| 检查 | 结果 |
|---|---|
| ComfyUI 版本 | 本机 0.47.0（2026-12-01 构建，python 3.12.10，torch 2.14.1+cu126）；Impact Pack README 只写最低 ComfyUI 0.3.63（V8.24 注），无上限声明；两包 HEAD 与 ComfyUI 0.47.0 同为本轮（2026-12-01~04）代码 → **可能兼容，未验证** |
| VNCCS 调用契约 | 对照 Impact Pack 9.4 `FaceDetailer.INPUT_TYPES`：VNCCS 传入的 38 个参数（含 `wildcard`、`detailer_hook`、`scheduler_func_opt`、`tiled_encode/decode`、`noise_mask_feather`、`inpaint_model` 等）**全部存在**；`UltralyticsDetectorProvider` 返回 `(BBOX_DETECTOR, SEGM_DETECTOR)` 与 VNCCS 取值方式一致 |
| torch 影响 | dry-run 不安装/升级 torch、torchvision（保持 CUDA 构建） |
| cv2 | 计划跳过 `opencv-python-headless`，沿用现有 `opencv-python 5.1.0.95` |
| 前端 JS | 两包带 ComfyUI 前端扩展；VNCCS 的情绪流程是服务端节点调用，JS 只影响 UI 控件显示，不影响本专项节点图执行 |
| 未验证项 | 实际导入/注册、FaceDetailer 在 6 GiB 上是否 OOM、VNCCS→FaceDetailer 真实采样质量 |

## 6. 授权后的安装与有限复测方案

前提：作者明确批准安装；**不改系统权限**；不下载 SAM/大模型；不动 A/C 成果；不改 main。

1. 创建空文件 `ComfyUI/custom_nodes/skip_download_model`（上游 README NOTE3），阻止 Impact Pack 安装脚本下载 375 MB SAM 及 Subpack 多余的 hand/person YOLO。
2. 固定 commit 安装两个节点包（shallow）：
   - `ComfyUI-Impact-Pack` @ `7185cc86a2552fbc2b50f5d1161c8396055474e6`
   - `ComfyUI-Impact-Subpack` @ `b4bf952cde06df01eb3deff27d6dc6a9fc9d464a`
3. Python 依赖（跳过 headless cv2）：
   `python_embeded\python.exe -m pip install segment-anything==1.0 scikit-image==0.26.0 piexif==1.1.3 dill==0.4.1 matplotlib==3.11.2 ultralytics==8.4.226`
   （23 个包解析结果与体积见 §4；如需完全可复现可从本地 wheel 缓存离线安装。）
4. 重启 ComfyUI；核对 `/object_info` 出现 `FaceDetailer`、`UltralyticsDetectorProvider`，且 `import torch` 版本仍为 `2.14.1+cu126`。
5. **第一步只复测原生 B 的微笑 1 张**：固定现有 S0_TEST_B 底图与 `native_emotions_attempt1.graph.json` 同结构，但把 `emotion_generation.guide_size/max_size` 降到 **768**、batch 1；保存 workflow/history/GPU-RAM 采样/耗时/原始输出。
6. 微笑成功后再补其余 5 表情（最大 2 轮配置调整；OOM 则依次试 1024/640），复用现有 mask/指标/盲评/RenPy 切换测试做原生 B 对照。
7. 以下情况立即停止并报告原始错误：pip 试图替换 torch/torchvision；ComfyUI 启动或 VNCCS 节点注册异常；640 仍 OOM；注册后节点名/返回类型不符。

## 7. 待作者决定（二选一）

1. **批准安装**（Impact-Pack 9.4 @7185cc8 + Subpack 1.3.6 @b4bf952 + ultralytics 8.4.226 等 23 包，≈76 MiB 下载 / ≈235 MiB 磁盘，GPL-3.0 + AGPL-3.0；无需 SAM/大模型），随后仅复测 B。
2. **确认接受 C 作为 S0 替代**（C 为普通 ComfyUI 局部 inpaint + 固定底图合成，**非 VNCCS 原生**）；则 W11 以「一致性技术可行、原生未通过、作者接受替代」结项。

在作者回复前：B 保持暂停，不安装、不再跑 A/C；S0 表情质量结论维持「未批准」。

## 8. 证据与文件

- 结构化调研数据：`handoff/vnccs-s0-experiment/logs/native_dependency_research.json`（含 23 个 wheel 的 SHA256/下载/解包大小、仓库 tree 体积、dry-run 列表、兼容性核对、安装/复测/终止条件）
- 依赖缺口摘要（更新版）：`handoff/vnccs-s0-experiment/B_vnccs/environment_gap.json`
- 原生失败原始记录：`handoff/vnccs-s0-experiment/logs/native_emotions_attempt1.log.json`、`B_vnccs/native_emotions_attempt1.graph.json`
- 本地 wheel 缓存（不入库）：`work/w11-deps/wheels/`；调研脚本：`work/w11-deps/build_dependency_research.py`、`measure_sizes.py`
- W11 总验收报告：`docs/windows/W11_vnccs_expression_acceptance.md`
