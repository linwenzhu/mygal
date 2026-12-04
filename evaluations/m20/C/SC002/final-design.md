# 故事板：SC002《两张借书卡》

## 总览

- **基调**：午后阅览室的安静整理，两个刚认识的人靠手上的活彼此留出余地；情绪平缓上升，收在钟声与发灰的窗色里。
- **路线与源稿**：`route_id: ROUTE_COMMON`；段 `sc002_intro`（SC002_L001–SC002_L026）→ 段 `sc002_end`（SC002_L027–SC002_L035）。
- **角色**：
  - 林遥（CHR_TEST_A，第一人称视角；先动手，之后才问对方意见；立绘为女性形象，设计文案统一写“林遥”/“她”，不用“他”）
  - 周宁（CHR_TEST_B，来还借阅物；句子短，先讲具体事实，手上有活时不慌）
- **场景**：`BG_TEST_ROOM_DAY`（次日下午的同一间阅览室）、`BG_TEST_ROOM_NIGHT`（钟声后窗色发灰、室内灯亮的同一间阅览室；为近似替代，精确黄昏版见需求表 `REQ_SC002_BG_DUSK`）
- **统一规格**：1920×1080；立绘 500×760、底部锚点、同一角色同一画布；站位全程固定——林遥 `left`、周宁 `right`，本场不做站位变更。
- **核心演出点**：
  1. 镜头 5：“先擦掉一半，看了看，再擦剩下的一半”三段动作由 L011 旁白文字承担（SC002_L011–L012）；L012 后的 `pause` 1.0 只作动作落定的呼吸拍，不逐一对应三段动作。
  2. 镜头 11：钟敲一下，窗外发灰，`background` 以 `fade` 由日间切到夜间，桌上分成三摞（SC002_L027–L028）。
  3. 镜头 12：“窗边那张，别收。”——全场唯一一次明确要求保留某样东西的交代，配合周宁 `close_up`（SC002_L032）。
- **交互与控制流**：源稿无选项，全场只有点击推进，不新增选择或分支；`sc002_intro` 末镜以 `jump` 指向 `sc002_end`，`sc002_end` 末镜无跳转事件，段末 `return`。

## 覆盖索引

| 镜头 | segment | line_id |
| --- | --- | --- |
| 1 | sc002_intro | SC002_L001–L002 |
| 2 | sc002_intro | SC002_L003–L004 |
| 3 | sc002_intro | SC002_L005–L007 |
| 4 | sc002_intro | SC002_L008–L010 |
| 5 | sc002_intro | SC002_L011–L012 |
| 6 | sc002_intro | SC002_L013–L014 |
| 7 | sc002_intro | SC002_L015–L016 |
| 8 | sc002_intro | SC002_L017–L018 |
| 9 | sc002_intro | SC002_L019–L022 |
| 10 | sc002_intro | SC002_L023–L026 |
| 11 | sc002_end | SC002_L027–L031 |
| 12 | sc002_end | SC002_L032–L034 |
| 13 | sc002_end | SC002_L035 |

---

## 镜头 1：借书卡摊在桌上

- **剧情**：下午的阅览室，借书卡摊在桌上；林遥把最厚的一摞推过去，周宁提醒林遥推慢一点。
- **场景**：`BG_TEST_ROOM_DAY`
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`，便服；`fade_in` 登场
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`，便服；`fade_in` 登场
- **对话 / 旁白**：
  > [SC002_L001] 旁白（林遥视角）：第二天下午，借书卡摊在桌上，两张一叠，压着借书日期那一栏。窗外的光斜进来，纸边浮着一层灰。我把最厚的一摞从桌角推过去，卡面在桌面上蹭出一点声响。
  > [SC002_L002] 周宁（平平地提醒）：“推慢点，边要翘。”
