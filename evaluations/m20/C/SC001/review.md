# M20 独立结构/语义审查 · C 组 / SC001《闭馆前》

- 审查对象：`.local/m20/isolated/C-SC001/native-design.md`（只审不改）
- 只读基准：`.local/m20/inputs/source/SC001.yaml`、`story/characters.yaml`、`story/writing_style.md`、`shared-context.md`、`storyboard/schema/README.md`、`storyboard/schema/capabilities.yaml`、`assets/manifest.yaml`、`assets.md`
- 结论：**建议修订**（1 处必须改，3 处建议改，5 处可保留）

## 一、覆盖统计

- **segment 数**：4 个 —— sc001_intro（16 行）、sc001_stay（11 行）、sc001_return（12 行）、sc001_end（8 行）。
- **line_id 数**：47 个 —— dialogue 27、narration 19、choice 1（SC001_L016 含 2 个选项）。
- **镜头数**：21 个 —— SC001_SH01–SH21 唯一，无缺号；intro 镜头 1–7、stay 8–12、return 13–17、end 18–21。
- **事件计数**：91 个 —— dialogue 27、narration 19、expression 15、animation 7、pause 7、show_character 4、sound 3、background 2、jump 2、choice 1、music 1、stop_music 1、position 1（带 move_center）、transition 1。

### 核对通过项

- 覆盖与顺序：47/47 个 line_id 各出现一次，线性顺序与源稿段序一致；逐镜 line 的 segment 归属正确；两支路 L017–L027 / L028–L039 无交叠，SH12/SH17 各以 jump sc001_end 合流；选项互斥、无中途共用。
- 文本与跳转：Markdown 中 46 条对白/旁白引文与源稿逐字一致、说话人一致（含标点）；选项文字、顺序、option_id、target 与源稿完全一致（SC001_L016_1→sc001_stay，SC001_L016_2→sc001_return）。
- 事实与边界：未新增角色、重大事件、超自然规则或感情定性；磁带归属周宁、借阅袋/登记本/笔等物件归属与源稿一致；公共事实（磁带已交回、窗外天黑、同意下次再见）守正；共同段只执行 L040–L047 冻结原文，未泄漏“是否听过录音”“是否补写过标签”等路线差异。
- 能力与素材：YAML 事件名与字段全部在 capabilities.yaml 注册；枚举值（fade/dissolve、left/center/right、enter_right/fade_in/close_up/step_back/move_center）合法；10 个 asset_id 全部来自 manifest 且 10/10 均被使用，无未登记素材进入演出；缺失素材只以需求记录（未引用 CG/BG 需求）。
- 原生格式：YAML 可解析、无重复键；顶层字段 scene_id/route_id/source_script/shots 符合 README；每镜含 shot_id/segment/emotional_intent/events；Markdown 21 镜与 YAML 21 镜一一对应，逐镜引文、表情目标态、音效、pause 位置经比对一致；choice/jump 均位于所在镜末。
- 演出克制：21 镜承载 47 行，非逐句机械切镜；3 次 close_up、4 次 step_back（含两支路入口复位）、1 次 move_center、7 次 pause（均 ≤2.0s）均服务情绪；未使用 shake/bounce/slow_zoom 等无必要性特效。

## 二、必须改

### M1 结尾 `stop_music` 与 `transition` 的顺序，Markdown 备注与 YAML 相反

- **设计位置**：`native-design.md:565`（实施备注「建议 .rpy 结构」）对 `native-design.md:752–758`（SC001_SH21 的 events）。
- **问题**：备注写“最后 `stop music fadeout 2.0`、`with fade`、`pause 1.0`、`return`”，即先停乐再黑场；而 YAML 的实际事件顺序是 `transition: fade`（756）→ `stop_music: fadeout 2.0`（757）→ `pause: 1.0`（758），即先黑场再停乐。C 组要求 Markdown 与 YAML 一致，同一份设计给出两种顺序，实施者无法判断以哪边为准。另：YAML 顺序下 return 前只经过 pause 1.0s，而 `stop_music` 的 fadeout 为 2.0s，与 `native-design.md:558`“读档停在结尾黑场时无悬空音频（BGM 已 fadeout）”的口径也需一并说明（是指淡出已发出，还是必须淡完）。
- **改法**（二选一，并同步 `native-design.md:558` 的口径）：
  1. 以 YAML 为执行准据（推荐，不改事件数据）：把 565 行改成“最后 `with fade`、`stop music fadeout 2.0`、`pause 1.0`、`return`”。若希望音乐在 return 前完全淡完，就让 `stop_music` 之后的等待（transition + pause）覆盖 2.0s，或把 fadeout 缩短；若接受淡出跨过 return，则在 558 行注明“淡出已发出”。
  2. 以备注为准：把 756、757 两行对调为 `stop_music` → `transition`，并在 565 行保持同一顺序。
  两处任选其一后，本项即消除；其余 Markdown/YAML 内容一致。

## 三、建议改

### S1 缺失素材需求 `CG_TAPE_LABEL_CLOSEUP` 的参考背景与物件措辞

