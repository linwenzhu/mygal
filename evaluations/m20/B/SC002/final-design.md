# 故事板：两张借书卡（SC002）

## 总览
- **基调**：午后阅览室的安静克制。几乎靠手上动作、停顿和短句推进；从"重填借书卡"的细节走到递橡皮、留出一张空卡，关系停在初次见面后的小幅信任，不做感情定性。
- **角色**：林遥（CHR_TEST_A，视角人物，先动手再问，习惯承认自己做得太快）、周宁（CHR_TEST_B，句子短，先讲具体事实，整理东西仔细）
- **场景**：sc002_intro（BG_TEST_ROOM_DAY）→ sc002_end（BG_TEST_ROOM_NIGHT，窗外转灰）
- **核心演出点**：1）L008–L010 周宁指出日期写反、林遥被说中的一下；2）L011–L018 两人交接橡皮、小心擦卡的手上过程；3）L026 / L030 / L032 窗边那张空卡被留出位置、被嘱咐"别收"

---

## 镜头 1：午后，桌角推过去的一摞

- **剧情**：建立午后阅览室与桌上摊开的借书卡：卡按两张一叠摊在桌上；林遥把最厚的一摞从桌角推过去，周宁提醒他把手放慢。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）；show_character 入场，animation fade_in
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）；show_character 入场，animation fade_in
- **对话 / 旁白**：
  > 旁白（SC002_L001）："第二天下午，借书卡摊在桌上，两张一叠，压着借书日期那一栏。窗外的光斜进来，纸边浮着一层灰。我把最厚的一摞从桌角推过去，卡面在桌面上蹭出一点声响。"
  > 周宁（SC002_L002）："推慢点，边要翘。"
- **视觉效果**：
  - 主要：slow_zoom（镜头极缓轻推向桌面方向，幅度很小，双人构图始终保持在画面内）
  - 次要：两名角色入场时 animation fade_in（show_character 自带淡入）
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（music 事件，fadein 2.0，循环播放；本场景唯一一次触发）
  - SFX：无（L001 的卡片摩擦声无已登记素材，只记入素材需求，本轮不触发）
  - 语音：无
- **转场进入**：fade（从黑入场）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 无选项：源稿无选择点，不新增 menu/choice
- **预估时长**：~22 秒

---

## 镜头 2：接住，抹平，顿齐

- **剧情**：周宁伸手接住那摞卡，抹平卷边；她填得慢，一张填完在桌上顿一顿、对齐才放去左边。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白（SC002_L003）："她伸手把那摞卡接住，拇指压在最上面一张的边角，把卷起的地方抹平。我这才看见，她写字的时候把名字写在格子正中，日期靠右，两边留白一样宽。"
  > 旁白（SC002_L004）："她写得慢。一张填完，要把卡在桌面上顿一顿，对齐了才放去左边。"
- **视觉效果**：
  - 主要：无（延续镜 1 轻推后的双人构图，保持静止，动作信息由旁白和停顿承担，不加镜头运动）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：SFX_TEST_TAPE（L004 卡在桌面顿齐时的短促机械轻响，复用已登记的机械轻响素材）
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 0.8 秒（L004 之后：让"顿一顿、对齐"的动作落稳再出下一句）
  - 无选项
- **预估时长**：~15 秒

---

## 镜头 3：你以前填过？

- **剧情**：林遥第一次主动发问，周宁用一句话挡回去；问句短，回答更短。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 林遥（SC002_L005）："你以前填过？"
  > 周宁（SC002_L006）："图书馆的卡，不都长这样。"
- **视觉效果**：
  - 主要：close_up（镜头推近林遥一侧，落在发问的人身上）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 无选项
- **预估时长**：~10 秒

---

## 镜头 4：这张的日期写反了

- **剧情**：周宁把写反日期的卡递过来，点明是林遥的字；林遥承认，并且刚才还在找这张卡。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）；L009 时 animation shake（轻微一震，被说中）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）；递卡由既有 left/right 站位与对白/旁白承载，不做位移、不加动作事件
- **对话 / 旁白**：
  > 旁白（SC002_L007）："我没说这间阅览室的卡以前没人管。借书人自己把日期写满，字常常挤到装订线上，我得一张张重填。"
  > 周宁（SC002_L008）："这张的日期写反了。"
  > 旁白（SC002_L009）："她把卡递到我面前。昨天的日期果然落进了还书栏，是我的字。"
  > 林遥（SC002_L010）："我写的。我刚才还在找它。"
