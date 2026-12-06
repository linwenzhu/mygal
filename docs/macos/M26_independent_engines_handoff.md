# M26 · 独立工程验收交接

Generator `beb7bb437a5f77a09df3e9a222469403341196b7`，Game `bb7abbde4cec557997a32c5ccd423043a92fb341`。两端提交已在本机独立 Git 历史，完整代码随本机 Git bundle 交付。目标远端仍为 public，因此两端私有发布 pending。旧仓库的 feature/m26-decouple 提供协议、可合法传输的黄金包和脱敏证据。[迁移台账](M26_architecture_migration.md)

## 本机执行结果

| 范围 | 实测 |
| --- | --- |
| Generator | 独立检出 `clean-mygal-generator/delivered` 及自己的 Python 3.12 环境，拒绝出站 IP、旧源码、Game 和 SDK 读权限。6 项测试通过；Beacon 合成审批、冻结和导出重复生成字节一致。另在同策略下重建 SC001 |
| Game | 独立检出 `clean-mygal-game/code` 及自己的 Python 3.12 环境，拒绝出站 IP、旧源码和 Generator 源/工作区。19 项测试通过。实际两种内容包通过导入、编译及 Mac Ren’Py 实机 |
| SC001 内部参照 | Ren’Py 8.6.2.26112614，1 场景、2 路线、48 项文本/选项，路线逐句断言 35/36 |
| Beacon 黄金包 | 同 SDK，2 场景、2 路线、13 项文本/选项，逐路线 9/9 个交互断言。跨场景时 true/false 决策状态维持到分支共享段，存档与跨进程恢复观测到正确状态 |
| 交互与画面 | 两包的选择、保存、跨进程读档、自动偏好和回滚均通过；采集逐句与动作中间帧。抽看两段共享画面，角色分居左右、对白可读。音频频道有日志，实际听感 unknown |
| 故障回归 | 坏哈希、错误版本、非法路径/媒体/脚本、未授权内容、坏图、状态泄漏和失败导入不污染旧版本。M24 历史失败首稿重现共有段错误，有限修复建议证明两条来路相同，未自动覆盖原包。旧 M21/M24/M25/R1 的 88 项原测试通过 |
| 玩家包 | 从隔离 Game 构建原创 Beacon 的内部 Mac app ZIP。解压到独立目录，在外部 SDK、两端源码与出站网络受限时启动到 GL2。包内有 Ren’Py 自带运行时与受管编译脚本。无 Generator、私有审批、草稿或测试钩子 |
| 尚待核验 | Windows 原生与真实 DSH 操作，现场音频试听，正式发行。两个目标的私有远端交付待发布权限条件满足。真实模型请求 **0** |

两边的 uv 锁复用固定的依赖版本，Game 去掉制作端 PyYAML。实机测试各自的本地解释器使用已安装的对应锁定包建立分离环境。当前机器的 uv 离线 wheel 缓存未覆盖重新初始化所需的所有 wheel，故没有把空缓存的 `uv sync --offline` 记为通过。实际独立运行的阻断策略验证不依赖旧工程。 [脱敏实机记录](../../handoff/m26/evidence.json)

## DSH／Windows 复现入口

有权限的目的地核验为私有后，从指定固定提交获取对应工程。Mac 可立即使用本机的独立工程，无需从旧仓库加载运行时代码。两个工程分别进入各自目录，设置各自的 Python 3.12/uv。允许的依赖源安装好后可离线运行。Windows 先继续 W15，再用同一黄金包原生验收。未授权的 S0 彩图/音乐不用作 Windows 必要输入。

```sh
# 从旧仓库的 M26 迁移分支生成同一只读包。
python3 tools/m26/portable_fixture.py "$LAB/beacon.mygal.zip"

# 在 Generator 的固定 checkout 单独执行。
uv sync --locked
uv run --locked python -m pytest -q
uv run --locked python -m examples.lighthouse "$LAB/beacon-repeat.mygal.zip" "$LAB/private-author"
uv run --locked python -m mygal_generator validate "$LAB/beacon-repeat.mygal.zip"

# 在 Game 固定 checkout 单独执行。
uv sync --locked
uv run --locked python -m pytest -q
uv run --locked python -m mygal_game import "$LAB/beacon.mygal.zip" "$LAB/installed"
uv run --locked python -m mygal_game.native "$LAB/beacon.mygal.zip" "$SDK" "$LAB/native"
uv run --locked python -m mygal_game run "$LAB/installed" Beacon Lampwatch --sdk "$SDK"
uv run --locked python -m mygal_game build "$LAB/installed" Beacon Lampwatch \
  --sdk "$SDK" --channel internal --package mac --out "$LAB/internal-build"
```

Windows 使用 Ren’Py 8.6.2.26112614 SDK 根目录、相同 v1 数据 SHA 与 `--package win`。各自原生发行包的 ZIP 字节按平台生成并留本地。存档命名绑定不同项目及精确版本。试听、旧版重建或退出后的实际回滚由各端留证，内部包不得用于公开发行。