- **视觉效果**：
  - 主要：开场 `fade` 与两张立绘 `fade_in`，把午后场所与两个人的位置一次立住
  - 次要：无（午后光感由背景资产自带，不使用未注册滤镜或粒子）
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY`（`fadein` 1.5；全场唯一一次触发）
  - SFX：无
  - 语音：无
- **转场进入**：`fade`（随 `background` 事件，自黑场进入本场）
- **玩家交互**：类型 `click`（逐句点击推进）；控制流：顺序进入镜头 2
- **执行事件（与 YAML 一致）**：`background` → `music` → `show_character`(A) → `show_character`(B) → `narration` L001 → `pause` 0.6 → `dialogue` L002
- **预估时长**：~24 秒

---

## 镜头 2：她接住那摞卡

- **剧情**：周宁接住那摞卡，把卷起的边角抹平；林遥这才看清她填写时的样子。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`；`close_up` 收束构图，注意力落到她手上
- **对话 / 旁白**：
  > [SC002_L003] 旁白（林遥视角）：她伸手把那摞卡接住，拇指压在最上面一张的边角，把卷起的地方抹平。我这才看见，她写字的时候把名字写在格子正中，日期靠右，两边留白一样宽。
  > [SC002_L004] 旁白（林遥视角）：她写得慢。一张填完，要把卡在桌面上顿一顿，对齐了才放去左边。
- **视觉效果**：
  - 主要：周宁 `close_up`，把“我这才看见”的观察视角推近
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 3
- **执行事件（与 YAML 一致）**：`animation`(B, `close_up`) → `narration` L003 → `narration` L004
- **预估时长**：~26 秒

---

## 镜头 3：你以前填过？

- **剧情**：林遥问她以前填过没有，周宁只答图书馆的卡都这样；林遥想起自己一直在一张张重填。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`；`step_back` 退回常规构图
- **对话 / 旁白**：
  > [SC002_L005] 林遥（随口问）：“你以前填过？”
  > [SC002_L006] 周宁（不抬头）：“图书馆的卡，不都长这样。”
  > [SC002_L007] 旁白（林遥视角）：我没说这间阅览室的卡以前没人管。借书人自己把日期写满，字常常挤到装订线上，我得一张张重填。
- **视觉效果**：
  - 主要：周宁 `step_back`，把构图交还给两人
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 4
- **执行事件（与 YAML 一致）**：`animation`(B, `step_back`) → `dialogue` L005 → `dialogue` L006 → `pause` 0.5 → `narration` L007
- **预估时长**：~26 秒

---

## 镜头 4：日期写反了

- **剧情**：周宁指出这张卡的日期写反了，把卡递到林遥面前；林遥认出昨天的日期落进了还书栏，是自己的字。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_UNEASY`；递卡时的顾虑落在表情上
- **对话 / 旁白**：
  > [SC002_L008] 周宁（把卡摆正）：“这张的日期写反了。”
  > [SC002_L009] 旁白（林遥视角）：她把卡递到我面前。昨天的日期果然落进了还书栏，是我的字。
  > [SC002_L010] 林遥（伸手去接）：“我写的。我刚才还在找它。”
- **视觉效果**：
  - 主要：周宁表情切到 `uneasy`，把“这张卡不是我的、但我得说清”的分寸演出来
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 5
- **执行事件（与 YAML 一致）**：`expression`(B, `SPR_TEST_B_CASUAL_UNEASY`) → `dialogue` L008 → `narration` L009 → `dialogue` L010
- **预估时长**：~20 秒

---

## 镜头 5：擦一半，再看一眼