- **视觉效果**：
  - 主要：step_back（镜头从镜头 3 的近景拉回双人构图，让递卡与接话都留在画面里）
  - 次要：shake（林遥在 L009 时轻微一震）
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 无选项
- **预估时长**：~25 秒

---

## 镜头 5：先擦掉一半，看了看

- **剧情**：林遥伸手去拿，卡被按在桌上；周宁抽出橡皮沿角轻擦，先擦一半、看了看，再擦剩下的一半，提醒再擦就破了。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）；L012 说话时短暂切不安表情（SPR_TEST_B_CASUAL_UNEASY）一句，L012 之后即回中性（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白（SC002_L011）："我伸手去拿，卡按在桌上没动。她说擦这种印子不能用指甲，随即从笔筒里抽出橡皮，沿着一角轻轻擦，先擦掉一半，看了看，再擦剩下的一半。"
  > 周宁（SC002_L012）："再擦就破了。"
  > 林遥（SC002_L013）："我以为它被我弄丢了。"
  > 周宁（SC002_L014）："在桌上，我捡起来的。"
- **视觉效果**：
  - 主要：close_up（镜头轻推近桌上被按住的那张卡，强调"卡按在桌上没动"）
  - 次要：expression（周宁 L012 切 SPR_TEST_B_CASUAL_UNEASY，L012 之后回 SPR_TEST_B_CASUAL_NEUTRAL）
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无（橡皮摩擦与纸张声无已登记素材，只记入素材需求）
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 0.6 秒（L011 之后、L012 之前：先擦一半、看了看的停顿）
  - 无选项
- **预估时长**：~30 秒

---

## 镜头 6：橡皮递过来

- **剧情**：卡翻面，背面还有林遥写错的数字；周宁把橡皮递给林遥，让他自己擦轻一点。林遥擦到一半停下，她不催，把排好的卡往自己那边收、空出桌角，橡皮屑也拢到一边。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL；承接镜 5 L012 之后，本镜不再切表情）
- **对话 / 旁白**：
  > 旁白（SC002_L015）："她把卡翻过来，背面还有我早上写错的一个数字。我小声叹了口气，她把橡皮递给我。"
  > 周宁（SC002_L016）："你自己来。擦轻点。"
  > 旁白（SC002_L017）："我照着擦，擦到一半停下。她没催，把已经排好的卡往自己那边收了收，空出桌角让我放橡皮。"
  > 旁白（SC002_L018）："橡皮屑落在桌上，她用手心拢到一边，没有往地上掸。"
- **视觉效果**：
  - 主要：slow_zoom（镜头随擦卡的动作极缓贴近桌面，幅度很小）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 1.0 秒（L017 之后：我擦到一半停下、她没催的留白）
  - 无选项
- **预估时长**：~25 秒

---

## 镜头 7：字怎么都写在中间

- **剧情**：林遥问起周宁的写字习惯，周宁答"两边留一样多，看着不满"。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL；本镜内不切表情）
- **对话 / 旁白**：
  > 林遥（SC002_L019）："你字怎么都写在中间？"
  > 周宁（SC002_L020）："两边留一样多，看着不满。"
- **视觉效果**：
  - 主要：无（延续镜 6 的桌面近景，画面落在卡面两侧的留白上；本镜不再叠加镜头运动，问句与答案都交给留白构图）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 无选项
- **预估时长**：~12 秒

---

## 镜头 8：不是写正中，是两边留一样

- **剧情**：林遥试写一张写偏了；周宁把卡转了个方向，让他照着边线写，纠正他的理解。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白（SC002_L021）："我试了一张，写偏了。她把那张卡转了个方向，让我照着边线写。"
  > 周宁（SC002_L022）："不是写正中，是两边留一样。"
