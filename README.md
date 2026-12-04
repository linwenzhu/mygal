# MyGal

原创中文视觉小说工程。S0 内部测试场景《闭馆前》使用临时角色、占位素材和两个可达分支。正式企划由作者确认。

## 运行游戏

安装 [Ren’Py 8.6.2 SDK](https://www.renpy.org/latest.html)。从 Launcher 选择仓库或执行以下命令。

```sh
export RENPY_SDK=/absolute/path/to/renpy-8.6.2-sdk
export RENPY_PATH_TO_SAVES="$PWD/.local/saves"
"$RENPY_SDK/renpy.sh" "$PWD" run
```

在 Windows 可从 Launcher 运行本项目或测试包。游戏包含开始、存读档、历史、自动、已读快进、回滚与音量设置。

## 开发和检查

```sh
uv sync --locked
bash tools/install_skills.sh
uv run --locked python -m pytest
uv run --locked python -m tools.validate_assets --probe-audio
uv run --locked python -m tools.validate_story
uv run --locked python -m tools.validate_storyboard
uv run --locked python -m tools.check_dialogue
"$RENPY_SDK/renpy.sh" "$PWD" lint --error-code
"$RENPY_SDK/renpy.sh" "$PWD" test s0.save_and_stay
"$RENPY_SDK/renpy.sh" "$PWD" test s0.reload_and_return
"$RENPY_SDK/renpy.sh" "$PWD" test s0.preferences_and_skip s0.atl_registry
```

后两个剧情测试使用同一测试存档目录，先执行保存，再新起进程读档。准备新一轮验收时用新的 `RENPY_PATH_TO_SAVES`。`ffprobe` 用于核验素材音频。项目级 Skill 的固定版本由安装脚本拉取，打开新的 Codex 会话后显式调用。

## 制作文件

- [游戏企划模板](docs/game_design.md) · [技术与写作流程](docs/technical_design.md) · [路线图](docs/roadmap.md) · [决策历史](docs/decisions.md)
- [分镜数据协议](storyboard/schema/README.md) · [Windows 素材交付](handoff/README.md) · [S1 及分镜对照](evaluations/README.md)
- [S0-macOS 验收](docs/macos/S0_macos_acceptance.md) · [原始依赖调研](docs/dependency_research.md)