- **设计位置**：`native-design.md:550`。
- **问题**：① 标签“被水晕过/拇指盖住标签”的动作发生在日景镜头 1–17，但需求写“参考：BG_TEST_ROOM_NIGHT 的桌面与灯光”，与全篇日景演出不符，参考素材给到了错误时段。② “待归还磁带”的措辞把周宁自己的录音带说成待归还物，易与物件归属（磁带始终属于周宁）混淆，也与同一设计里“本来就是你的”台词相抵。
- **改法**：参考背景改为 `BG_TEST_ROOM_DAY`（或写“日景阅览室桌面与灯光”）；物件描述改为“周宁的磁带”。该项不进入本轮演出，不影响 YAML 事件，属文档准确性修正。

### S2 镜头 21 周宁“跨门槛、回身扶门”无对应舞台事件

- **设计位置**：`native-design.md:500–522`（镜头 21 角色状态与视觉效果）、`native-design.md:511`（L047 旁白）、`native-design.md:748–758`（SC001_SH21 events）。
- **问题**：L047 旁白写“她跨过门槛，回身扶住门。我关掉灯，抱着盒子从她留出的空隙里走过去”，但本镜只有林遥 `position` → center，周宁始终停在 right，且无 hide/位置/动画事件；`transition: fade` 又在 L047 之后。玩家会在“两人都还站在原位”的画面上读到已经换位、离场的旁白，属同镜状态与旁白动作不连续。第 552 行已把 BG_ROOM_DOORWAY 列为缺失素材并用 fade 收束，但没有交代周宁的走位如何处理。
- **改法**（任选）：① 在 L047 之后、`transition` 之前补 `hide_character: {character_id: CHR_TEST_B, transition: fade}`（林遥如需一并退场也可同法处理），让“空舞台 + 旁白”成立；② 若坚持立绘不动，在镜头 21 或实施备注中写明“L047 的跨门槛/扶门动作由旁白承担，立绘不表现，随后整屏 fade”，避免实施者自行猜测。两种都不新增素材。

### S3 “基础立绘呼吸（统一 ATL）”未在能力清单登记，且与“不新增演出能力”的表述冲突

- **设计位置**：`native-design.md:25`（镜头 1 视觉效果“基础立绘呼吸（统一 ATL）”）、`native-design.md:532`（“立绘默认带轻微呼吸”）、`native-design.md:540`（“不新增素材、许可证或演出能力”）。
- **问题**：capabilities.yaml 的 `animations` 不含“呼吸”，assets.md 又要求“只允许 capabilities.yaml 注册的演出”。“呼吸”不在 YAML 事件里，若它属于项目级统一 ATL 基线，本不算分镜新增能力，但设计没有作此区分，且 540 行“不新增……演出能力”的绝对表述与此存在文本冲突，评审无法判定它是否越界。
- **改法**：若“呼吸”是项目基线，把 25/532 行标注为“项目统一基线 ATL，非分镜事件”，并把 540 行改为“本轮不新增分镜事件级演出能力”；若项目并无该基线，删除“呼吸”描述。属表述层面修正，不改变 YAML。

## 四、可以不改（记录备查，不作为返修要求）

- **镜头 18 两名角色表情统一回 neutral（`native-design.md:435–436`、`441`、`545`）**：两支路末镜（SH12/SH17）实际都停在“林遥 smile、周宁 smile”，进入共同段的状态本就相同，SH18 重置 neutral 会造成 smile→neutral→smile 的可见回退；但设计已明确“换景重建基准”，且随后镜头 19、20 的微笑落点有叙事功能，属可接受的处理。若想更连续，可改为沿用 smile。
- **旁白后的 pause 为“空舞台”留白（镜头 3 的 0.8s、镜头 6 的 1.5s、镜头 10 的 2.0s、镜头 14 的 1.0s）**：按 Ren'Py `say` 后 `pause` 的语义，停顿发生在台词点击推进之后；这是有意的静默节拍，可实施，不需要改。
- **“十秒”叙事时间与 SFX_TEST_RAIN 实际时长（2.5065s，`native-design.md:655`、`666`）**：SFX 一次性播放＋pause 2.0s 已能承担“听雨”节奏，属 AVG 常见时间压缩；若追求真实十秒需循环音效，会新增能力，维持现状更稳。
- **关灯与转场退出共用全屏 fade（`native-design.md:514`、`520`、`552`）**：在缺少 BG_ROOM_DOORWAY 的前提下用“黑场＝关灯＋离场”压缩，设计已说明，可保留。
- **镜头 10 按停音效置于 L023 之后（`native-design.md:667–668`）**：呈现为“读完台词的按停”节拍，语义可接受，可保留。

## 五、结论

**建议修订。** 覆盖、文本、事实边界、能力/素材、可实施性与演出克制均通过；唯一硬性问题是 M1 的结尾 Markdown/YAML 顺序不一致（一处小改，二选一对齐即可），S1–S3 为文档准确性、收尾走位与能力表述的可选优化；修订后无需再审结构。
