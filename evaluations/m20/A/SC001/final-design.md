# SC001《闭馆前》分镜设计（native）

scene_id：SC001 ／ route_id：ROUTE_COMMON ／ start：sc001_intro ／ 画布 1920×1080

## 一、统一实现约定

1. **画布与立绘**：1920×1080；立绘 500×760、透明 PNG、统一底部锚点、同一角色同一画布；不使用立绘以外的画面元素。
2. **站位常量**：CHR_TEST_A（林遥）＝`left`，CHR_TEST_B（周宁）＝`right`；全场景不换位，不出现 position 事件。
3. **事件语义**：镜内事件严格按下列列表顺序执行；对白、旁白事件显示源稿对应 line_id 的原文并等待点击；pause 为不可点击等待；expression 为即时替换立绘表情；animation 与 show_character 的动画只取注册值。`background` 事件只替换背景层、保留当前全部立绘，不等同 Ren'Py `scene` 清场（镜 21 换景后双立绘仍在）。跨镜 `animation` 状态延续到下一镜，由下一镜镜首状态标注，并以 `step_back` 归位（同镜归位见镜 6，跨镜归位见镜 11→12、镜 16→17）。
4. **文本**：所有台词、旁白、选项文字一律由源稿 `line_id` 引用，逐字不改写；镜内「」内为设计抄录的校对文本，机械转换时以源稿 `line_id` 为准。
5. **音频**：BGM_TEST_DAILY 全场景只触发一次（镜 01）；stop_music 事件只在收尾（镜 25）；音效只在指定镜触发。
6. **UI/ATL**：基础对话框与名字条沿用统一 UI；说话人用角色 ID（CHR_TEST_A／CHR_TEST_B）；无 UI 事件、无字效事件。转场只用 `fade`／`dissolve`；动画只用 `enter_left`／`enter_right`／`fade_in`／`fade_out`／`move_center`／`close_up`／`step_back`／`slow_zoom`。场景首帧的「黑场」由引擎主流程黑底承担（无黑底素材、无对应事件），镜 01 以背景与立绘的 `fade` 淡入；末镜 `transition fade` 只对当前画面整屏淡出，淡出完成后直接转换为 `return`，不承诺持续黑场，不使用 `hide_character`。
7. **时间与背景**：同一阅览室，闭馆前；`BG_TEST_ROOM_DAY` 用于 sc001_intro／sc001_stay／sc001_return；`BG_TEST_ROOM_NIGHT` 只在 sc001_end 段首换入（对应「窗外也黑了」）。
8. **分支**：choice 事件之后两段互斥、不可同时播放；`sc001_stay`、`sc001_return` 均以 `jump sc001_end` 汇合；`sc001_end` 无 `next`，机械转换为 Ren'Py `return`。
9. **分支汇合一致性**：两条支路进入 sc001_end 时的首帧残留表情不同——stay 支路 A＝SMILE、B＝SMILE；return 支路 A＝SMILE、B＝NEUTRAL（由镜 20 事件 1 归位）——由镜 21 前两个 `expression` 事件即时归一后，两支路事件序列完全相同。全段不呈现「是否听过录音」「是否补写过标签」等分支专属事实。

## 二、段落结构

| segment | 镜号范围 | 镜数 | line_id 范围 | 行数 | 段末 |
| --- | --- | --- | --- | --- | --- |
| sc001_intro | 01–09 | 9 | SC001_L001–SC001_L016 | 16 | `choice SC001_L016`，末镜为 choice |
| sc001_stay | 10–14 | 5 | SC001_L017–SC001_L027 | 11 | `jump sc001_end` |
| sc001_return | 15–20 | 6 | SC001_L028–SC001_L039 | 12 | `jump sc001_end` |
| sc001_end | 21–25 | 5 | SC001_L040–SC001_L047 | 8 | 无 jump，转换 `return` |
| 合计 | 01–25 | 25 | SC001_L001–SC001_L047 | 47 | — |

## 三、镜头表