- **剧情**：周宁按住卡，抽橡皮沿一角轻擦，先擦掉一半，看了看，再擦剩下的一半；林遥伸手去拿，卡没动。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`（回到专注的平直）
- **对话 / 旁白**：
  > [SC002_L011] 旁白（林遥视角）：我伸手去拿，卡按在桌上没动。她说擦这种印子不能用指甲，随即从笔筒里抽出橡皮，沿着一角轻轻擦，先擦掉一半，看了看，再擦剩下的一半。
  > [SC002_L012] 周宁（按住卡）：“再擦就破了。”
- **视觉效果**：
  - 主要：周宁表情回到 `neutral`，专注擦卡；“擦一半、看、再擦”三段动作由 L011 旁白文字承担，L012 后的 `pause` 1.0 只作动作落定的呼吸拍
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 6
- **执行事件（与 YAML 一致）**：`expression`(B, `SPR_TEST_B_CASUAL_NEUTRAL`) → `narration` L011 → `dialogue` L012 → `pause` 1.0
- **预估时长**：~24 秒

---

## 镜头 6：以为弄丢了

- **剧情**：林遥承认自己以为这张卡丢了；周宁只说是她在桌上捡起来的。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_SMILE`；松一口气的窘迫
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`（不变）
- **对话 / 旁白**：
  > [SC002_L013] 林遥（低声）：“我以为它被我弄丢了。”
  > [SC002_L014] 周宁（只说事实）：“在桌上，我捡起来的。”
- **视觉效果**：
  - 主要：林遥表情转 `smile`，把“我以为丢了”的窘迫落到脸上
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 7
- **执行事件（与 YAML 一致）**：`expression`(A, `SPR_TEST_A_CASUAL_SMILE`) → `dialogue` L013 → `dialogue` L014
- **预估时长**：~14 秒

---

## 镜头 7：她自己来

- **剧情**：卡背面还有林遥早上写错的数字；林遥小声叹了口气，周宁把橡皮递过来。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（收住表情）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL`（不变）
- **对话 / 旁白**：
  > [SC002_L015] 旁白（林遥视角）：她把卡翻过来，背面还有我早上写错的一个数字。我小声叹了口气，她把橡皮递给我。
  > [SC002_L016] 周宁（把橡皮递过去）：“你自己来。擦轻点。”
- **视觉效果**：
  - 主要：林遥收住表情回到 `neutral`；递橡皮的动作交给 `pause` 0.8 留出交接时间
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 8
- **执行事件（与 YAML 一致）**：`expression`(A, `SPR_TEST_A_CASUAL_NEUTRAL`) → `narration` L015 → `dialogue` L016 → `pause` 0.8
- **预估时长**：~18 秒

---

## 镜头 8：空出桌角

- **剧情**：林遥照着擦到一半停下，周宁不催，把排好的卡往自己那边收了收，空出桌角；橡皮屑被她用手心拢到一边。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_SMILE`；不催人的体贴
- **对话 / 旁白**：
  > [SC002_L017] 旁白（林遥视角）：我照着擦，擦到一半停下。她没催，把已经排好的卡往自己那边收了收，空出桌角让我放橡皮。
  > [SC002_L018] 旁白（林遥视角）：橡皮屑落在桌上，她用手心拢到一边，没有往地上掸。
- **视觉效果**：
  - 主要：周宁表情转 `smile`，把“没催”与“拢屑”的体贴落到表情上
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 9
- **执行事件（与 YAML 一致）**：`narration` L017 → `expression`(B, `SPR_TEST_B_CASUAL_SMILE`) → `narration` L018 → `pause` 1.0
- **预估时长**：~24 秒

---

## 镜头 9：两边留一样

- **剧情**：林遥问她为什么把字写在中间，周宁说两边留一样多；林遥试写一张写偏了，她把卡转个方向让林遥照边线，又纠正一句。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_SMILE` → 纠正时回到 `SPR_TEST_B_CASUAL_NEUTRAL`
- **对话 / 旁白**：
  > [SC002_L019] 林遥（笔停住）：“你字怎么都写在中间？”
  > [SC002_L020] 周宁（平平地）：“两边留一样多，看着不满。”
  > [SC002_L021] 旁白（林遥视角）：我试了一张，写偏了。她把那张卡转了个方向，让我照着边线写。
  > [SC002_L022] 周宁（指着边线）：“不是写正中，是两边留一样。”
