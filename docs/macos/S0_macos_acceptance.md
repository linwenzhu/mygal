# MyGal S0-macOS 验收报告

2026 年 12 月 4 日 · `feature/s0-macos-core` · 版本 `0.1.0-s0`

**macOS 工程及内部测试包通过。** 《闭馆前》在干净环境中跑通了起稿、审稿、分镜、素材校验、双分支及存读档。macOS ZIP 解压后再次完成跨进程存档及读档。Windows ZIP 已构建和校验，真机验收及真实素材仍由 Windows 端完成。

## 按任务验收

| 任务 | 状态 | 实际交付或结果 |
| --- | --- | --- |
| M01 环境与引擎 | 已实测通过 | Ren’Py 8.6.2.26112614。Launcher 的新建空白工程用例通过。项目 Lint、原生测试及发行包运行通过。 [环境记录](M01_environment.md) |
| M02 工程初始化 | 已完成并验证 | 项目工作约定、uv 锁文件、开发及创作目录已建立。保留最初调研提交。 [README](../../README.md) · [AGENTS](../../AGENTS.md) |
| M03 Oh Story | Skills 已安装和调用。完整 hooks 未启用 | v0.13.1，项目级安装。起稿、solo 审稿和只读文风扫描实际完成。完整 hooks 与自定义 agent 的部署和信任留待启用时验证。 [安装与实测](M03_oh_story.md) |
| M04–M06 写作适配与资料 | 已实测通过，正式创作待作者审核 | AVG 12 条文风规范、资料模板、两名夹具角色和三个细纲。实际生成并审查 708 汉字测试稿。修订一轮后冻结为 internal_test、reviewing。写作九份盲评按 S1 执行。 [剧情源](../../story/fixtures/scripts/SC001.yaml) · [对照准备](../../evaluations/README.md) |
| M07–M09 原版分镜、适配和数据协议 | 已实测通过 | 原版固定提交 `9664c1a`，五个文件完整安装。原版与项目适配均在 Codex 中显式调用。输出 10 镜、47 个剧情行 ID、2 个明确选择项和替换素材需求。 [安装和授权](M07_storyboard_skill.md) |
| M10–M11 素材与校验工具 | 已实测通过，真实素材待交付 | Pillow 验证图像，ffprobe 校验音频，SHA256、目录约束及审核状态均有检查。pytest 25 项通过，包括临时交付包的预检、导入、反复执行与保留原件。 [交付接口](../../handoff/README.md) |
| M12–M14 最小游戏、ATL 和闭环 | 已实测通过 | 1920×1080，两个角色、背景和表情切换、原生 ATL、BGM 与 SFX、二选一和汇合、历史、已读快进、自动及音量。十个 ATL 均在用例及原生窗口正常播放速度下执行。台词和选项 48 项一致。 [场景代码](../../game/generated/SC001.rpy) · [演出源](../../storyboard/scenes/SC001.yaml) |
| M15 分镜对照 | 三组已实际生成，评分待作者 | A 为直接演出，B 为原版，C 为适配。C 已做成可玩工程。保持同一输入及 CLI 配置。 [三组结果](../../storyboard/comparison/README.md) |
| M16 实测与发行包 | macOS 实测；Windows 构建通过 | 5 项原生用例、32 项断言通过。解压 macOS 包后两个进程共 19 项断言通过。Windows 仅校验 ZIP 和 x86-64 PE 可执行文件。 [原始结果摘要](evidence/renpy-tests.txt) |
| M17 真实素材集成 | 受 Windows 交付阻塞 | 开始任务时远端只有 main，未取得 `feature/s0-windows-assets` 或其真实交付。当前运行的是自制占位资产。 [替换请求](../../storyboard/asset_requests/SC001.yaml) |
| M18 文档与复现 | 已完成 | 增补历史调研、授权记录、固定提交、安装脚本、测试日志和双机说明。 [依赖调研](../dependency_research.md) · [项目决策](../decisions.md) |

