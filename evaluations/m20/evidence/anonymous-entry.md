# M20 匿名试玩入口（本地，不公开发布）

入口源码：`.local/m20/blind/project`（由 `evaluations/m20/tools/build_blind.py` 从固定 runtime 8abf492 与三份冻结 scene.yaml 生成）。
真实组别映射：`.local/m20/blind/anon-map.local.json`（gitignore，未提交；公开仓库不含映射）。

## 启动命令（macOS，本机直接运行）

```sh
cd /Users/Admin1/Projects/mygal
RENPY_PATH_TO_SAVES="$PWD/.local/m20/blind-saves" \
  .local/sdks/renpy-8.6.2-sdk/renpy.sh .local/m20/blind/project run
```

进入标题后开始游戏：菜单显示「试玩版本 1 / 2 / 3」，不含组别、模型或来源信息；每个版本从标题重新进入，开头会 stop music 并清空画面，避免上一版本状态串场。存档共用 Ren'Py 槽位，三条路线各自可存读档；要彻底隔离可删除 `.local/m20/blind-saves` 后重启。

## 已复测

见 `runtime-tests.txt`：入口 lint 0；4 个匿名测试用例通过（版本 1 两路线 + 跨进程读档、版本 2/3 冒烟）；截图在 `blind/`。

## 公开边界

不发布匿名内部游戏包、GitHub Releases/LFS 或网盘；仅本地内部试玩。Windows 试玩需后续由 Windows 端从固定源码本地生成（本轮不做）。
