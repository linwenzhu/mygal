# M20 · 分镜演出质量对照实验（DSH 端）

本目录是 [M20 任务书](../../docs/tasks/m20_storyboard_comparison.md) 的 macOS DSH 交付。三题（SC001/SC002/SC003）× 三组（A 直接设计 / B 原版 renpy-storyboard / C 适配 mygal-storyboard）共 9 份分镜；SC001 三组另做同素材 Ren'Py 实际演出与统一匿名试玩入口。

## 固定条件

| 项 | 值 |
| --- | --- |
| 管理基线 | `origin/main` `f723094` |
| 固定内容提交 | `1dfc5c4bd911ad814044c368b32173d004a36212`（输入/技能） |
| 实机源 | `8abf49280db9fdff3378280174183cbe46b35faf`（game/UI/素材/校验器） |
| 模型 | `deepseek-official/deepseek-flash`，`reasoning_effort: high`（每个阶段 session 日志可见 provider/model） |
| Harness | DSH 0.2.2-rc.5；Ren'Py 8.6.2.26112614 |
| 上游 Skill | renpy-storyboard `9664c1af2d9e2920dcf1d00134e37417770984be`（5 文件逐字节比对通过） |
| 适配 Skill | mygal-storyboard（固定内容提交） |
| 输入 | 源稿、人物、文风、schema、capabilities、manifest、素材中性描述与预览；见 `inputs/` 与 `inputs/input-hashes.json` |

## 目录

```
inputs/                 冻结输入与哈希
A|B|C/SC001|SC002|SC003/  native-design.md、review.md、final-design.md、scene.yaml、asset_requests.yaml、mapping-notes.md、run.json、prompts/
tools/                  中立转换/渲染/构建脚本（convert_native_a/b/c.py、render_scene.py、build_group.py、build_blind.py）
runtime/generated/      SC001 三组机械渲染出的 .rpy；neutral_tests.rpy 为统一中性测试
evidence/               九份校验日志、SC001 运行时测试日志、匿名截图、技能版本、匿名入口说明
metrics.csv             逐组逐题客观指标（镜头/事件/表情/站位/动画/转场/停顿/音画/覆盖率/转换损失）
blind_scores.csv        仅表头，等待作者盲评（未预填）
```

## 流程

1. SC003 无冻结稿：独立会话按细纲/人物/文风/公共事实写 650–850 正文汉字，一次核对、至多一次修订，冻结为 38 行/3 段 source YAML（`inputs/SC003.yaml`，sha256 见哈希文件），三组共用。
2. 每题/组独立新会话：一次原生设计、一次独立结构/语义审查、至多一次修订。A 不加载 Skill；B 真实加载并读取 renpy-storyboard 的 SKILL/模板/三个 references；C 另加载 mygal-storyboard。技能加载逐阶段记录在 run.json 的 `skills.loaded_per_stage`。
3. 中立转换：统一规则把三组原生设计映射为项目 `scene.yaml`；C 组提取原生 YAML 仅规范化事件编码；A/B 由明确事件/模板字段机械提取。九份 scene.yaml 在冻结临时工程中全部通过 `validate_storyboard`（另跑 `validate_story`、`validate_assets`）。
4. SC001 三组从同一 runtime 8abf492 构建隔离工程：同一 10 素材、UI、字体、音量与起始状态，共用 `render_scene.py` 与中性测试；不改文案/选项/控制流。
5. 匿名入口：`tools/build_blind.py` 将三组随机映射为「试玩版本 1/2/3」，映射只写本地 gitignore 文件；入口与 6 张匿名截图在 `evidence/`，入口工程本身不提交。

## 已复测

- 9/9 `validate_storyboard` 通过（`evidence/validation.txt`）。
- SC001 三组：`check_dialogue --strict` 48/48、lint 0、两条路线、跨进程存读档、回滚重选、自动/快进、偏好全部通过；见 `evidence/runtime-tests.txt`。
- 匿名入口 lint 0；4 个测试用例通过（版本 1 两路线 + 跨进程读档，版本 2/3 冒烟）。

## 限制（如实记录）

- A 组镜头级动画（无 `character_id`，如全局 `close_up`/`slow_zoom`）保留在 scene.yaml，但共享 renderer 只实现角色级动画与转场，未进入实机；数量见 metrics 的 `camera_level_animation_unrendered`（A/SC002 14 处、A/SC003 1 处）。
- `asset_requests.yaml` 本轮为空对象：原生设计在自身「素材需求」段落记录了缺失道具/SFX/背景变体，但本轮没有缺失素材进入 scene.yaml 或实机，机械转换未生成请求条目；不是静默补齐。
- SC002/SC003 只做设计与结构化，未做实机（按任务优先级：SC001 三组先完成）。
- 运行时测试为统一中性断言；各组演出差异（表情/镜头/停顿）通过 scene.yaml 指标与匿名试玩体验评价，未为每组另写专属视觉断言。
- 未运行 Windows 实机；不发布内部包；未合并 main；未读取 M19 稿件或 Codex 结果。

## 作者盲评

入口命令与截图见 `evidence/anonymous-entry.md`；评分表 `blind_scores.csv` 仅含表头，分数由作者填写。原始组别映射不进入公开 Git。