## 实测命令与输出

```text
uv run --locked python -m pytest -q          25 passed
uv run --locked python -m tools.validate_assets --probe-audio
                                             Assets: 10 verified
uv run --locked python -m tools.validate_story
                                             Story scenes: 1 verified
uv run --locked python -m tools.validate_storyboard
                                             Storyboard scenes: 1 verified
uv run --locked python -m tools.check_dialogue
                                             Ren'Py dialogue and options: 48 verified
RENPY_SDK=/absolute/path/to/renpy-sdk bash tools/test_renpy.sh
                                             Lint exit 0
                                             Test cases: 1 + 1 + 3 passed
                                             Assertions: 11 + 8 + 13 passed
```

隔离脚本排除了工作树原有的 `game/saves/`。早期复测发现 SDK 会同时扫描项目本地存档和指定存档目录，残留的另一轮测试存档可能触发覆盖或签名确认。最终用专用临时工程和全新存档重跑全部测试，复启读档继续使用同一次运行的目录。游戏关闭 Ren’Py Save Sync。音频用例核对音乐及雨声音轨实际进入播放状态、回滚换分支时雨声结束。主观混音和用户试听仍待开展。

发行包内的原生 AArch64 程序运行了 `s0.save_and_stay` 及 `s0.reload_and_return`。常规窗口测试另在源工程的临时副本运行，实际设为 1280×720 和 960×540，截图检查长句、中文内外引号和界面排版。主线默认画布仍为 1920×1080。

- [包内标题画面](evidence/01-title.png) · [选项](evidence/02-choice.png) · [中文对白与夜景](evidence/03-zh-dialogue.png) · [真实存档界面](evidence/04-save.png)
- [1280×720](evidence/1280x720.png) · [960×540](evidence/960x540.png) · [Ren’Py 运行日志](evidence/renpy-tests.txt) · [Codex Skill 调用证据](evidence/codex-invocations.md)

## 测试包与许可证

| 内部包 | 核验 | SHA-256 |
| --- | --- | --- |
| `MyGal-S0-mac.zip` | ZIP 完整。Intel 与 Apple Silicon 通用二进制，Apple M3 实际运行 | `d814d2700f162bc841eb5348f02cb184ffbe2a2e199a581a488fa586a71abb87` |
| `MyGal-S0-win.zip` | ZIP 完整。包含 `MyGal.exe` x86-64。Windows 实机待验收 | `5d5fd9d09fadd5b48cf31333b912d8bb9a664ec8e3ebf969f4764665c69911e9` |

用 SDK Launcher 的 `distribute`，目标为 `--package mac --package win --no-update`。打包输入只含游戏目录。两个包均含引擎许可证、字体 OFL 文件、游戏素材和编译后的 SC001 脚本。公开发行前需替换带 `test_only` 的资产、确认正式剧情及发行许可。macOS 包用于内部验证，Gatekeeper 的分发体验和公证未验收。 [占位与字体来源](asset_provenance.md) · [引擎许可](https://www.renpy.org/doc/html/license.html)

## Git 与后续验收

- 基线为 `e4b5899`，增加工程与写作流程的是 `1f63bda`，可玩文件及校验工具固化于 `b526e76a296afac8ad66c15ed98f46bec62a9427`。验收记录为其后独立文档提交。测试包在工作交付区提供，独立分支包含可复建源码。
- Windows 真机须确认解压启动、中文、音频及两条路线，在其分支提交 `handoff/windows-s0/manifest.yaml`、`licenses.yaml`、资源文件及实测记录。macOS 收到后用预检、导入和整套游戏测试复查。
- S1 按三个细纲制作九份匿名样本，统一模型、人设、字数及输入。盲评均分以 80/100 为初始门槛，严重角色或连续性错误单列，并记录人工修改时间。正式题材与设定仍由作者决定。
