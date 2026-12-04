# SC002《两张借书卡》独立审查（C 组）

性质：只读审查，未改动 `native-design.md`。依据：`./source/SC002.yaml`（冻结源稿）、本组 `native-design.md`、`story/characters.yaml`、`story/writing_style.md`、`shared-context.md`、`storyboard/schema/README.md`、`capabilities.yaml`、`assets.md`、`assets/manifest.yaml`（并用 `assets.md` 指向的素材预览核对视觉描述）。未读取其他组/其他题、历史分镜、M19 与游戏实现，未联网。

## 一、覆盖统计

- segment：2（`sc002_intro`：SC002_L001–L026；`sc002_end`：SC002_L027–SC002_L035）。
- line_id：35，全部恰好出现一次，顺序与源稿完全一致（脚本比对无缺、无重、无多）。
- 镜头：13（`sc002_intro` 10 镜 + `sc002_end` 3 镜）；每镜均含 `segment`、`emotional_intent`、`events`。
- 事件：69 条
  - background 2、music 1、stop_music 1、show_character 2、expression 10、animation 4、narration 15、dialogue 20、pause 13、jump 1
  - narration + dialogue = 35，与 line_id 总数相等；全部以 `line_id` 引用，无内联文本、无 choice、无分支。
- 时长：13 镜预估合计 296 秒（约 4 分 56 秒）；pause 合计 12.2 秒，单次 0.5–1.5 秒。
- 控制流：`sc002_intro` 末镜 `jump → sc002_end`，与源稿 `next: sc002_end` 一致；`sc002_end` 末镜无跳转，段末 return；无选项、无互斥分支。
- 自动校验（只读脚本，结果见下）：
  - YAML 块可被 YAML 解析器解析；顶层 `scene_id/route_id/source_script/shots` 齐全。
  - Markdown 中 35 条 `[line_id]` 引文与源稿逐字一致；15 条旁白均为林遥视角，20 条对白说话人（林遥 8 / 周宁 12）与源稿 `character_id` 一致。
  - 覆盖索引 13 行与 YAML 逐镜 line 集合、segment 全部吻合。
  - 13 镜"执行事件（与 YAML 一致）"与 YAML 事件序列逐项一致（事件名、line_id、秒数、asset、jump 目标）。
  - YAML 引用的 asset_id 全部在 `assets/manifest.yaml` 登记；事件、transition、animation、position 全部在 `capabilities.yaml` 注册；无自造字段/事件。
  - 需求表中 `REQ_SC002_*` 均未出现在 YAML 演出数据中，符合"缺资源只列需求"。

### 逐项检查小结

| 检查项 | 结论 | 依据 |
| --- | --- | --- |
| 覆盖 | 通过 | 2/2 段、35/35 line、13 镜；顺序一致，无文字/说话人/跳转改动 |
| 事实与边界 | 基本守正 | 无新增角色、重大事件、感情定性；仅 S2、K4 属呈现层小问题 |
| 能力与素材 | 通过 | 全部使用已登记 asset_id 与注册事件/转场/动画/站位；REQ 未进演出 |
| 可实施性 | 有 1 处阻断 + 3 处需收紧 | M1（换景清空立绘）、S1、S4、S5 |
| 原生格式（C 组） | 通过 | YAML 合法；Markdown 覆盖索引与事件行同 YAML 一致 |
| 演出克制 | 通过 | 35 行切 13 镜，无 shake/bounce/粒子/滤镜，pause 总量克制 |

## 二、必须改

### M1 镜头 11 换背景会清空立绘，且镜内没有重新 `show_character`（阻断实现）

