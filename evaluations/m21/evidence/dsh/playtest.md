# M21 V2 匿名试玩入口（本地，不公开）

## V2 单版本（推荐作者体验）

```sh
cd /Users/Admin1/Projects/mygal
RENPY_PATH_TO_SAVES="$PWD/.local/m21/saves-v2" \
  .local/sdks/renpy-8.6.2-sdk/renpy.sh .local/m21-playtest/v2-project run
```
标题/菜单/文件不显示组别或模型；固定 runtime 8abf492、Ren'Py 8.6.2.26112614。作者只接触该 project。

## SC002 单场入口（泛化验证）

```sh
RENPY_PATH_TO_SAVES="$PWD/.local/m21/saves-sc002" \
  .local/sdks/renpy-8.6.2-sdk/renpy.sh .local/m21-playtest/sc002-project run
```

## 内部对照入口（V2 vs R1-C，不给作者盲评）

```sh
RENPY_PATH_TO_SAVES="$PWD/.local/m21/saves-compare" \
  .local/sdks/renpy-8.6.2-sdk/renpy.sh .local/m21-playtest/v2-vs-r1c-project run
```
- 该入口为 Codex blind 工具生成的两版本随机编号工程，真实映射在 `.local/m21-playtest/v2-vs-r1c-map.local.json`（gitignore，不公开）。
- **对照限制**：R1-C 版本在生成测试套件 `preferences_rollback` 有 1 条断言失败（legacy board × 固定测试模板交互差异），两路线/存读档通过；因此不把它作为有效盲评对照，作者只看 V2 单版本。两版本均使用同一素材/编译器/UI。

## 截图

`evaluations/m21/evidence/dsh/{SC001-v2,SC002-v2}/frames/` 为真实引擎逐句 PNG 抽样；完整帧在本地 `.local/`。