### sc001_intro

#### 镜头 01
- **覆盖 line_id**：SC001_L001
- **镜首状态**：段首黑场（引擎主流程黑底，本镜以 `fade` 淡入带入背景与立绘，无独立黑底事件）；背景 BG_TEST_ROOM_DAY（本镜淡入）；CHR_TEST_A＝left／SPR_TEST_A_CASUAL_NEUTRAL（本镜显示）；CHR_TEST_B 未显示
- **事件序列**：
  1. `background BG_TEST_ROOM_DAY transition=fade`
  2. `show_character CHR_TEST_A SPR_TEST_A_CASUAL_NEUTRAL position=left animation=fade_in`
  3. `music BGM_TEST_DAILY fadein=2.0`
  4. `narration SC001_L001`：「我正把录音机旁的磁带分进盒子。窗外还亮着，最后一盒的标签被水晕过，看不清字。」
  5. `pause 0.8`
- **音频**：BGM_TEST_DAILY（本场景唯一一次触发）；无音效
- **交互/跳转**：无，点击推进

#### 镜头 02
- **覆盖 line_id**：SC001_L002、SC001_L003
- **镜首状态**：背景 BG_TEST_ROOM_DAY；CHR_TEST_A＝left／SPR_TEST_A_CASUAL_NEUTRAL（显示）；CHR_TEST_B 未显示
- **事件序列**：
  1. `show_character CHR_TEST_B SPR_TEST_B_CASUAL_UNEASY position=right animation=enter_right`
  2. `dialogue SC001_L002`（CHR_TEST_B）：「等一下。那盒是我的。」
  3. `narration SC001_L003`：「她按住待处理盒的盖子，另一只手攥着借阅袋。我收回已经悬在盒口的手，把磁带推到她面前。」
  4. `pause 0.5`
- **音频**：无新触发
- **交互/跳转**：无，点击推进

#### 镜头 03
- **覆盖 line_id**：SC001_L004、SC001_L005、SC001_L006
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY
- **事件序列**：
  1. `dialogue SC001_L004`（CHR_TEST_A）：「抱歉，我以为是空带。还没放进去。」
  2. `dialogue SC001_L005`（CHR_TEST_B）：「里面有东西。」
  3. `dialogue SC001_L006`（CHR_TEST_A）：「嗯，是我收得太快了。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 04
- **覆盖 line_id**：SC001_L007
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`
  2. `narration SC001_L007`：「她松开盒盖，手指停在磁带边上。我把待处理盒挪到脚边。」
  3. `pause 0.6`
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 05
- **覆盖 line_id**：SC001_L008、SC001_L009
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `dialogue SC001_L008`（CHR_TEST_B）：「我是来还借的东西。这个混在袋子里了。」
  2. `dialogue SC001_L009`（CHR_TEST_A）：「那你收好。要不要在这里听一下？机器还能用。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 06
- **覆盖 line_id**：SC001_L010、SC001_L011
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `animation CHR_TEST_A close_up`
  2. `narration SC001_L010`：「话说完，我才把伸向录音机的手收回来。」
  3. `dialogue SC001_L011`（CHR_TEST_A）：「不听也行。」
  4. `animation CHR_TEST_A step_back`
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 07
- **覆盖 line_id**：SC001_L012
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_UNEASY`
  2. `narration SC001_L012`：「她看了看窗户，又低头摸了一下标签的边角。我没有催她，接着把缠住的耳机线解开。」
  3. `pause 1.0`
- **音频**：无（此镜不新增音效）
- **交互/跳转**：无，点击推进

#### 镜头 08
- **覆盖 line_id**：SC001_L013、SC001_L014、SC001_L015
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY
- **事件序列**：
  1. `dialogue SC001_L013`（CHR_TEST_B）：「可以留下听十秒。」
  2. `dialogue SC001_L014`（CHR_TEST_A）：「十秒？」
  3. `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`
  4. `dialogue SC001_L015`（CHR_TEST_B）：「嗯。只听这么多。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 09（sc001_intro 末镜）