- **视觉效果**：
  - 主要：周宁在纠正时表情回到 `neutral`，把“先讲具体事实”的声线落下来
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 10
- **执行事件（与 YAML 一致）**：`dialogue` L019 → `dialogue` L020 → `narration` L021 → `pause` 0.8 → `expression`(B, `SPR_TEST_B_CASUAL_NEUTRAL`) → `dialogue` L022
- **预估时长**：~22 秒

---

## 镜头 10：窗边空着一张卡

- **剧情**：林遥说今天归周宁管，周宁说自己的东西已经还完了，却还是把下一摞接过去；窗边那张空卡谁都没拿，林遥把它往窗台里侧推了推。
- **场景**：`BG_TEST_ROOM_DAY`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL` → `SPR_TEST_B_CASUAL_SMILE`（嘴上推掉、手已经接过）
- **对话 / 旁白**：
  > [SC002_L023] 林遥（把卡拢过来）：“那今天归你管。”
  > [SC002_L024] 周宁（先答事实）：“我东西已经还完了。”
  > [SC002_L025] 旁白（林遥视角）：她说完，还是把下一摞接了过去。
  > [SC002_L026] 旁白（林遥视角）：窗边还空着一张卡，谁都没去拿。我把它往窗台里侧推了推，留出位置。
- **视觉效果**：
  - 主要：周宁表情转 `smile`，把“说完还是接过”的一点点默许放在她接卡之后
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：`jump` → `sc002_end`（源稿 `next: sc002_end`）
- **执行事件（与 YAML 一致）**：`dialogue` L023 → `dialogue` L024 → `expression`(B, `SPR_TEST_B_CASUAL_SMILE`) → `narration` L025 → `pause` 1.0 → `narration` L026 → `pause` 1.2 → `jump`(`sc002_end`)
- **预估时长**：~28 秒

---

## 镜头 11：钟敲了一下

- **剧情**：钟敲一下，窗外已经发灰，桌上分成三摞卡；林遥提议没填完的放在一起明天接着来，周宁说她明天下午来，把没填的卡束好放在窗边空卡旁。
- **场景**：`BG_TEST_ROOM_NIGHT`
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_NEUTRAL`（换景后按原站位重新 show）→ `SPR_TEST_A_CASUAL_SMILE`
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_SMILE`（延续；换景后按原站位重新 show）
- **对话 / 旁白**：
  > [SC002_L027] 旁白（林遥视角）：钟敲了一下。我抬头，窗外已经发灰。桌上分成三摞：写好的、要重填的、还没拆的新卡。
  > [SC002_L028] 林遥（把卡收拢）：“没填完的放一起吧，明天接着来。”
  > [SC002_L029] 周宁（说得确定）：“明天我下午来。”
  > [SC002_L030] 旁白（林遥视角）：她把没填的卡并成一摞，用橡皮筋束好，放在窗边那张空卡旁边。位置是她挑的，我没有动。
  > [SC002_L031] 林遥（很快接话）：“那我明天早点来。”
- **视觉效果**：
  - 主要：`background` 以 `fade` 从 `BG_TEST_ROOM_DAY` 切到 `BG_TEST_ROOM_NIGHT`，时间由午后推到傍晚、室内灯亮；换景后按原站位重新 show 两人（重 show 不带独立过渡，可与换景共用同一次 `fade`，见实施备注），避免 `scene` 语义清空立绘
  - 次要：林遥表情转 `smile`，把“明天接着来”说得松弛
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：`fade`（随 `background` 事件）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 12
- **执行事件（与 YAML 一致）**：`background`(`BG_TEST_ROOM_NIGHT`, `fade`) → `show_character`(A, `SPR_TEST_A_CASUAL_NEUTRAL`, `left`) → `show_character`(B, `SPR_TEST_B_CASUAL_SMILE`, `right`) → `narration` L027 → `pause` 1.0 → `expression`(A, `SPR_TEST_A_CASUAL_SMILE`) → `dialogue` L028 → `dialogue` L029 → `narration` L030 → `pause` 0.8 → `dialogue` L031
- **预估时长**：~34 秒

---

## 镜头 12：窗边那张，别收

- **剧情**：周宁交代窗边那张空卡别收；林遥答应；她应了一声。这是全场唯一一次明确要求保留某样东西的交代。
- **场景**：`BG_TEST_ROOM_NIGHT`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_SMILE`（延续）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_NEUTRAL` → `close_up` → `SPR_TEST_B_CASUAL_SMILE`
- **对话 / 旁白**：
  > [SC002_L032] 周宁（声音放低）：“窗边那张，别收。”
  > [SC002_L033] 林遥（答应）：“好。”
  > [SC002_L034] 周宁（应一声）：“嗯。”
- **视觉效果**：
  - 主要：周宁 `close_up`，把这次明确要求保留空卡的交代推近；请求落下后 `smile`
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` 延续（不重复触发）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：顺序进入镜头 13
- **执行事件（与 YAML 一致）**：`expression`(B, `SPR_TEST_B_CASUAL_NEUTRAL`) → `animation`(B, `close_up`) → `dialogue` L032 → `dialogue` L033 → `pause` 0.8 → `expression`(B, `SPR_TEST_B_CASUAL_SMILE`) → `dialogue` L034 → `pause` 1.2
- **预估时长**：~20 秒

