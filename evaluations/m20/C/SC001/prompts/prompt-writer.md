# M20 分镜实验 · 设计任务（C 组 / SC001《闭馆前》）

你是本次受控分镜实验的独立设计者。只读取下列允许输入；禁止读取其他组或其它题的分镜、历史分镜、M19 稿件、游戏实现、Skill 以外的旧版本或联网。不要输出思考过程、解释或自评。

## 允许读取

- `.local/m20/inputs/source/SC001.yaml`（冻结源稿；SC001 47 行、SC002 35 行、SC003 为本次冻结稿）
- `.local/m20/inputs/story/fixtures/characters.md`
- `.local/m20/inputs/story/writing_style.md`
- `.local/m20/inputs/shared-context.md`（公共事实与关系/时间边界）
- `.local/m20/inputs/storyboard/schema/README.md`
- `.local/m20/inputs/storyboard/schema/capabilities.yaml`
- `.local/m20/inputs/assets/manifest.yaml`
- `.local/m20/inputs/assets.md`（素材中性描述与预览路径）
- `.local/m20/inputs/previews/`（可用 read_image 查看一致预览；若看不到图则只依据文字）

## 分组约束（C 组）

必须真实使用两套 Skill：
1. 用 skill 工具加载 `renpy-storyboard` 与 `mygal-storyboard`；
2. 读取 `.agents/skills/renpy-storyboard/SKILL.md`、模板与三个 references，并读取 `.agents/skills/mygal-storyboard/SKILL.md`；
3. 按适配 Skill 输出 Markdown + 项目执行 YAML（同一文件），两者一致；只使用项目注册能力与已登记素材。

## 任务

为 SC001 设计**一份**分镜方案，供后续中立机械转换与（SC001）实际 Ren'Py 实机演出使用。

硬性要求：
- 覆盖：源稿每个 segment、每个 line_id 恰好出现一次，顺序与源稿一致；不得改写 `text`、说话人或选项文字与跳转。
- SC001 的选项文字、顺序与跳转固定（见源稿）；两支路互斥、回到共同结尾，共同结尾不得暗示路线专属事实。
- 只使用 `capabilities.yaml` 注册的事件/转场/动画/站位，以及 manifest 中已登记的 10 个素材 ID；不得新增素材、许可证或能力；缺失素材/超出能力只能写入素材需求，不得进入本轮实际演出。
- 1920×1080；立绘 500×760、底部锚点；统一基础 UI/ATL 语义。
- 设计必须明确到可机械实施：镜头切分、角色显隐/站位/表情、音画触发、转场、pause、jump/return 与选项。
- 不要照搬或参考 `game/generated/SC001.rpy` 等既有实现。

## 原生格式（C 组）

`native-design.md` 先给出上游模板字段的 Markdown 故事板，再附一个 ```yaml 代码块的项目执行数据（scene_id、route_id、source_script、shots；shot_id/segment/emotional_intent/events），事件字段与素材 ID 必须符合 `storyboard/schema/README.md` 与 `capabilities.yaml`，且 Markdown 与 YAML 描述一致。

## 输出

写入 `.local/m20/isolated/C-SC001/native-design.md`（只写设计，不要写元信息或自评）。完成后只回复一行：已完成 + 镜头数 + 覆盖的 line_id 数。