- 位置：`native-design.md:287–290`（镜头 11 场景/角色状态）、`:306`（执行事件）、`:390`（Ren'Py 映射提示）、YAML `:584–587`（`SC002_SH11` 的 background）。
- 问题：设计把 `background` 映射为 `scene bg_test_room_night with fade`（`:390`）。Ren'Py 的 `scene` 会清空该层已显示图像；而 `SC002_SH11` 在 background 之后没有任何 `show_character`，Markdown 角色状态却写"林遥 NEUTRAL→SMILE / 周宁 SMILE（延续）"。按此实现，换景后两名立绘消失：L027–L031 变无人物画面；随后 `expression`(A, `SPR_TEST_A_CASUAL_SMILE`) 会以默认位置（center）重新 show，`SC002_SH12` 的 `expression`(B, …) 同理，与 `:11`"站位全程固定（林遥 left、周宁 right）"直接矛盾。
- 改法（二选一）：
  1. 在 YAML `SC002_SH11` 的 background 后补两条 `show_character`：`CHR_TEST_A / SPR_TEST_A_CASUAL_NEUTRAL / left`、`CHR_TEST_B / SPR_TEST_B_CASUAL_SMILE / right`（不带动画以保证换景后连续），并同步 Markdown 执行事件、镜头 11 角色状态与事件计数；
  2. 若本工程运行时对 `background` 的实现是"换图不清立绘"，则把 `:390` 映射提示改为对应写法（如 `scene` 后立即重 show，或 `show` 背景并置于立绘下层），并在实施备注中写明。
- 备注：若作者确认引擎的 background 事件不按 `scene` 语义清空立绘，本条可降为"建议改（补映射说明）"；按设计现状（自述映射为 `scene`）则为阻断项。

## 三、建议改

### S1 存档/读档说明与实际事件表不符

- 位置：`native-design.md:380`。
- 问题：称"读档回到任一镜头时按该镜首个 `show_character`/`expression` 事件即可复原"，但多镜首事件并非状态事件：`SC002_SH02` 首事件 animation、`SC002_SH09` 首事件 dialogue、`SC002_SH10` 首事件 dialogue、`SC002_SH11` 首事件 background、`SC002_SH13` 首事件 animation；SH02/SH09/SH10/SH13 镜内也没有位于开头的状态事件。加上 M1 后，该说明更无法成立。
- 改法：改为"以段/镜头检查点存档（存档点放在每镜首个状态事件之前）"或"每镜首事件补状态事件"；若仅依赖引擎回滚，删去"任一镜头"的绝对说法。

### S2 林遥人称与唯一 A 立绘（女性形象）不一致

- 位置：`native-design.md:40`、`:186`、`:234`（三处剧情用"他"指林遥）；对照 `assets.md:10–11` 与 manifest 的 `SPR_TEST_A_*`（女性立绘）。
- 问题：本场唯一可用的 CHR_TEST_A 立绘为女性形象，周宁统一用"她"，林遥在 3 处剧情文案中被写成"他"。文字人设与画面呈现错位，属角色呈现层问题，不涉及剧情改动。
- 改法：统一改为"林遥"或"她"；或在角色表（`:7–9`）注明"立绘为女性形象"及叙述人称约定。不新增设定。

### S3 "全场唯一一次明确请求"表述过强

- 位置：`native-design.md:15`、`:313`、`:323`、`:608`（含 `SC002_SH12` 的 emotional_intent）。
- 问题：源稿 SC002_L016"你自己来。擦轻点。"同样是当面明确交代；SC002_L028"没填完的放一起吧，明天接着来。"也带提议语气。把 L032 绝对化为"全场唯一一次明确请求"与源稿语气不符，也会让 close_up 的实现依据建立在偏强的前提上。
- 改法：限定为"唯一一次明确要求保留某样东西 / 带请求语气的交代"，保留 close_up 动机。

### S4 镜头 5"暂停承载三段动作"不成立

