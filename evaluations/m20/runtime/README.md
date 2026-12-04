# M20 runtime 可复现源码

- `generated/{A,B,C}-SC001.rpy`：由冻结 `scene.yaml` 经 `tools/render_scene.py` 机械渲染的 SC001 演出脚本（三组共用同一渲染器）。
- `neutral_tests.rpy`：统一中性测试（两路线/存读档/回滚/跳过/偏好），不包含旧 S0 的组专属视觉断言。

重建命令（runtime 从固定提交 8abf492 的独立 worktree）：

```sh
git worktree add --detach .local/m20/runtime 8abf49280db9fdff3378280174183cbe46b35faf
cd .local/m20/runtime && UV_CACHE_DIR=$PWD/.local/uv-cache uv sync --locked
cd - && UV_CACHE_DIR=$PWD/.local/uv-cache uv run --locked python evaluations/m20/tools/build_group.py \
  --runtime .local/m20/runtime --scene-yaml evaluations/m20/A/SC001/scene.yaml \
  --source evaluations/m20/inputs/SC001.yaml --out .local/m20/builds/A-native
```

`game/`、`.local/`、构建产物、匿名入口工程与真实映射均不入库。