- **视觉效果**：
  - 主要：step_back（镜头退回双人构图，给"转卡、照边线写"的解释动作留空间）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 无选项
- **预估时长**：~18 秒

---

## 镜头 9：那今天归你管

- **剧情**：林遥顺口把今天的事推给周宁，周宁说自己东西已经还完了，但说完还是把下一摞接了过去。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL；本镜不切表情，"说完还是接过"由旁白 L025 与 pause 承担）
- **对话 / 旁白**：
  > 林遥（SC002_L023）："那今天归你管。"
  > 周宁（SC002_L024）："我东西已经还完了。"
  > 旁白（SC002_L025）："她说完，还是把下一摞接了过去。"
- **视觉效果**：
  - 主要：无（保持双人构图，"接过下一摞"由旁白 L025 与 pause 承担，不加镜头运动）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 0.8 秒（L025 之后：让"接过下一摞"的动作完成再切镜）
  - 无选项
- **预估时长**：~20 秒

---

## 镜头 10：窗边那张空卡

- **剧情**：段末收束。窗边还剩一张卡，谁都没去拿；林遥把它往窗台里侧推了推，留出位置，然后转入下一段。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白（SC002_L026）："窗边还空着一张卡，谁都没去拿。我把它往窗台里侧推了推，留出位置。"
- **视觉效果**：
  - 主要：step_back（镜头拉开，把窗边那块空位留在画面构图里）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（源稿一行旁白，点击推进）
  - 镜头内 pause 1.5 秒（L026 之后：空卡无人去拿的静止）
  - 段末：jump → label sc002_end（对应源稿 sc002_intro.next）
  - 无选项
- **预估时长**：~12 秒

---

## 镜头 11：钟敲了一下，窗外发灰

- **剧情**：进入 sc002_end。钟敲一下，窗外已经发灰，桌上分成三摞；林遥提议把没填完的放一起，明天接着来。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白（SC002_L027）："钟敲了一下。我抬头，窗外已经发灰。桌上分成三摞：写好的、要重填的、还没拆的新卡。"
  > 林遥（SC002_L028）："没填完的放一起吧，明天接着来。"
- **视觉效果**：
  - 主要：无（日夜换景由转场 dissolve 承担，本镜不再叠加视觉特效）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无（L027 的钟声无已登记素材，只记入素材需求；不拿 SFX_TEST_RAIN 顶替）
  - 语音：无
- **转场进入**：dissolve（BG_TEST_ROOM_DAY → BG_TEST_ROOM_NIGHT，窗外由光转灰）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 0.5 秒（L027 之后：钟响之后的静默，让换景落地）
  - 无选项
- **预估时长**：~18 秒

---

## 镜头 12：明天我下午来

- **剧情**：周宁说明天下午来；她把没填的卡并成一摞、用橡皮筋束好放到窗边空卡旁，位置由她挑；林遥说明天早点来，周宁叮嘱窗边那张别收。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL）；L032 说话时切微笑（SPR_TEST_B_CASUAL_SMILE），L032 之后即回中性（SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 周宁（SC002_L029）："明天我下午来。"
  > 旁白（SC002_L030）："她把没填的卡并成一摞，用橡皮筋束好，放在窗边那张空卡旁边。位置是她挑的，我没有动。"
  > 林遥（SC002_L031）："那我明天早点来。"
  > 周宁（SC002_L032）："窗边那张，别收。"
- **视觉效果**：
  - 主要：slow_zoom（镜头极缓轻推向窗边那张空卡与并好的那摞，幅度很小，双人构图与窗边那块同时留在画面内）
  - 次要：expression（周宁 L032 切 SPR_TEST_B_CASUAL_SMILE，L032 之后回 SPR_TEST_B_CASUAL_NEUTRAL）
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 0.6 秒（L030 之后：束卡、摆到空卡旁的动作停顿）
  - 无选项
- **预估时长**：~25 秒

---

## 镜头 13：她把借阅袋提起来