- 位置：`native-design.md:13`（核心演出点 1）、`:147`（镜头 5 视觉）、`:155`（执行事件）；YAML `:489–499`（`SC002_SH05`，pause 1.0 在 dialogue L012 之后）。
- 问题："先擦一半、看了看、再擦剩下的一半"发生在 narration L011 的文字内；`SC002_SH05` 只有叙事/对白事件与一个尾 pause，没有动作或特写事件。单个 1.0 秒尾停顿无法承载这三段动作，核心演出点的承诺与事件表不符（不影响覆盖，属可实施性表述问题）。
- 改法（择一）：改述为"L012 后的 pause 1.0 作动作落定的呼吸拍，三段动作由 L011 旁白文字承担"；或拆为 L011 后 0.8 + L012 后 1.0 两个 pause，并同步实施备注中的节奏说明。不要声称 pause 逐一对应三段动作。

### S5 末镜 `stop_music` 淡出会被紧接的 return 打断

- 位置：`native-design.md:354`（执行事件）、YAML `:641–642`（末事件 `stop_music: fadeout 2.0`）。
- 问题：`stop_music` 是段内最后一条事件，其后立即 return；2.0 秒淡出刚开始就进入下一段，若下一段开新 BGM（Ren'Py `play` 会替换通道），fadeout 实际会被截断，听感达不到 2 秒。
- 改法：把 `stop_music` 移到 `pause 1.5` 之前（让淡出在停顿内完成），或改为 `stop_music → pause 2.0`；同步 Markdown 执行事件与该镜"控制流"说明。

## 四、可以不改

### K1 `L###` 简写与全量 id 混用

- 位置：`native-design.md:20–34`（覆盖索引如"SC002_L001–L002"）、`:57` 等执行事件用 `L001`，YAML 用 `SC002_L001`，需求表用全量。
- 结论：语义无歧义、逐条可对上，不影响执行。如需机器比对，建议统一为 `SC002_L###`。

### K2 `BG_TEST_ROOM_NIGHT` 的描述措辞

- 位置：`native-design.md:10`"钟声后窗色发灰、室内灯亮"，对照 `assets.md:9`"窗外变暗、室内灯亮"。
- 结论：预览图确为暮色/黄昏光，设计描述更贴画面；且 `:402` 已登记 `REQ_SC002_BG_DUSK`。建议加"（近似替代，精确黄昏版见需求表）"即可，不必改素材或换景方案。

### K3 听觉事件本轮无匹配 SFX，只登记需求

- 位置：`native-design.md:404–407`；源稿 SC002_L001/L004/L027/L035 有卡纸滑动、顿齐、钟声、提袋声。
- 结论：已登记 `REQ_SC002_SFX_*` 且未进本轮演出，符合"缺资源只列需求"。实现时以旁白文字 + 换景 + pause 承载；如需增强走需求表补充。

### K4 周宁人物小传"来还借阅物"与 L024 的细微出入

- 位置：`native-design.md:9`；源稿 SC002_L024"我东西已经还完了。"
- 结论：源稿强调"已经还完"，小传写成"来还借阅物"可能被读成仍在归还流程中；不影响本场事件与共享事实（磁带已归还）。可改为"借阅物已还完、留下来帮手整理"之类更贴合 L024 的表述；不改也可，以台词为准。

### K5 演出克制与情绪设计总体成立

- 位置：全篇。
- 结论：35 行切 13 镜（非逐句切镜）；expression 10 次、animation 4 次（`close_up`/`step_back` 两对）、fade 2 次、pause 13 次合计 12.2 秒，无 shake/bounce/粒子/滤镜，未过度演出；SH04 用 `uneasy` 表"指出对方错误时的迟疑"、SH06 用 A `smile` 表"松一口气的窘迫"，在现有表情集中可接受（缺"专注/尴尬"已登记 `REQ_SC002_EXPR_A/B_FOCUS`）。SH13 emotional_intent"把未说出口的留在原处"属氛围留白，不构成感情定性；求稳可改为"保留余地"。

## 五、结论

**建议修订**：先修 M1（换背景与立绘状态断裂，阻断实现），再按 S1–S5 收紧存档说明、人称、请求表述与音画时序；其余 K 项可选。修订后需再核对一次覆盖与 Markdown+YAML 一致性（本次自动比对已通过）；不改源稿，也不改设计原稿。