---

## 镜头 13：空卡还在原处

- **剧情**：周宁提起借阅袋，林遥把最后一张卡收进盒子；窗玻璃上映出两盏灯，空卡还在原处，边角没有卷。
- **场景**：`BG_TEST_ROOM_NIGHT`（不变）
- **角色状态**：
  - 林遥（CHR_TEST_A）：`left`，`SPR_TEST_A_CASUAL_SMILE`（不变）
  - 周宁（CHR_TEST_B）：`right`，`SPR_TEST_B_CASUAL_SMILE`；`step_back` 退回常规构图收束
- **对话 / 旁白**：
  > [SC002_L035] 旁白（林遥视角）：她提起借阅袋。我把桌上最后一张卡收进盒子，窗玻璃上映出两盏灯，那张空卡还在原处，边角没有卷。
- **视觉效果**：
  - 主要：周宁 `step_back`，构图退回整间阅览室，收在空卡与两盏灯
  - 次要：无
- **音效 / 音乐**：
  - BGM：`BGM_TEST_DAILY` → `stop_music`（`fadeout` 2.0）；淡出在本镜 `pause` 2.0 内完成
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜画面）
- **玩家交互**：类型 `click`；控制流：段末 `return`（YAML 末事件为 `pause` 2.0，无跳转事件）
- **执行事件（与 YAML 一致）**：`animation`(B, `step_back`) → `narration` L035 → `stop_music`(`fadeout` 2.0) → `pause` 2.0
- **预估时长**：~17 秒

---

## 实施备注（Implementation notes）

### 资源与统一规格

- **图像**：`BG_TEST_ROOM_DAY`、`BG_TEST_ROOM_NIGHT`、`SPR_TEST_A_CASUAL_NEUTRAL`、`SPR_TEST_A_CASUAL_SMILE`、`SPR_TEST_B_CASUAL_NEUTRAL`、`SPR_TEST_B_CASUAL_UNEASY`、`SPR_TEST_B_CASUAL_SMILE`。全部为已登记素材，画布 1920×1080、立绘 500×760 底部锚点、同角色同一画布。
- **音频**：`BGM_TEST_DAILY`（fadein 1.5，仅镜头 1 触发一次；镜头 13 先 `stop_music` fadeout 2.0，再 `pause` 2.0 让淡出走完）。`SFX_TEST_TAPE`、`SFX_TEST_RAIN` 绑定磁带/录音语义，本场不使用。
- **站位**：林遥 `left`、周宁 `right`，全场固定；镜头内不出现 `position` 事件，避免无据走位。
- **能力边界**：未注册滤镜、粒子、多背景叠加、能力表以外的转场与动画；本设计不使用。午后光感只由 `BG_TEST_ROOM_DAY` 承担，时段变化只由一个 `background` 事件承担。