- **剧情**：收尾。两个人一个字一个字地应下；周宁提起借阅袋，林遥把桌上最后一张卡收进盒子，窗玻璃映出两盏灯，空卡还在原处、边角没有卷。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，便服，中性表情（SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁（CHR_TEST_B）：right，便服，中性表情（SPR_TEST_B_CASUAL_NEUTRAL；承接镜 12 L032 之后）；L035 之后 animation fade_out 再 hide_character
- **对话 / 旁白**：
  > 林遥（SC002_L033）："好。"
  > 周宁（SC002_L034）："嗯。"
  > 旁白（SC002_L035）："她提起借阅袋。我把桌上最后一张卡收进盒子，窗玻璃上映出两盏灯，那张空卡还在原处，边角没有卷。"
- **视觉效果**：
  - 主要：无（延续镜 12 轻推后的双人构图，不再加镜头运动）
  - 次要：animation + hide_character（周宁 L035 之后：先 animation fade_out，再 hide_character，hide_character 不另配 transition；两者都在结尾 pause 2.0 内完成，保证"提起借阅袋"可见）
- **音效 / 音乐**：
  - BGM：stop_music（fadeout 2.0，随收尾淡出）
  - SFX：无
  - 语音：无
- **转场进入**：None（保持前一镜头画面）
- **玩家交互**：
  - 类型：click（逐句点击推进）
  - 镜头内 pause 2.0 秒（L035 之后：结尾留白，空卡仍在原处、边角没有卷；周宁的 fade_out 与 hide_character 也在这一 pause 内完成）
  - 段末：return（对应源稿 sc002_end 无 next）
  - 无选项
- **预估时长**：~20 秒

---

## 实施备注（Implementation notes）

- **需准备的资源**（均取自 manifest 已登记 ID，不新增素材/许可证）：
  - 图像：BG_TEST_ROOM_DAY、BG_TEST_ROOM_NIGHT（1920×1080）；SPR_TEST_A_CASUAL_NEUTRAL、SPR_TEST_B_CASUAL_NEUTRAL、SPR_TEST_B_CASUAL_UNEASY、SPR_TEST_B_CASUAL_SMILE（500×760，统一底部锚点）
  - 音频：BGM_TEST_DAILY（music 事件仅触发一次，循环播放）、SFX_TEST_TAPE（镜头 2 一处，作卡片轻响复用）
  - 未使用：SPR_TEST_A_CASUAL_SMILE（本场林遥保持中性）、SFX_TEST_RAIN（"仅作为录音内容提示"，本场不涉及录音内容，故不触发）
- **素材需求（本轮不进演出，只登记）**：
  - SFX：卡片在桌面摩擦声（L001）、橡皮/纸张摩擦声（L011、L015–L018）、钟声（L027）
  - 图像：借书卡/橡皮/借阅袋的道具或手部特写 CG（manifest 无，禁止新增引用，故镜头改用构图与旁白承载）
- **需配置的特效**：无 ★★ 以上自定义 shader、无 Live2D、无 3D Stage、无粒子；全部演出只用已注册 animation（fade_in、fade_out、shake、slow_zoom、close_up、step_back）、已注册 transition（fade、dissolve）与 expression / position / hide_character / music / stop_music / sound / pause / jump / return。
- **能力清单**：background、show_character、hide_character、expression、animation、dialogue、narration、music、stop_music、sound、pause、jump、return；positions 仅 left / right；transitions 仅 fade / dissolve；animations 仅 fade_in / fade_out / shake / slow_zoom / close_up / step_back。全部在 capabilities.yaml 注册范围内。
- **能力与站位约束**：positions 仅用 left / right，两角色全片不换站位；不引用 show_cg（无已登记 CG 素材）；不新增 choice/menu，全片无选项与分支。
- **建议 .rpy 结构**：
  - 两段与源稿一一对应：label sc002_intro（镜头 1–10）→ 段末 jump sc002_end；label sc002_end（镜头 11–13）→ 段末 return
  - 可与 SC001 同级调用；图像名可用 asset_id 小写化后在脚本开头统一 image 定义
- **Ren'Py 映射提示**：参考 references/renpy-mapping.md 获取 transition / ATL / expression / pause / stop_music 的对应写法；立绘按 500×760 底部锚点摆放在 1920×1080 画布上。
