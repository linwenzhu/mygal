# M01 · macOS 环境与 SDK

| 检查项 | 实际结果 |
| --- | --- |
| macOS | 26.6.2，构建 25G83 |
| 架构与主机 | arm64，Apple M3，8 核（4 性能、4 能效），16 GB |
| 初始可用磁盘 | 约 26 GiB |
| Codex CLI | 0.153.4，`codex login status` 显示 ChatGPT 已登录 |
| Node.js / npm | 26.12.1 / 11.20.0 |
| Git | 2.55.0 |
| Python / uv | 系统命令为 3.15.2。uv 工程环境使用已安装的 3.12.14，uv 0.12.7 |
| FFmpeg | 9.1。测试素材使用 WAV (PCM S16LE) 和 Opus |
| 网络 | 默认沙箱连不上现有本地代理，直连 DNS 也不可用。经宿主自动审核后 GitHub、Ren’Py 文件下载和 Python 索引请求成功 |
| 工具安装 | 工作区内解压 Ren’Py SDK，并安装项目级 Skills。启动前扫描的常用应用目录未找到已安装的 Ren’Py |

SDK 为 Ren’Py **8.6.2.26112614**，内置 Python 3.12.8。通过官网下载 tar.bz2，解压到当前任务的 `work/sdks/`，未部署大型模型。 [官网下载](https://www.renpy.org/latest.html) · [SDK CLI](https://www.renpy.org/doc/html/cli.html)

```sh
curl -fL https://www.renpy.org/dl/8.6.2/renpy-8.6.2-sdk.tar.bz2 -o renpy-8.6.2-sdk.tar.bz2
tar -xjf renpy-8.6.2-sdk.tar.bz2
"$RENPY_SDK/renpy.sh" --version
"$RENPY_SDK/renpy.sh" "$RENPY_SDK/launcher" test default.new_project
uv sync --locked --python 3.12
```

Launcher 的 `default.new_project` 在有 macOS 图形会话时实际启动并由 Ren’Py 自带测试新建空白项目。报告为 1 个测试用例 passed、0 failed，4 个 hooks passed，耗时 4.516 秒。其临时目录由 SDK 自带测试清理。默认沙箱尝试因 WindowServer 图形子系统限制失败，允许本机 GUI 后成功。后续 CLI 验收固定 `RENPY_PATH_TO_SAVES` 到项目私有目录，避免读写个人存档。MyGal 工程的实测见最终验收文件。