### 动画与转场语义（统一 ATL）

- `fade_in`：镜头 1 两张立绘开场渐显，由项目基础 ATL 时长执行。
- `close_up` / `step_back` 成对使用，两处：镜头 2 → 镜头 3（观察她填卡 → 交还构图）；镜头 12 → 镜头 13（请求推近 → 收束到整间阅览室）。两处都只作用于周宁，避免镜头语言混杂。
- `fade`：只出现在两个 `background` 事件（开场、时段推移），其余镜头 `转场进入` 为 None，保证同场画面连续、可回滚与可快进。
- 换景连续性：镜头 11 的 `background` 按 `scene` 语义执行时会清空立绘层，因此该镜 `background` 后紧随两条无动画 `show_character`（林遥 `left`、周宁 `right`，表情取上一镜末状态），再进入 L027。站位与表情承接上一镜末状态；实现时建议把 `background` 与这两条 `show_character` 合并到同一次 `with fade`（见映射提示），避免淡变结束后立绘瞬现。
- `pause`：全部为 0.5–2.0 秒的静默节拍，不替代点击推进；快进/自动播放时按引擎默认策略完成或跳过。

### 控制流与存档连贯性

- 段 `sc002_intro`：镜头 1–10；末镜镜头 10 以 `jump: sc002_end` 结束，对应源稿 `next: sc002_end`。
- 段 `sc002_end`：镜头 11–13；末镜镜头 13 无跳转事件，段末 `return`。
- 源稿无选项，本设计不新增 `choice`、不新增分支或互斥路线。
- 存档/回滚以段 `sc002_intro`、`sc002_end` 的 label 边界为默认粒度；若实现方需要镜头级检查点，检查点应插在该镜首个事件之前，进入画面以该镜“场景/角色状态”所记为起点（换景的镜头 11 需在检查点后重放两条 `show_character`）。不承诺从镜头中途读档后仅靠“该镜首个 `show_character`/`expression` 事件”复原。回滚不跨越 `jump` 之后的状态。

### 建议 .rpy 结构

- `label sc002_intro`：镜头 1–10，顺序写入；镜头 10 末尾 `jump sc002_end`。
- `label sc002_end`：镜头 11–13，顺序写入；末尾 `return`。
- 开场 `image`/`define` 只引用上述已登记素材与 BGM，不新增图片名或角色名。

### Ren'Py 映射提示

- `background` → `scene bg_test_room_day with fade` / `scene bg_test_room_night with fade`；`scene` 会清空立绘层，故同一镜内的 `background` 之后须按原站位重 `show` 角色（镜头 11：`show 林遥 neutral at left`、`show 周宁 smile at right`，该两条事件已写入镜头 11 事件表）。推荐把这三条事件合并为同一次转场：先 `scene bg_test_room_night`、再两条 `show`、最后统一 `with fade`，淡变期间立绘随新场景一起切换，不会瞬现；逐条执行 `scene ... with fade` 再重 `show` 也符合事件表，只是淡变结束后重 show 会瞬现。
- `show_character` → `show 林遥 neutral at left` / `show 周宁 neutral at right`；仅镜头 1 的两条带 `fade_in` 基础 ATL，镜头 11 换景后的两条重 show 不带过渡。
- `expression` → `show 周宁 uneasy` 等（同画布表情切换）。
- `animation` → 项目内 `close_up` / `step_back` 基础 ATL；`music` → `play music ... fadein 1.5`；`stop_music` → `stop music fadeout 2.0`；`pause` → `renpy.pause(秒)`。
- 本文档只做设计，不写 `.rpy` 代码；逐事件机械转换为实现步骤。

