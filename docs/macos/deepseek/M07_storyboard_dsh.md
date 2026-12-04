# M07 · renpy-storyboard 原版与 MyGal 适配版兼容验证

2026-12-04 · 分支 `feature/s0-macos-content`

## 对象与授权

- 上游：https://github.com/little-KaoKao/renpy-agent，`resources/renpy-storyboard`，固定提交 `9664c1af2d9e2920dcf1d00134e37417770984be`。
- 授权：作者在任务书确认已获 renpy-storyboard Skill 的复用与适配授权；范围限于 MyGal 内的 Skill、模板与引用知识库，不扩展到完整 renpy-agent 项目（其仓库 UNLICENSED）。本轮未复制上游代码进游戏工程，未公开分发上游原文。
- 安装：`tools/install_skills.sh` 把原版 5 个文件装到 `.agents/skills/renpy-storyboard/`，并把项目适配层固定为 `.agents/skills/mygal-storyboard/SKILL.md`。
- DSH 识别：`skill` 工具实际加载返回项目路径 `.agents/skills/renpy-storyboard`、`.agents/skills/mygal-storyboard`，说明 DSH 能识别共享 `.agents/skills`。

## 实际读取

两轮执行都完整读取了：

- 原版与适配 `SKILL.md`
- `assets/storyboard-template.md`
- `references/full-inventory.md`
- `references/effects-catalog.md`
- `references/renpy-mapping.md`

另读取 `storyboard/schema/README.md`、`storyboard/schema/capabilities.yaml`、`assets/manifest.yaml` 和指定源稿。

## 同一输入、两条执行

输入完全一致：`evaluations/dsh/SC002/SC002.yaml`（35 行，两段，无选项）、同一人物/素材清单、同一能力注册表、1920×1080、同一 run。

| 组 | 技能 | 产物 | 证据 |
| --- | --- | --- | --- |
| B · 原版 | `$renpy-storyboard` | 7 镜 Markdown（上游模板字段；`lin_yao` 第一人称视点不上立绘，`zhou_ning` center） | [SC002-storyboard-B-original.md](../../../evaluations/dsh/SC002/SC002-storyboard-B-original.md) |
| C · 适配 | `$mygal-storyboard` + 原版知识库 | 8 镜 Markdown + 执行 YAML（项目注册 ID、left/right、line_id 与素材引用） | [C Markdown](../../../evaluations/dsh/SC002/SC002-storyboard-C.md) · [C YAML](../../../evaluations/dsh/SC002/SC002-storyboard-C.yaml) |

两份产物都不改写对白、旁白与剧情，都不新增作者未批准的选项；原版与适配版的镜头切分可以不同（7 镜 vs 8 镜），这是两条 Skill 的独立判断，不是事实偏差。

## 兼容结论

| 验证项 | 结果 |
| --- | --- |
| DSH 识别共享 `.agents/skills` | 通过（`skill` 返回项目 base directory） |
| 原版 Skill 在 DSH 内执行 | 通过（7 镜，模板字段完整，附实施备注） |
| 适配 Skill 在 DSH 内执行 | 通过（同一镜头设计输出 Markdown + YAML） |
| 项目 schema 校验 | 通过（`validate_storyboard` 校验 2 个场景，见 [SC002-validation.md](../../../evaluations/dsh/SC002/SC002-validation.md)） |
| line_id 一致性 | 通过（YAML / 两份 Markdown 与源稿 35/35 一致，顺序相同） |
| 能力边界 | 通过（只使用注册转场/事件与已登记素材；无新素材需求） |
| 负例 | 通过（故意写不存在的 line_id → 校验器报 “omitted, reordered or invented lines”，exit 1） |
| 未验证项 | 未生成 `.rpy`、未在 Ren'Py 运行 SC002（候选未接入 game/，符合“测试稿和正式批准稿分开”）；原版模板的 lowercase 命名只出现在 B，C 使用项目 ID |

## 与 Codex 已有 A/B/C 对照的关系

- **没有覆盖** `storyboard/comparison/SC001-A-direct.md`、`SC001-B-original.md`、`storyboard/scenes/SC001.md`、`SC001.yaml`、`storyboard/asset_requests/SC001.yaml`。
- 本轮是新的输入（SC002），属于 DSH 端新增候选，放在 `evaluations/dsh/`，不与 SC001 基准比较分数，也不预填盲评表。
- 原版 skill 固定提交与安装路径与 Codex 报告一致（`9664c1a`），两轮均用同一版本，未出现版本漂移。
