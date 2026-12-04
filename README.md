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
uv run --locked python -m tools.check_dialogue --strict
uv run --locked python -m tools.release_gate
bash tools/test_renpy.sh
```

程序在临时工程与独立存档中启动三个进程，先保存，再重启并读档。`ffprobe` 用于核验素材音频。项目级 Skill 的固定版本由安装脚本拉取，打开新的 Codex 会话后显式调用。

`tools.release_gate` 汇总发行阻塞项（`test_only` 素材、fixture 或未批准剧本、未入库媒体）。公开/发行构建前必须运行；当前 S0 fixture 测试树会被拦截，不得作为正式发布包。

## 制作文件

- [游戏企划](docs/management/game_design.md) · [技术架构](docs/management/architecture.md) · [路线图](docs/management/roadmap.md) · [决策历史](docs/management/decisions.md) · [进度](docs/management/progress.md)
- [任务入口](docs/tasks/README.md) · [审阅记录](docs/reviews/README.md) · [分镜数据协议](storyboard/schema/README.md) · [Windows 素材交付](handoff/README.md) · [S1 及分镜对照](evaluations/README.md)
- [S0-macOS 验收](docs/macos/S0_macos_acceptance.md) · [原始依赖调研](docs/dependency_research.md)