### 素材需求（不进入本轮演出）

以下缺口只登记需求，本轮演出不引用，不新增素材 ID 到实际演出：

| 需求 ID | 类型 | 规格 | 用途 | 优先级 |
| --- | --- | --- | --- | --- |
| REQ_SC002_BG_DUSK | background | 1920×1080 WebP，同一阅览室“窗外发灰”的黄昏版（介于日/夜之间） | SC002_L027 时段过渡更准确 | 中 |
| REQ_SC002_CG_EMPTY_CARD | cg | 1920×1080 WebP，窗边空卡/桌角借书卡特写 | SC002_L026、L030、L032、L035 的空卡母题 | 低 |
| REQ_SC002_SFX_CARD_SLIDE | sfx | 0.3s 内，卡纸在木桌滑动与顿齐声 | SC002_L001、L004 | 中 |
| REQ_SC002_SFX_ERASER | sfx | 1.0–2.0s，橡皮摩擦与碎屑落桌声 | SC002_L011、L017、L018 | 低 |
| REQ_SC002_SFX_BELL | sfx | 阅览室整点钟声，单响 | SC002_L027 | 中 |
| REQ_SC002_SFX_BAG | sfx | 借阅袋提起的布料/提手声 | SC002_L035 | 低 |
| REQ_SC002_EXPR_A_FOCUS | sprite | 500×760 RGBA，林遥“认真填写/尴尬”表情，同一画布 | SC002_L010、L021 | 低 |
| REQ_SC002_EXPR_B_FOCUS | sprite | 500×760 RGBA，周宁“专注擦卡”表情，同一画布 | SC002_L003、L011 | 低 |

## 项目执行数据（YAML）

