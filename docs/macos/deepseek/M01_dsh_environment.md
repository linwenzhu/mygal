# M01 · DSH 环境与 SDK（内容端）

2026-12-04 · 分支 `feature/s0-macos-content` · 基线 `0feddb9` + main 管理文档合并

| 检查项 | 实际结果 |
| --- | --- |
| macOS | 26.6.2，构建 25G83 |
| 硬件 | Apple M3，16 GiB；工作盘可用约 23 GiB |
| DeepSeek Harness | 桌面版 0.2.2-rc.5（`Info.plist` 与 `dsh --version` 一致）；profile `desktop` |
| DSH 内置 Node / pnpm | Node 24.21.0 / pnpm 11.28.5（`runtime/versions.json`；pnpm 通过工作区包装脚本调用） |
| 系统 Node / npm | 26.12.1 / 11.20.0（仅用于 Skill 自带脚本） |
| Python | 系统 3.15.2；工程由 uv 使用 3.12.14（`uv 0.12.7`） |
| Ren'Py SDK | 8.6.2.26112614，下载解压到工作区 `.local/sdks/renpy-8.6.2-sdk`，未改系统 Python |
| FFmpeg | 9.1 |
| Git | 2.55.0 |
| 网络 | 走本机代理 127.0.0.1:7890；GitHub、npm、renpy.org 下载均成功 |
| 大型图像/音频模型 | 未安装（按任务要求） |

## 实际命令

```sh
# DSH CLI：桌面安装内置，不另装一份 DSH
ELECTRON_RUN_AS_NODE=1 "$DSH_NODE_EXECUTABLE" \
  "$DSH_INSTALL_DIR/lib/bin.js" --version
# 0.2.2-rc.5

# 工程 Python 依赖（uv 缓存与虚拟环境都放工作区，避免写入沙箱外）
export UV_CACHE_DIR="$PWD/.local/uv-cache"
uv sync --locked
uv run --locked python -V
# Python 3.12.14

# Ren'Py SDK（官方 8.6.2 tar.bz2，155 MB）
curl -fL https://www.renpy.org/dl/8.6.2/renpy-8.6.2-sdk.tar.bz2 -o renpy-8.6.2-sdk.tar.bz2
tar -xjf renpy-8.6.2-sdk.tar.bz2
./.local/sdks/renpy-8.6.2-sdk/renpy.sh --version
# Ren'Py 8.6.2.26112614
```

## 说明

- 本机已安装的 DSH 桌面版自带 Node 24.21.0 与 pnpm 11.28.5。工作区 `.local/bin/pnpm` 是一层包装脚本，用 DSH 内置 Node 执行随包 pnpm，避免向系统写入全局 pnpm；`.local/` 已在 `.gitignore` 中。
- `uv` 默认缓存位于用户目录、受 DSH 沙箱限制，因此统一设置 `UV_CACHE_DIR` 到工作区。该设置已写入本文命令，未改项目 `pyproject.toml`。
- Ren'Py SDK 位于工作区 `.local/`，与 Codex 核心端的 SDK 路径不冲突；核心端报告中的 SDK 版本相同（8.6.2.26112614），本轮复用同一版本重新验证，未重复下载两套。
- DSH 隔离测试使用工作区内的 `DSH_HOME=.local/dsh-home`，不写入真实 `~/.dsh` 的会话与配置；真实 `~/.dsh` 只用于本轮经用户任务书授权的 `@oh-story/dsh` 插件安装。