- **覆盖 line_id**：SC001_L016
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `pause 0.6`
  2. `choice SC001_L016`
- **选项（文字、顺序、ID、目标固定，不得改写）**：

  | option_id | 选项文字 | target |
  | --- | --- | --- |
  | SC001_L016_1 | 留下来，听完这十秒。 | sc001_stay |
  | SC001_L016_2 | 先把磁带交还给她。 | sc001_return |

- **音频**：无
- **交互/跳转**：本镜以 choice 事件收尾，不设 jump 事件；选择后进入对应段，另一段不播放

### sc001_stay（仅由 SC001_L016_1 进入）

#### 镜头 10
- **覆盖 line_id**：SC001_L017、SC001_L018
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `dialogue SC001_L017`（CHR_TEST_A）：「好，你来按。」
  2. `narration SC001_L018`：「她把磁带装进去。我拔下耳机插头，将音量拧低，等她按下播放键。」
  3. `sound SFX_TEST_TAPE`
- **音频**：SFX_TEST_TAPE（播放键按下）
- **交互/跳转**：无，点击推进

#### 镜头 11
- **覆盖 line_id**：SC001_L019、SC001_L020
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `sound SFX_TEST_RAIN`
  2. `animation CHR_TEST_B slow_zoom`
  3. `narration SC001_L019`：「先是一阵沙沙声，接着有细密的雨声，忽轻忽重。我抬眼看向窗外，玻璃上没有水。」
  4. `pause 0.5`
  5. `dialogue SC001_L020`（CHR_TEST_A）：「是雨啊。」
- **音频**：SFX_TEST_RAIN（2.5s，表现磁带内的噪声与雨声）
- **交互/跳转**：无，点击推进

#### 镜头 12
- **覆盖 line_id**：SC001_L021、SC001_L022
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL（承接镜 11 `slow_zoom` 近景，由本镜 `step_back` 事件归位）
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_UNEASY`
  2. `sound SFX_TEST_RAIN`
  3. `dialogue SC001_L021`（CHR_TEST_B）：「嗯。我录的。」
  4. `narration SC001_L022`：「我本来想问在哪里录的，她的手却一直停在停止键旁。我把话咽了回去，听着那阵雨。」
  5. `animation CHR_TEST_B step_back`
  6. `pause 0.8`
- **音频**：SFX_TEST_RAIN 第二次触发（同一素材，表现磁带仍在播放）；不新增 BGM 触发
- **交互/跳转**：无，点击推进

#### 镜头 13
- **覆盖 line_id**：SC001_L023、SC001_L024
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY
- **事件序列**：
  1. `sound SFX_TEST_TAPE`
  2. `narration SC001_L023`：「十秒到了，她按停机器。阅览室里重新只剩钟声。」
  3. `pause 0.5`
  4. `dialogue SC001_L024`（CHR_TEST_A）：「给你。」
- **音频**：SFX_TEST_TAPE（停止键）；「钟声」无登记素材，不触发事件，见「素材需求」
- **交互/跳转**：无，点击推进

#### 镜头 14（sc001_stay 末镜）
- **覆盖 line_id**：SC001_L025、SC001_L026、SC001_L027
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY
- **事件序列**：
  1. `narration SC001_L025`：「我取出磁带，递到她摊开的手上。她接稳了，我才松手。」
  2. `expression CHR_TEST_B SPR_TEST_B_CASUAL_SMILE`
  3. `dialogue SC001_L026`（CHR_TEST_B）：「谢谢。」
  4. `expression CHR_TEST_A SPR_TEST_A_CASUAL_SMILE`
  5. `dialogue SC001_L027`（CHR_TEST_A）：「不用谢。本来就是你的。」
  6. `jump sc001_end`
- **音频**：无
- **交互/跳转**：段末 `jump sc001_end`；本段所有路径必经此 jump

### sc001_return（仅由 SC001_L016_2 进入）

#### 镜头 15
- **覆盖 line_id**：SC001_L028、SC001_L029
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `narration SC001_L028`：「我拔掉耳机，把线收到一边，拿起桌上的磁带交给她。」
  2. `dialogue SC001_L029`（CHR_TEST_A）：「先收好吧。今天不急着听。」
- **音频**：无；本段不触发磁带播放类音效，与 SC001_L039「机器始终没有响过」一致
- **交互/跳转**：无，点击推进

#### 镜头 16
- **覆盖 line_id**：SC001_L030、SC001_L031
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_UNEASY`
  2. `animation CHR_TEST_B close_up`
  3. `narration SC001_L030`：「她接过去，拇指盖住那块模糊的标签，又慢慢移开。」
  4. `pause 0.8`
  5. `dialogue SC001_L031`（CHR_TEST_B）：「有笔吗？」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 17