```yaml
scene_id: SC002
route_id: ROUTE_COMMON
source_script: .local/m20/inputs/source/SC002.yaml
shots:
  - shot_id: SC002_SH01
    segment: sc002_intro
    emotional_intent: 午后整理开始，两人各守一侧的安静日常
    events:
      - background:
          asset_id: BG_TEST_ROOM_DAY
          transition: fade
      - music:
          asset_id: BGM_TEST_DAILY
          fadein: 1.5
      - show_character:
          character_id: CHR_TEST_A
          asset_id: SPR_TEST_A_CASUAL_NEUTRAL
          position: left
          animation: fade_in
      - show_character:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_NEUTRAL
          position: right
          animation: fade_in
      - narration:
          line_id: SC002_L001
      - pause:
          seconds: 0.6
      - dialogue:
          line_id: SC002_L002

  - shot_id: SC002_SH02
    segment: sc002_intro
    emotional_intent: 注意力落到她手上的动作，观察里带一点在意
    events:
      - animation:
          character_id: CHR_TEST_B
          animation: close_up
      - narration:
          line_id: SC002_L003
      - narration:
          line_id: SC002_L004

  - shot_id: SC002_SH03
    segment: sc002_intro
    emotional_intent: 她不多解释，林遥心里承认自己一直在一张张重填
    events:
      - animation:
          character_id: CHR_TEST_B
          animation: step_back
      - dialogue:
          line_id: SC002_L005
      - dialogue:
          line_id: SC002_L006
      - pause:
          seconds: 0.5
      - narration:
          line_id: SC002_L007

  - shot_id: SC002_SH04
    segment: sc002_intro
    emotional_intent: 被点出错误的窘迫，两人第一次就同一张卡对话
    events:
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_UNEASY
      - dialogue:
          line_id: SC002_L008
      - narration:
          line_id: SC002_L009
      - dialogue:
          line_id: SC002_L010

  - shot_id: SC002_SH05
    segment: sc002_intro
    emotional_intent: 她示范擦一半、再看一眼的分寸，动作压住情绪
    events:
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_NEUTRAL
      - narration:
          line_id: SC002_L011
      - dialogue:
          line_id: SC002_L012
      - pause:
          seconds: 1.0

  - shot_id: SC002_SH06
    segment: sc002_intro
    emotional_intent: 松了一口气的窘迫，被一句平铺的事实接住
    events:
      - expression:
          character_id: CHR_TEST_A
          asset_id: SPR_TEST_A_CASUAL_SMILE
      - dialogue:
          line_id: SC002_L013
      - dialogue:
          line_id: SC002_L014

  - shot_id: SC002_SH07
    segment: sc002_intro
    emotional_intent: 递出橡皮，把选择权交回给林遥
    events:
      - expression:
          character_id: CHR_TEST_A
          asset_id: SPR_TEST_A_CASUAL_NEUTRAL
      - narration:
          line_id: SC002_L015
      - dialogue:
          line_id: SC002_L016
      - pause:
          seconds: 0.8

  - shot_id: SC002_SH08
    segment: sc002_intro
    emotional_intent: 她不催、不越过桌角，体贴落在动作上
    events:
      - narration:
          line_id: SC002_L017
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_SMILE
      - narration:
          line_id: SC002_L018
      - pause:
          seconds: 1.0

  - shot_id: SC002_SH09
    segment: sc002_intro
    emotional_intent: 请教与纠正之间的轻松，笔尖上的小小失败
    events:
      - dialogue:
          line_id: SC002_L019
      - dialogue:
          line_id: SC002_L020
      - narration:
          line_id: SC002_L021
      - pause:
          seconds: 0.8
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_NEUTRAL
      - dialogue:
          line_id: SC002_L022

  - shot_id: SC002_SH10
    segment: sc002_intro
    emotional_intent: 嘴上还完、手里接过，日常里的一次默许；空卡留白收段
    events:
      - dialogue:
          line_id: SC002_L023
      - dialogue:
          line_id: SC002_L024
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_SMILE
      - narration:
          line_id: SC002_L025
      - pause:
          seconds: 1.0
      - narration:
          line_id: SC002_L026
      - pause:
          seconds: 1.2
      - jump:
          target: sc002_end

  - shot_id: SC002_SH11
    segment: sc002_end
    emotional_intent: 钟声与发灰的窗，时间往前推；明天的约定说得平静
    events:
      - background:
          asset_id: BG_TEST_ROOM_NIGHT
          transition: fade
      - show_character:
          character_id: CHR_TEST_A
          asset_id: SPR_TEST_A_CASUAL_NEUTRAL
          position: left
      - show_character:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_SMILE
          position: right
      - narration:
          line_id: SC002_L027
      - pause:
          seconds: 1.0
      - expression:
          character_id: CHR_TEST_A
          asset_id: SPR_TEST_A_CASUAL_SMILE
      - dialogue:
          line_id: SC002_L028
      - dialogue:
          line_id: SC002_L029
      - narration:
          line_id: SC002_L030
      - pause:
          seconds: 0.8
      - dialogue:
          line_id: SC002_L031

  - shot_id: SC002_SH12
    segment: sc002_end
    emotional_intent: 窗边那张别收，是全场唯一一次明确要求保留某样东西的交代
    events:
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_NEUTRAL
      - animation:
          character_id: CHR_TEST_B
          animation: close_up
      - dialogue:
          line_id: SC002_L032
      - dialogue:
          line_id: SC002_L033
      - pause:
          seconds: 0.8
      - expression:
          character_id: CHR_TEST_B
          asset_id: SPR_TEST_B_CASUAL_SMILE
      - dialogue:
          line_id: SC002_L034
      - pause:
          seconds: 1.2

  - shot_id: SC002_SH13
    segment: sc002_end
    emotional_intent: 收束到空卡与两盏灯，把余地留在原处
    events:
      - animation:
          character_id: CHR_TEST_B
          animation: step_back
      - narration:
          line_id: SC002_L035
      - stop_music:
          fadeout: 2.0
      - pause:
          seconds: 2.0
```
