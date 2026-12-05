# M20 原工具与 R1 交接（DSH 侧）

来源：`feature/m20-dsh-storyboard` `7eb7eb5736dec34bfe41a88369221b48e010afea`；R1 交接：`feature/m20-r1` `152b438`。

## 工具

- `tools/convert_native_{a,b,c}.py`：原生设计→项目 `scene.yaml` 中立转换。
- `tools/render_scene.py`：旧共用渲染器（已知绝对动画/expression 隐式 slot 缺陷，见 `UNRESOLVED.md`）。
- `tools/build_group.py`：单组隔离工程（runtime 8abf492 + 固定素材/UI）。
- `tools/build_blind.py`：匿名入口构建（映射本地 gitignore）。
- 固定：runtime `8abf49280db9fdff3378280174183cbe46b35faf`、Ren'Py 8.6.2.26112614、renpy-storyboard `9664c1af...`。

## 复现

```sh
git worktree add --detach .local/m20/runtime 8abf49280db9fdff3378280174183cbe46b35faf
uv run --locked python evaluations/m21/m20-handoff/tools/build_group.py --runtime .local/m20/runtime \
  --scene-yaml <scene.yaml> --source <source.yaml> --out <out>
```

## 状态

可用：九份 SC001–SC003 scene.yaml 结构校验通过；SC001 三组旧实机 lint0/strict48/两路线/跨进程存读档测试代码；匿名入口代码。
已知缺陷（Codex 核心工具修）：真实 slot 几何（left/right bounds x=284/1136，center 710 与 right 重叠）、绝对动画改变底锚/缩放、expression 隐式 center、背景 scene 清层后的状态恢复、分支/rollback/load 状态一致、逐句真实帧。
本目录只交接可共享脚本与脱敏证据，不含游戏包、内部素材或匿名映射。