- **覆盖 line_id**：SC001_L032、SC001_L033
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／UNEASY（近景）
- **事件序列**：
  1. `animation CHR_TEST_B step_back`
  2. `narration SC001_L032`：「我从登记本旁拿起笔，递给她。」
  3. `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`
  4. `dialogue SC001_L033`（CHR_TEST_B）：「我把这里补清楚。」
- **音频**：无（笔与纸张无登记素材）
- **交互/跳转**：无，点击推进

#### 镜头 18
- **覆盖 line_id**：SC001_L034、SC001_L035、SC001_L036
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `dialogue SC001_L034`（CHR_TEST_A）：「桌上这些，我挪一下。」
  2. `narration SC001_L035`：「我给她空出一块地方。她把磁带平放在桌面，低头补字，我转身收起录音机的电线。」
  3. `narration SC001_L036`：「笔尖停下后，她等了一会儿，才拿起磁带。」
  4. `pause 1.0`
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 19
- **覆盖 line_id**：SC001_L037、SC001_L038
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_SMILE`
  2. `dialogue SC001_L037`（CHR_TEST_B）：「这回能认出来了。」
  3. `expression CHR_TEST_A SPR_TEST_A_CASUAL_SMILE`
  4. `dialogue SC001_L038`（CHR_TEST_A）：「下次我也先问。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 20（sc001_return 末镜）
- **覆盖 line_id**：SC001_L039
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／SMILE；B＝right／SMILE
- **事件序列**：
  1. `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`
  2. `narration SC001_L039`：「她盖好笔帽，把笔放回登记本旁。机器始终没有响过。」
  3. `pause 0.5`
  4. `jump sc001_end`
- **音频**：无（明确不触发任何 SFX）
- **交互/跳转**：段末 `jump sc001_end`；本段所有路径必经此 jump

### sc001_end（两条支路共用，镜头完全相同）

#### 镜头 21
- **覆盖 line_id**：SC001_L040
- **镜首状态**：背景 BG_TEST_ROOM_DAY；A＝left／SMILE；B＝right／SMILE（stay 支路）／NEUTRAL（return 支路），本镜起手即归一
- **事件序列**：
  1. `expression CHR_TEST_A SPR_TEST_A_CASUAL_NEUTRAL`
  2. `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`
  3. `background BG_TEST_ROOM_NIGHT transition=fade`
  4. `narration SC001_L040`：「磁带已经回到她手里，窗外也黑了，玻璃上映出亮着灯的阅览室，我低头检查桌角有没有落下的东西，等她把借阅袋提好，才抱起整理完的盒子。」
  5. `pause 1.0`
- **音频**：BGM_TEST_DAILY 延续，无新触发
- **交互/跳转**：无，点击推进
- **备注**：表情归位先于换景 `fade` 执行，由淡入覆盖视觉跳变；A 无 `close_up`／`slow_zoom` 残留，不对 A 施加 `step_back`——「换景前归位」只记在备注层，不产生 `position` 事件、不出现位移；`background` 只替换背景层、保留双立绘。本镜及之后不呈现「是否听过录音」「是否补写过标签」等分支事实

#### 镜头 22
- **覆盖 line_id**：SC001_L041、SC001_L042
- **镜首状态**：背景 BG_TEST_ROOM_NIGHT；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `dialogue SC001_L041`（CHR_TEST_A）：「我叫林遥。偶尔来这里帮忙。」
  2. `dialogue SC001_L042`（CHR_TEST_B）：「周宁。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 23
- **覆盖 line_id**：SC001_L043、SC001_L044
- **镜首状态**：背景 BG_TEST_ROOM_NIGHT；A＝left／NEUTRAL；B＝right／NEUTRAL
- **事件序列**：
  1. `expression CHR_TEST_A SPR_TEST_A_CASUAL_SMILE`
  2. `dialogue SC001_L043`（CHR_TEST_A）：「下次碰见，再打个招呼？」
  3. `expression CHR_TEST_B SPR_TEST_B_CASUAL_SMILE`
  4. `dialogue SC001_L044`（CHR_TEST_B）：「好。下次见。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 24
- **覆盖 line_id**：SC001_L045、SC001_L046
- **镜首状态**：背景 BG_TEST_ROOM_NIGHT；A＝left／SMILE；B＝right／SMILE
- **事件序列**：
  1. `narration SC001_L045`：「我抱着盒子走到门边，腾出一只手去够开关，又停下来等她。」
  2. `dialogue SC001_L046`（CHR_TEST_B）：「我好了。」
- **音频**：无
- **交互/跳转**：无，点击推进

#### 镜头 25（全场景末镜）
- **覆盖 line_id**：SC001_L047
- **镜首状态**：背景 BG_TEST_ROOM_NIGHT；A＝left／SMILE；B＝right／SMILE
- **事件序列**：
  1. `narration SC001_L047`：「她跨过门槛，回身扶住门。我关掉灯，抱着盒子从她留出的空隙里走过去。」
  2. `stop_music fadeout=2.0`
  3. `pause 1.2`
  4. `transition fade`
- **音频**：stop_music（BGM_TEST_DAILY，fadeout=2.0）
- **交互/跳转**：无 jump 事件；机械转换为 Ren'Py `return`；末镜 `transition fade` 为整屏淡出，淡出完成后直接 `return`，不承诺持续黑场，不使用 hide_character

## 四、分支与跳转总表

| 位置 | 事件 | 说明 |
| --- | --- | --- |
| sc001_intro 镜 09 | `choice SC001_L016` | SC001_L016_1→sc001_stay；SC001_L016_2→sc001_return |
| sc001_stay 镜 14 | `jump sc001_end` | 唯一出口 |
| sc001_return 镜 20 | `jump sc001_end` | 唯一出口 |
| sc001_end 镜 25 | 无 jump | 源稿段无 next，转换 `return` |

两段互斥：任一次游玩只会进入 sc001_stay 或 sc001_return 之一，随后都进入同一份 sc001_end 镜头序列。

## 五、素材使用表

| asset_id | 类型 | 使用镜 | 用途 |
| --- | --- | --- | --- |
| BG_TEST_ROOM_DAY | background | 01（background） | sc001_intro／sc001_stay／sc001_return 全程背景 |
| BG_TEST_ROOM_NIGHT | background | 21（background，fade） | sc001_end 起「窗外也黑了」 |
| SPR_TEST_A_CASUAL_NEUTRAL | sprite | 01（show_character）、21（expression） | 林遥基础表情 |
| SPR_TEST_A_CASUAL_SMILE | sprite | 14、19、23（expression） | 林遥微笑 |
| SPR_TEST_B_CASUAL_NEUTRAL | sprite | 04、08、17、20、21（expression） | 周宁基础表情 |
| SPR_TEST_B_CASUAL_UNEASY | sprite | 02（show_character）、07、12、16（expression） | 周宁不安 |
| SPR_TEST_B_CASUAL_SMILE | sprite | 14、19、23（expression） | 周宁微笑 |
| BGM_TEST_DAILY | bgm | 01（music，fadein=2.0）、25（stop_music，fadeout=2.0） | 全场景日常背景乐 |
| SFX_TEST_TAPE | sfx | 10、13（sound） | 播放键／停止键机械声 |
| SFX_TEST_RAIN | sfx | 11、12（sound） | 磁带内噪声与雨声 |

能力使用：background、show_character、expression、animation、dialogue、narration、music、stop_music、sound、transition、pause、choice、jump。未使用 hide_character（全场景两人在场，收尾由末镜 `transition fade` 整屏淡出后 `return`）、position（站位全程 left／right 不变）、show_cg（无登记 cg 素材）。

## 六、素材需求（缺失项，均不进入本轮演出）

| 缺口 | 相关 line_id | 说明 | 本轮处理 |
| --- | --- | --- | --- |
| 阅览室报时钟声 | SC001_L023 | 「重新只剩钟声」，manifest 无钟声类 sfx | 不触发事件，仅文字呈现 |
| 笔尖书写／纸张摩擦 | SC001_L035、SC001_L036 | 补字段落无对应 sfx | 不触发事件 |
| 笔帽／笔放回轻响 | SC001_L039 | 无对应 sfx | 不触发事件 |
| 门轴／开关灯／脚步 | SC001_L045、SC001_L047 | 收尾动作无对应 sfx | 不触发事件 |
| 道具特写（待处理盒、借阅袋、标签、登记本、耳机线、录音机） | SC001_L003、SC001_L012、SC001_L018、SC001_L019、SC001_L032、SC001_L035 | 无道具图／cg 素材，无法使用 show_cg | 不新增画面事件，由旁白承担 |
| 窗外雨景／夜色外景 | SC001_L019、SC001_L040 | 仅有室内日夜两张背景 | 不新增背景，按既有背景演出 |

## 七、覆盖索引

| 镜号 | segment | 覆盖 line_id | 行数 |
| --- | --- | --- | --- |
| 01 | sc001_intro | SC001_L001 | 1 |
| 02 | sc001_intro | SC001_L002–SC001_L003 | 2 |
| 03 | sc001_intro | SC001_L004–SC001_L006 | 3 |
| 04 | sc001_intro | SC001_L007 | 1 |
| 05 | sc001_intro | SC001_L008–SC001_L009 | 2 |
| 06 | sc001_intro | SC001_L010–SC001_L011 | 2 |
| 07 | sc001_intro | SC001_L012 | 1 |
| 08 | sc001_intro | SC001_L013–SC001_L015 | 3 |
| 09 | sc001_intro | SC001_L016 | 1 |
| 10 | sc001_stay | SC001_L017–SC001_L018 | 2 |
| 11 | sc001_stay | SC001_L019–SC001_L020 | 2 |
| 12 | sc001_stay | SC001_L021–SC001_L022 | 2 |
| 13 | sc001_stay | SC001_L023–SC001_L024 | 2 |
| 14 | sc001_stay | SC001_L025–SC001_L027 | 3 |
| 15 | sc001_return | SC001_L028–SC001_L029 | 2 |
| 16 | sc001_return | SC001_L030–SC001_L031 | 2 |
| 17 | sc001_return | SC001_L032–SC001_L033 | 2 |
| 18 | sc001_return | SC001_L034–SC001_L036 | 3 |
| 19 | sc001_return | SC001_L037–SC001_L038 | 2 |
| 20 | sc001_return | SC001_L039 | 1 |
| 21 | sc001_end | SC001_L040 | 1 |
| 22 | sc001_end | SC001_L041–SC001_L042 | 2 |
| 23 | sc001_end | SC001_L043–SC001_L044 | 2 |
| 24 | sc001_end | SC001_L045–SC001_L046 | 2 |
| 25 | sc001_end | SC001_L047 | 1 |

合计：25 镜，覆盖 47 个 line_id（SC001_L001–SC001_L047 各出现一次，顺序与源稿一致），覆盖 4 个 segment 与 2 条互斥支路。
