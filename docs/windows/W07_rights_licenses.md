# W07 许可来源与内部/公开发行分级（S0 Windows）

日期 2026-12-04。本文件只记录**来源与分级**，不构成法律意见，也不替作者批准。原始待审记录（`handoff/windows-s0/licenses.yaml`）保持 `pending` 不变；作者明确批准后另记批准对象/哈希/范围，再更新导入清单。

## 总体分级

- **内部测试使用**：仅限 S0 内部预检/双机联调，`test_only:true`，不得进入公开发布包。
- **公开发行**：全部 `pending`，需作者质量审核 + 许可复核双通过，未批准前不得 `--apply` 或打包公开发布。

## 逐类许可来源

| 类别 | 素材 | 来源与版本 | 许可证据 | 内部测试 | 公开发行 |
|---|---|---|---|---|---|
| 图像 | 5 立绘 + 2 背景 | Illustrious-XL-v0.1（HF `OnomaAIResearch/Illustrious-xl-early-release-v0`，rev `dca0dac3…`）生成；u2net 去背 | Fair AI Public License 1.0-SD（`https://freedevproject.org/faipl-1.0-sd/`）+ 作者 TERM_OF_USE（本地副本 `licenses/Illustrious-TERM_OF_USE.txt`，SHA256 `dec7a599…`） | 可用（test_only） | 待审。模型卡表达对 monetization/闭源使用的保留；TERM_OF_USE 对输出有文字，非完整商业合规保证，需作者与许可复核 |
| 去背工具 | u2net 蒙版 | `danielgatis/rembg` 发布资源 `u2net.onnx`（SHA256 `8d10d2f3…`） | rembg 源码仓库 MIT；该发布未单独声明权重许可 | 工具使用，权重随工具不随游戏分发 | 待复核。游戏包只含去背后的 PNG，不分发 u2net 权重 |
| 音乐 | BGM_TEST_DAILY | ACE-Step 1.5（HF `ACE-Music/Ace-Step1.5`，rev `19671f40…`）生成 | 模型卡 `license: mit`；本地 MIT 副本 `licenses/ACE-Step-MIT.txt`（SHA256 `4bd5442a…`） | 可用（test_only） | 待审。MIT 文件是仓库许可，不等于对全部权重的单独授权充分证据；模型卡称输出可商用仍需作者/许可复核 |
| 音效 | tape.wav / rain.opus | 本轮 numpy/FFT 确定性合成，无第三方样本 | 复现脚本 `scripts/sfx_gen.py`（可核查） | 可用 | 待作者质量审核；合成代码自持 |
| 引擎/工具 | Ren'Py、ComfyUI、ffmpeg、VNCCS | Ren'Py 8.6.2、ComfyUI 0.47.0、ffmpeg N-129501(GPL 构建)、VNCCS 3.4.4 | Ren'Py 自带许可随包；ffmpeg 仅制作端工具不分发；VNCCS MIT 副本 `licenses/VNCCS-MIT.txt`（SHA256 `62b3f08f…`），未用于最终立绘 | 制作工具 | 游戏包仅含 Ren'Py 引擎与其许可；生成工具不随包 |

## 与清单的一致性

- `handoff/windows-s0/manifest.yaml` 与 `licenses.yaml` 的 10 条记录全部 `quality_status: generated`、`license_status: pending`、`test_only: true`，未改动。
- 本轮未 `--apply`、未打包公开发布；作者确认质量与内部使用后可进入导入，公开发行另走许可复核。
