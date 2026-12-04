# SC002 候选 · 结构化与分镜 schema 校验记录

2026-12-04 · 分支 `feature/s0-macos-content`

## 对象

| 文件 | 作用 |
| --- | --- |
| `evaluations/dsh/SC002/SC002.yaml` | 结构化源稿（`scene_id: SC002`，两段，35 行，稳定 ID） |
| `evaluations/dsh/SC002/SC002-storyboard-C.yaml` | 适配版执行数据（8 镜，引用源稿 line_id 与已登记素材） |
| `evaluations/dsh/SC002/SC002-storyboard-C.md` | 适配版 Markdown 分镜 |
| `evaluations/dsh/SC002/SC002-storyboard-B-original.md` | 原版 `renpy-storyboard` 分镜 |
| `evaluations/dsh/SC002/DSH-SC002-draft.md` | 修订后的创作稿（686 汉字） |

候选不进入 `story/` 正式目录。为跑项目校验器，把 `SC002.yaml` 与 `SC002-storyboard-C.yaml` 复制进一个临时工程副本（`.local/validate-sc002/`，`gitignore` 内），其余目录与真实工程一致；不修改真实工程。

## 实际校验结果

```sh
# 临时工程（assets/story/storyboard/game 完整复制 + SC002 两个文件）
$ uv run --locked python -m tools.validate_story --root .local/validate-sc002
Story scenes: 2 verified

$ uv run --locked python -m tools.validate_storyboard --root .local/validate-sc002
Storyboard scenes: 2 verified

$ uv run --locked python -m tools.validate_assets --root .local/validate-sc002 --probe-audio
Assets: 10 verified

$ uv run --locked python -m tools.check_dialogue --root .local/validate-sc002
Ren'Py dialogue and options: 48 verified

# 严格集成模式：候选尚未接入 game/，应被拒绝（这是预期结果，不是失败）
$ uv run --locked python -m tools.check_dialogue --root .local/validate-sc002 --strict
SC002: missing Ren'Py script            # exit 1
```

严格模式在真实工程上通过（SC001 已集成）：

```sh
$ uv run --locked python -m tools.check_dialogue --strict
Ren'Py dialogue and options: 48 verified   # exit 0
```

负例（临时工程里把 SC002_SH01 的 L001 改成不存在的 `SC002_L999`）：

```sh
$ uv run --locked python -m tools.validate_storyboard --root .local/validate-sc002
sc002_intro: storyboard omitted, reordered or invented lines   # exit 1
```

负例跑完已恢复分镜，再次校验回到 `Storyboard scenes: 2 verified`。

## 三份产物一致性

| 检查 | 结果 |
| --- | --- |
| 适配 YAML 的 line_id 序列 vs 源稿 | 35 / 35，顺序一致 |
| 适配 Markdown 的逐句文本 vs 源稿 | 35 / 35，顺序与文本一致（去掉说话人前缀后逐字相等） |
| 原版 Markdown 的行号引用 vs 源稿 | 35 / 35，顺序一致 |
| source 中的 line_id 唯一性 | 35 个，无重复 |
| 适配 YAML 的 shot/segment 覆盖 | 8 镜覆盖两个段，段序 `intro → end`，每段事件顺序与源稿一致 |

## 演出能力与素材边界

- 适配 YAML 只使用 `capabilities.yaml` 注册的 `background / show_character / hide_character / music / stop_music / transition / dialogue / narration / jump` 与 `fade / dissolve / fade_in`。
- 素材只引用清单内已有 ID：`BG_TEST_ROOM_DAY`、`BG_TEST_ROOM_NIGHT`、`SPR_TEST_A_CASUAL_NEUTRAL`、`SPR_TEST_B_CASUAL_NEUTRAL`、`BGM_TEST_DAILY`。
- 没有新增素材需求：本片不使用 SFX，钟声、橡皮声、纸张声都留在文字层，不假定存在素材。若正式制作需要环境音，另行提交 `storyboard/asset_requests/`。
- 原版 Markdown 与适配版使用同一份源稿与同一素材/能力边界；原版按上游模板与命名习惯（`lin_yao` / `zhou_ning` / `center`），适配版使用项目注册 ID 与 `left/right` 站位。两版都不改写对白、旁白与剧情，且都没有新增选项。
