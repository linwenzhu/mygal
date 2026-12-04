# 原创视觉小说前期调研

2026 年 12 月 4 日 · 依据《AI 辅助视觉小说开发企划设计书》V1.0

## 立项结论

建议保留 Ren’Py 8.x、简体中文、离线固定剧本、Windows 与 macOS 首发、itch.io 优先这组决策。制作顺序沿用企划的三个关口：约 1,500 字全流程 PoC、约 3,000 字正式垂直切片、约 12,000 字公开 Demo。第一段证明流程和交互，第二段检验正式故事、美术和 UI 能否成立，第三段按实测产能扩展。题材、主要人物、艺术风格和商业化目标留待作者确定。

当前优先解决三个问题。第一，同一角色切换表情时能否保持身份、五官和站位。第二，简体中文对白、选项、存读档能否在两台机器的游戏包中正常工作。第三，批准的台词和素材能否经过分镜准确进入游戏。Windows RTX 3060 承担第一轮本地图像及音乐生成，Mac 承担剧本、集成与 macOS 验收，两台机器各自测试对应发行包。

## 六项核心依赖

以下是可追溯的候选版本和源码检查点。各工具组合通过实测后再将版本、工作流及模型文件锁入项目。

### Ren’Py

以官方稳定版 **8.6.2** 作为 S0 候选。直接使用 SDK 和 Launcher 的项目模板、Screen Language、ATL、内置存读档及音频通道。CLI 提供 `lint --error-code` 和 `test`，自动化覆盖选项可达和变量状态，另在两台真机验收布局、音频及存读档。SDK 自带运行环境。引擎主要采用 MIT，发行包另包含 LGPL 等依赖，按官方许可页处理相应发行义务。新建项目时把字体授权、简体中文字形覆盖、引号、标点换行和窗口缩放一并纳入首次验收。 [稳定版下载](https://www.renpy.org/latest.html) · [CLI](https://www.renpy.org/doc/html/cli.html) · [自动化测试](https://www.renpy.org/doc/html/testcases.html) · [引擎与模板许可](https://www.renpy.org/doc/html/license.html) · [发行包](https://www.renpy.org/doc/html/build.html)

### Oh Story

已核对 **v0.13.1**，MIT，核心脚本要求 Node.js 18+。上游提供 Codex 的仓库级 Skill 入口和 `story-setup` 部署路径。完整部署还会写入项目 hooks 和 agent 配置。建议从隔离项目起步，先检查安装会写入的文件，再验证一次 `story-review` 的 `solo` 模式及一段测试文本的诊断。值得复用的是场景前置检查、伏笔和人物已知信息追踪、独立审稿及文风诊断。AVG 适配应以人物声线、潜台词、阅读停顿以及画面与对白的分工为准。连载爽点、章末钩子与平台打分只在原版对照组保留。正式路线状态仍须按路线保存，避免一条支线发生的事件被写进另一条支线的人物记忆。 [版本](https://github.com/zenstory-ai/oh-story-claudecode/releases/tag/v0.13.1) · [许可](https://github.com/zenstory-ai/oh-story-claudecode/blob/v0.13.1/LICENSE) · [Codex 部署说明](https://github.com/zenstory-ai/oh-story-claudecode/blob/main/docs/hosts.md#codex) · [审稿实现](https://github.com/zenstory-ai/oh-story-claudecode/blob/v0.13.1/skills/story-review/SKILL.md) · [文风诊断](https://github.com/zenstory-ai/oh-story-claudecode/blob/v0.13.1/skills/story-deslop/SKILL.md)

### renpy-agent 与 renpy-storyboard

检查了主分支 `9664c1a`。其分镜 Skill 按镜头记录画面、角色状态、台词、音效、转场与玩家操作，示例以 Markdown 表达并内嵌台词。完整流水线需 Node.js 20+、pnpm 10.32.1，集成步骤涉及外部服务密钥，示例固定 Ren’Py 8.3.4。更关键的是 `package.json` 声明 `UNLICENSED`，根目录 `LICENSE` 查询为 404。当前采用企划书已有的自定义分镜方案，取得明确授权后再考虑引入上游 Skill 或代码。推荐最小接口为 `scene_id`、有序 `events`、场景内 `line_id`、素材 ID 和选项跳转目标，文本由审核稿按 ID 提供。首场直接用 Ren’Py 写出并校对，待格式稳定再做批量转换。 [固定提交](https://github.com/little-KaoKao/renpy-agent/commit/9664c1af2d9e2920dcf1d00134e37417770984be) · [安装说明](https://github.com/little-KaoKao/renpy-agent/blob/9664c1af2d9e2920dcf1d00134e37417770984be/README.md) · [包声明](https://github.com/little-KaoKao/renpy-agent/blob/9664c1af2d9e2920dcf1d00134e37417770984be/package.json) · [分镜实现](https://github.com/little-KaoKao/renpy-agent/blob/9664c1af2d9e2920dcf1d00134e37417770984be/resources/renpy-storyboard/SKILL.md)

### ComfyUI

将 **v0.47.0** 记录为候选检查点，代码采用 GPL v3。按官方说明选择 Windows NVIDIA 便携版作为可单独保留的测试环境。先用一个内置节点工作流确认 CUDA，再装 VNCCS 及首个工作流明确需要的自定义节点。便携包有独立 Python，手装时上游推荐 Python 3.12–3.14，并指出 3.15 可能遇到依赖或自定义节点兼容问题。Mac 有 Apple Silicon 路径，可作为备选。游戏包只需要已经审核的素材。 [候选版本](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.47.0) · [代码许可](https://github.com/Comfy-Org/ComfyUI/blob/v0.47.0/LICENSE) · [安装条件](https://github.com/Comfy-Org/ComfyUI#installing) · [Windows 便携版](https://docs.comfy.org/installation/comfyui_portable_windows) · [Desktop](https://docs.comfy.org/installation/desktop/overview)

### VNCCS

代码采用 MIT。核对的主分支 `425ecd9` 声明 **3.4.4**，已查到的 **3.3.0** 发布快照可作回退，工作流与节点应取自同一快照。Character Creator、服装和 Emotion Studio 对应最初的立绘制作需求，另有背景和 CG 工作流。Easy Install 是 Windows 安装器，手动安装则让 VNCCS 与 ComfyUI 共用 Python。首轮直接验证一件服装、固定底图和两种表情，避免把姿势、服装、换脸和背景同时放进一轮实验。  
模型选用时逐项看 checkpoint、编码器、VAE、LoRA 和输出许可。当前可优先调查 **Anima** 的确切版本与配套权重，官方模型卡明确列有为商业游戏制作图像的情形。Qwen-Image-2.1 的公开研究许可涉及商业使用限制。FLUX.2 Klein 9B 的本地权重使用范围与合规生成后图像的使用范围各有条款。项目如采用 Illustrious，需选清楚具体版本并核对衍生及混模来源。 [3.4.4 源码](https://github.com/AHEKOT/ComfyUI_VNCCS/blob/425ecd901deb4e87de067077ce8b0b24ac4a36e0/pyproject.toml) · [3.3.0 发布](https://github.com/AHEKOT/ComfyUI_VNCCS/releases/tag/3.3.0) · [代码许可](https://github.com/AHEKOT/ComfyUI_VNCCS/blob/425ecd901deb4e87de067077ce8b0b24ac4a36e0/LICENSE) · [Windows 安装器](https://github.com/AHEKOT/VNCCS_Easy-Install) · [表情工作流](https://github.com/AHEKOT/ComfyUI_VNCCS/wiki/Emotion-Studio) · [模型许可索引](https://github.com/AHEKOT/ComfyUI_VNCCS/blob/main/MODEL_LICENSES.md) · [Anima 模型卡](https://huggingface.co/circlestone-labs/Anima) · [Qwen 模型许可](https://huggingface.co/Qwen/Qwen-Image-2.1/blob/main/LICENSE) · [FLUX 模型许可](https://huggingface.co/black-forest-labs/FLUX.2-klein-9B/blob/main/LICENSE.md)

NovelAI 可作为同一底图的在线对照。官方文档目前注明，Precise Reference 与局部重绘联用限 V4.5，多个角色参考在一次生成中可能混合。首轮适合对照单人表情的稳定性，双人 CG 单独评估。 [NovelAI 参考图文档](https://docs.novelai.net/en/image/precisereference/)

### ACE-Step 1.5

原仓库地址跳转至 ACE-Music。记录 **v0.1.8** 为候选发布快照。代码和已查的官方基础模型仓库都标注 MIT，额外模型与音频参考仍分别留档。上游项目声明 Python `>=3.11,<3.13`，用独立环境，避免共用系统 Python 3.15。Windows 提供 CUDA 启动脚本，macOS 脚本启用 Apple Silicon MLX。S0 以 2B Turbo、单条 20–30 秒纯音乐为目标，优先验证导出、游戏内衔接与三次连续循环。预先核对首次启动会拉取的权重和磁盘占用。 [发布](https://github.com/ACE-Music/ACE-Step-1.5/releases/tag/v0.1.8) · [代码许可](https://github.com/ACE-Music/ACE-Step-1.5/blob/v0.1.8/LICENSE) · [Python 约束](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/pyproject.toml) · [模型卡](https://huggingface.co/ACE-Music/Ace-Step1.5) · [安装](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/zh/INSTALL.md) · [显存分档](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/zh/GPU_COMPATIBILITY.md)

## 双机测试与本次实测

| 环境 | 已知配置 | 分工 |
| --- | --- | --- |
| Mac | 本机实测 Apple M3、16 GB 统一内存、macOS 26.6.2、约 26 GiB 可用磁盘 | Codex、剧本、Ren’Py 集成与 macOS 包验收。ACE-Step MLX 是可验证的备选 |
| Windows | 用户提供 RTX 3060。具体显存、驱动、系统内存和磁盘尚未测量 | ComfyUI、VNCCS 及 ACE-Step 的首轮 CUDA 验证，以及 Windows 包验收 |

NVIDIA 官方列出桌面 RTX 3060 的 12 GB 和 8 GB 版本，笔记本 RTX 3060 为 6 GB。在 Windows 实测时先采集 GPU 型号、专用显存和驱动版本，并另记系统内存与剩余磁盘。 [桌面规格](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3060-3060ti/) · [笔记本规格](https://www.nvidia.com/en-us/geforce/laptops/30-series/) · [NVIDIA SMI 文档](https://docs.nvidia.com/deploy/nvidia-smi/)

```powershell
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

| 专用显存 | 图像验证顺序 | 音乐验证顺序 |
| --- | --- | --- |
| 12 GB | 先用单图、一个底模、两种表情跑通节点链，再测较大分辨率与服装变化 | 2B Turbo 单条短曲。首轮完成后，再比较较小 LM 对提示词跟随度的提升 |
| 8 GB | 单图、小尺寸局部重绘起步。记录显存峰值和每张时间，再提高到实际工作尺寸 | 2B Turbo 单条短曲。显存有余量时再测 0.6B LM |
| 6 GB | 先验证轻量单图及局部编辑。资源不合适时用已有底图和在线编辑完成首场对照 | 先按上游低显存路径做 DiT-only 单条，采用界面检测的卸载和量化设置 |

表中的排序是测试方案。支持哪些工作流、速度和合格率取决于实测时的模型组合、分辨率、内存和磁盘。第一轮分别运行图像与音频工具，记录模型文件、首次加载时间、单张或单曲耗时、峰值显存、失败原因和可用成品数量。 [VNCCS 安装与节点说明](https://github.com/AHEKOT/ComfyUI_VNCCS/wiki/Installation-and-Updates) · [ACE-Step 显存分档](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/zh/GPU_COMPATIBILITY.md)

**实际运行结果。** GitHub 接口确认 `linwenzhu/mygal` 的默认分支名为 `main`，内容查询返回仓库为空，提交查询返回 409。Mac 命令行的 `git ls-remote` 被本地代理连接错误阻断。已读取的企划来自用户附件。Mac 探测到 Node.js 26.12.1、Python 3.15.2、uv 0.12.7、FFmpeg 9.1 和 Codex CLI 0.153.4。用 FFmpeg 生成了一秒、48 kHz 的 PCM 16-bit WAV，再使用 `libopus` 转成 48 kHz Opus，`ffprobe` 两次均能读取。选择 `libvorbis` 的尝试返回编码器不存在。S0 可先用已经验证可编码的 WAV 与 Opus，播放和切换仍须在 Ren’Py 内测试。 [项目仓库](https://github.com/linwenzhu/mygal) · [Ren’Py 音频格式](https://www.renpy.org/doc/html/audio.html)

## S0、PoC 与 Demo 的验收

| 阶段 | 最小交付 | 通过依据 |
| --- | --- | --- |
| S0 | 两名临时角色、两张背景、表情切换、ATL、BGM、一个二选一、标题菜单与存读档 | 两条路径均可结束。选项前保存，选一支后退出重开，读档可进入另一支。通过 Lint，Windows 和 macOS 均可启动并正确显示中文。至少一个图像路径、一个音乐路径各交付一个实际测试文件 |
| S1 | 三段临时细纲 × 直接扩写、原版 Oh Story、AVG 适配版，共九篇 | 固定模型和共同创作输入，打乱候选顺序。比较盲评总分、严重错误、人工修改分钟数和成本。采用企划的平均 80 分门槛，严重连续性错误单独判退 |
| S2–S3 | 同一底图的表情、同地点的昼夜版本、三种情绪的音乐候选 | 立绘导入游戏后快速切图，检查脸、轮廓和站位。背景叠图核对主要结构。评分前统一音量，连续播放三轮并记录接缝、情绪及授权 |
| S4 PoC | 约 1,500 字、2 名角色、2–3 张背景、1 张 CG、3 首 BGM、5 个音效、至少 1 个选项 | 记录生成次数、成品率、人工修改用时、单场景现金成本及两条路径的运行证据 |
| S5–S7 | 约 3,000 字正式切片通过验收，再扩展到约 12,000 字的完整 Demo | 让试玩者说明人物关系、关键选择及是否愿意继续。记录单次路线的实际阅读时长，并在发布前检查完整素材来源及两端发行包 |

首个场景先采用一个分支变量和一个汇合点。正式数据使用唯一的场景、台词和素材 ID。企划示例中的 `SC001` 与 `SC_001` 应在写入第一批文件前统一。校验至少覆盖未知或重复 ID、失效跳转、文件缺失、发行素材审核及授权状态、正式台词与游戏导出文本逐条一致。素材可以同时具有画质已通过和发行权待查两种状态，打包清单以两项均通过为准。 [Ren’Py CLI 与对白导出](https://www.renpy.org/doc/html/cli.html)

按企划的 **96–199 小时** 计算，八周平均每周约 **12–25 小时**。约 40 张角色立绘来自四套角色服装组合各十种表情。S2 应据首件服装的实际合格率和人工分钟数，重估剩余差分成本，再决定何时开始批量制作。预算中的 ¥150 是 ¥750 基础预算的 20%，占 ¥900 总预算约 16.7%。云 GPU 作为对应本地瓶颈的备选，首次采购依据应是本地跑不动、返工时间或质量的实测记录。

## 参考作品

以下观察来自开发者商店页和官方资料。三部作品对应不同的观察问题，当前未做完整试玩或市场规模估算。

| 作品 | 对本项目的观察点 | 来源 |
| --- | --- | --- |
| *one night, hot springs* | 开发者标注约 30 分钟，提供简中及 Win/macOS 版本。可记录一次游玩的首个选择出现时间、主要场景复用和结尾带来的完成感 | [开发者 itch.io 页面](https://npckc.itch.io/one-night-hot-springs) |
| *ATRI -My Dear Moments-* Demo | 可下载且支持简中。适合观察开场如何交代人物目标、世界规则，以及文字、立绘和音乐各自何时介入 | [发行商 Steam 页面](https://store.steampowered.com/app/1230140/?l=schinese) |
| 《夏天的一天 — 香港 1986》 | 可观察两位核心人物、地域色彩和场景陈设如何构成辨识度。官方披露的美术量远高于本项目规划，评估以单场构图和美术统一度为主 | [开发者 Steam 页面](https://store.steampowered.com/app/1111370/?l=schinese) |

## 素材授权与发行

- 首发 itch.io 的项目编辑页设有 AI Disclosure。根据最终包实际包含的生成内容填写。后续 Steam Content Survey 关注随游戏发行并由玩家体验的 AI 辅助内容，包括美术、音频和叙事。记录获选素材的模型及来源，发版前依据最终包复核披露。 [itch.io 指南](https://itch.io/docs/creators/quality-guidelines#ai-disclosure) · [Steamworks 内容调查](https://partner.steamgames.com/doc/gettingstarted/contentsurvey)
- Suno 免费曲目按非商用处理，之后订阅通常不会自动追溯授权。拟采用的商业候选留存生成时的套餐、曲目 ID、官方允许的下载记录与条款日期。当前条款明确将获准下载列为商用条件。未获得所需权利的歌曲用清楚允许游戏分发的素材库曲目替换。 [Suno 当前条款](https://suno.com/terms) · [追溯授权说明](https://help.suno.com/en/articles/2425729)
- 授权记录应能追到工具、模型和附加权重版本、输入参考图或音频的来源、生成及人工处理记录、署名要求和许可证据。字体、音效和模板同样纳入发行检查。公开仓库中的候选素材与日志也按其各自许可和项目权限管理。

本次完成了公开来源与核心文件核查、Mac 硬件探测和音频转码测试。Windows 端的显存、驱动和模型吞吐量、Ren’Py Lint 与两个游戏包、Oh Story 的项目内调用，以及美术和音乐盲评均待 S0 或后续阶段实测。本次未产生付费调用或模型下载，也未修改 GitHub 仓库。

## S0-macOS 后续决策

作者在 S0-macOS 任务书中确认已获得 renpy-storyboard Skill 的复用授权。本项目正式采用该 Skill，并由项目级适配保留其分镜模板与原版演出知识库。授权范围限于 MyGal 中对该 Skill 的使用与适配。完整 renpy-agent 流水线及其外部 API 和 TypeScript 运行环境不进入技术栈。上文为立项阶段记录。 [更新决策](decisions.md) · [安装与调用记录](macos/M07_storyboard_skill.md)
