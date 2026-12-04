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
# 构建入口：公开包 fail-closed 先跑 strict/素材/分镜/release gate，内部包单独
uv run --locked python -m tools.build_entry --channel internal --dry-run
uv run --locked python -m tools.build_entry --channel public --dry-run
bash tools/test_renpy.sh
```

程序在临时工程与独立存档中启动三个进程，先保存，再重启并读档。`ffprobe` 用于核验素材音频。项目级 Skill 的固定版本由安装脚本拉取，打开新的 Codex 会话后显式调用。

`tools.release_gate` 汇总发行阻塞项（`test_only` 素材、fixture 或未批准剧本、未入库媒体）。公开/发行构建必须走 `tools.build_entry --channel public`：它先跑严格台词、素材、分镜与 release gate，再在干净暂存目录构建，任一失败即中止；`--channel internal` 单独出内部包（同样跑严格台词，允许 `test_only`，不可对外）。`--out` 只允许新建目录，或复用带本项目管理标记的 `.local/build/<channel>`；已有其他目录、受保护源码目录（story/assets/handoff/game/.git 等）与 symlink 一律拒绝，避免误删。这些是构建入口的强制门禁，不是对任意 Ren'Py Launcher / 手动打包的全局拦截——绕过独立命令仍可能产生未验证包，不得因此宣称已验收。当前 S0 fixture 测试树会被公开入口拦截，不得作为正式发布包。

## 制作文件

- [游戏企划](docs/management/game_design.md) · [技术架构](docs/management/architecture.md) · [路线图](docs/management/roadmap.md) · [决策历史](docs/management/decisions.md) · [进度](docs/management/progress.md)
- [任务入口](docs/tasks/README.md) · [审阅记录](docs/reviews/README.md) · [分镜数据协议](storyboard/schema/README.md) · [Windows 素材交付](handoff/README.md) · [S1 及分镜对照](evaluations/README.md)
- [S0-macOS 验收](docs/macos/S0_macos_acceptance.md) · [原始依赖调研](docs/dependency_research.md)
