# 故事板：抽屉里的磁带（SC003 · 公共线）

## 总览

- **基调**：闭馆前的低照度日常被“盒子被挪动”轻轻划开一道口子；对峙语气平稳，和解落在动作、停顿与站位里，结尾随熄灯安静收黑。
- **角色**：林遥（CHR_TEST_A，整理阅览室的视角人物，便服；先行动、后解释，解释时会停顿）；周宁（CHR_TEST_B，来归还借阅物，便服；句子短，先讲具体事实，手上绕着围巾——围巾无立绘素材，见素材需求）
- **场景**：BG_TEST_ROOM_NIGHT（同一阅览室夜间版：窗外已暗，室内靠窗一排灯亮）
- **核心演出点**：
  1. 周宁停在门口不上前，不安由“盒子不在桌上”起（镜头 3–5）
  2. 林遥承认“忘了它是你的”之前的一拍停顿（镜头 7）
  3. 周宁蹲下把盒子摆回架上、盒沿与架边对成一条线，以及她走后的熄灯（镜头 10–11）

## 统一规格

- 画布 1920×1080；立绘 500×760、底部锚点、同一角色同一画布；按统一基础 UI/ATL 语义呈现，不新增注册表以外的特效。
- 基础 UI 对话框；转场只用 fade / dissolve；站位只用 left / center / right；逐镜动画只取注册表（enter_left、enter_right、fade_in、fade_out、shake、bounce、move_center、close_up、step_back、slow_zoom）。
- 事件只用 background / show_character / hide_character / expression / position / animation / dialogue / narration / music / stop_music / sound / transition / pause / jump；本场无选项、无分支。
- 快进、自动播放、读档、回滚：pause 与转场可被 skip 跳过，演出不依赖任何状态变量，段界即安全读档点。

---

## 镜头 1（SC003_SH01）：闭馆前的阅览室

- **段落**：sc003_intro
- **情绪**：闭馆前的安静例行，空场先把“待归还盒挡在过道中间”交代清楚
- **剧情**：空镜建立夜间阅览室，旁白交代闭馆前的整理与挡路的盒子。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 无角色出场（推车与桌上的待归还盒随背景呈现）
- **对话 / 旁白**：
  > 旁白：[SC003_L001] "闭馆前的阅览室只剩靠窗一排灯亮着。我把推车上的旧书按编号排好，回头看时，桌上那只待归还盒正挡在过道中间。"
- **视觉效果**：
  - 主要：画面自黑场 fade 淡入，空场停留一拍
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（fadein 1.5 秒，本场唯一一次触发）
  - SFX：无
  - 语音：无（未登记语音素材）
- **转场进入**：fade
- **玩家交互**：类型：click（旁白推进；镜内 pause 1.0 秒）
- **预估时长**：~10 秒

---

## 镜头 2（SC003_SH02）：把推车推回门边

- **段落**：sc003_intro
- **情绪**：例行整理里的一点日常质感，盒内轻撞的闷响先落地
- **剧情**：林遥入画整理，旁白交代阅览室格局，随后把盒子挪到窗下；盒内轻轻一撞。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（SPR_TEST_A_CASUAL_NEUTRAL；fade_in 入场）
- **对话 / 旁白**：
  > 旁白：[SC003_L002] "这间阅览室不大，闭馆前得把推车推回门边，过道要留给最后一批还书的人。"
  > 旁白：[SC003_L003] "我把它挪到窗下的空地上。盒子落地时里面轻轻撞了一声，闷闷的。磁带还躺在盒子原来的位置上。"
- **视觉效果**：
  - 主要：林遥 right 位 fade_in（空场后第一次出现）
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：SFX_TEST_TAPE（盒子落地、盒内轻撞的短促声响，一次）
  - 语音：无
- **转场进入**：None（沿用镜头 1 画面）
- **玩家交互**：类型：click（旁白推进；盒响后 pause 0.6 秒）
- **预估时长**：~16 秒

---

## 镜头 3（SC003_SH03）：门口站着周宁

- **段落**：sc003_intro
- **情绪**：她停在门口、手绕在围巾里，不往里走的那一下迟疑
- **剧情**：旁白点出周宁站在门口、没有进门，对峙前的第一道静场。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（沿用）
  - 周宁：left，便服，中性（SPR_TEST_B_CASUAL_NEUTRAL；fade_in 入场）
- **对话 / 旁白**：
  > 旁白：[SC003_L004] "门口站着周宁。她的手还绕在围巾里，没有往里走。"
- **视觉效果**：
  - 主要：周宁 left 位 fade_in，隔着过道与林遥同框
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（旁白推进；镜内 pause 0.6 秒）
- **预估时长**：~8 秒

---

## 镜头 4（SC003_SH04）：盒子原来在桌上

- **段落**：sc003_intro
- **情绪**：不安从“位置不对”开始，她的句子越短，顾虑越具体
- **剧情**：周宁只讲事实：盒子原来在桌上、上次走时在桌子右边；林遥承认自己挪过，并给出理由。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（沿用）
  - 周宁：left，便服，中性 → 不安（L006 前切 SPR_TEST_B_CASUAL_UNEASY）
- **对话 / 旁白**：
  > 周宁（平）：[SC003_L005] "盒子原来在桌上。"
  > 周宁（不安）：[SC003_L006] "我上次走的时候，它在桌子右边。"
  > 林遥（直接）：[SC003_L007] "是我挪的。"
  > 林遥：[SC003_L008] "搬书的时候它挡在过道中间，推车推不过去。"
- **视觉效果**：
  - 主要：周宁表情切到 UNEASY，不安落在“桌子右边”这句上
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（逐句点击推进）
- **预估时长**：~18 秒

---

## 镜头 5（SC003_SH05）：她往前走了两步

- **段落**：sc003_intro
- **情绪**：她先确认磁带还在，再走进过道；目光移动的过程比问句更紧
- **剧情**：周宁确认磁带还在盒里，林遥说明只挪了盒子；她走进两步，视线在手上、窗下与林遥脸上来回。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（沿用）
  - 周宁：left → center（move_center），便服，不安（SPR_TEST_B_CASUAL_UNEASY，沿用）
- **对话 / 旁白**：
  > 周宁（压着）：[SC003_L009] "磁带还在里面吗？"
  > 林遥：[SC003_L010] "在。我只挪了盒子，里面的东西没碰。"
  > 周宁：[SC003_L011] "我进门先看桌子。桌上是空的。"
  > 旁白：[SC003_L012] "她往前走了两步，目光从我手上移到窗下，又落回我脸上。围巾在她手里收紧了一点。"
- **视觉效果**：
  - 主要：周宁 move_center 前移两步，与旁白同步；两人由隔过道变为同框对谈
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（旁白推进；镜内 pause 0.5 秒；段末 jump sc003_conflict）
- **预估时长**：~22 秒

---

## 镜头 6（SC003_SH06）：我以为你把磁带当阅览室的东西用了

- **段落**：sc003_conflict
- **情绪**：她把猜测说成陈述，语气平；林遥一时接不上话
- **剧情**：周宁说出真正的顾虑；林遥反问“用它？”后，周宁把“谁整理谁就能拿去用”的逻辑讲完。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（沿用）
  - 周宁：center，便服，中性（由 UNEASY 切回 NEUTRAL，对应“她讲得很平”）
- **对话 / 旁白**：
  > 周宁（平，陈述）：[SC003_L013] "我以为你把磁带当阅览室的东西用了。"
  > 旁白：[SC003_L014] "我一时没接上话。"
  > 林遥（反问）：[SC003_L015] "用它？"
  > 周宁：[SC003_L016] "我以为这里的东西，谁整理谁就能拿去用。我的也一样。"
- **视觉效果**：
  - 主要：周宁表情切回 NEUTRAL，站位维持 center
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（对白推进；L014 后 pause 0.8 秒的空白）
- **预估时长**：~24 秒

---

## 镜头 7（SC003_SH07）：我漏了哪一步

- **段落**：sc003_conflict
- **情绪**：旁白先认出自己漏的那一步，承认分两句说，中间留一拍
- **剧情**：林遥听完才意识到漏了哪一步，先承认“忘了说”，停一下，再把“忘了它是你的”说出口。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（SPR_TEST_A_CASUAL_NEUTRAL，沿用；L020 前 close_up）
  - 周宁：center，便服，中性（沿用）
- **对话 / 旁白**：
  > 旁白：[SC003_L017] "她讲得很平，一句一句都落在具体的地方。我听完，才意识到自己漏了哪一步。"
  > 林遥（放慢）：[SC003_L018] "我动盒子之前，该先跟你说一声。这件事我忘了说。"
  > 旁白：[SC003_L019] "话到这儿我停了一下，想把剩下的解释放后面，先让她听见我承认的那部分。"
  > 林遥（低声）：[SC003_L020] "我把它当成桌上的一个盒子，忘了它是你的。"
- **视觉效果**：
  - 主要：林遥 close_up 贴近，收住承认的那一句
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（对白推进；L019 后 pause 1.0 秒的停顿）
- **预估时长**：~26 秒

---

## 镜头 8（SC003_SH08）：跟我以为的，我分不出来

- **段落**：sc003_conflict
- **情绪**：她用“分不出来”把界线重新划清；抿嘴那一下没收回去
- **剧情**：周宁重申磁带一直在盒里；林遥解释只是不想挡推车；周宁指出两种说法她分辨不出，抿嘴收回又没收回。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（沿用）
  - 周宁：center，便服，中性 → 不安（L024 前切 SPR_TEST_B_CASUAL_UNEASY）
- **对话 / 旁白**：
  > 周宁：[SC003_L021] "它一直在盒子里。"
  > 林遥：[SC003_L022] "我知道。我只是不想让它挡着推车。"
  > 周宁（直）：[SC003_L023] "你说只是挡了推车。跟我以为的，我分不出来。"
  > 旁白：[SC003_L024] "她抿了一下嘴，像是觉得这话太直，却没有收回去。"
- **视觉效果**：
  - 主要：周宁表情切到 UNEASY，落在抿嘴的旁白前
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（对白推进；镜内 pause 0.8 秒；段末 jump sc003_resolve）
- **预估时长**：~22 秒

---

## 镜头 9（SC003_SH09）：空出桌边

- **段落**：sc003_resolve
- **情绪**：先让位、再问，主动权交回她手上
- **剧情**：林遥把推车后撤半步、空出桌边，问要不要把盒子放回桌上；周宁否掉，理由是“人来人往”。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性（SPR_TEST_A_CASUAL_NEUTRAL，沿用；L025 前 step_back）
  - 周宁：center，便服，不安（SPR_TEST_B_CASUAL_UNEASY，沿用）
- **对话 / 旁白**：
  > 旁白：[SC003_L025] "我把推车往后挪了半步，空出桌边那块位置。盒子还在窗下，桌上空着，怎么放由她定。"
  > 林遥（征询）：[SC003_L026] "要我放回桌上吗？"
  > 周宁：[SC003_L027] "不用。别放桌上，那儿人来人往。"
  > 林遥：[SC003_L028] "你说放哪儿，我照你说的放。"
- **视觉效果**：
  - 主要：林遥 step_back 后撤半步，位置让出桌边
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（对白推进）
- **预估时长**：~22 秒

---

## 镜头 10（SC003_SH10）：放架上，一眼看得见

- **段落**：sc003_resolve
- **情绪**：她把盒子摆正、盒沿对成一条线；规则也在这一来一往中说定
- **剧情**：周宁不立刻回答，绕好围巾、蹲下端盒，指定放到进门一排的架上；林遥提出“先问一句”的规则，她应下。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，中性 → 微笑（L034 前切 SPR_TEST_A_CASUAL_SMILE）
  - 周宁：center，便服，不安 → 中性（L030 前切回 SPR_TEST_B_CASUAL_NEUTRAL）
- **对话 / 旁白**：
  > 旁白：[SC003_L029] "她没有立刻回答。她把围巾绕好，蹲下去，双手把盒子端起来。"
  > 周宁：[SC003_L030] "放架上。进门这一排，一眼看得见。"
  > 旁白：[SC003_L031] "架子离桌不远，比窗下显眼。她把盒子摆正，盒沿和架子的边对成一条线，才直起身。"
  > 林遥（认真）：[SC003_L032] "下次我要动你的东西，先问一句。"
  > 周宁：[SC003_L033] "嗯。"
  > 林遥（放缓，微笑）：[SC003_L034] "要是你先看见我动了，也直接说，别自己猜。"
- **视觉效果**：
  - 主要：林遥表情切到 SMILE，落在双方说定规则这一句
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY（延续）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（对白推进；L029 后 pause 1.2 秒的等待）
- **预估时长**：~32 秒

---

## 镜头 11（SC003_SH11）：她没有再动它

- **段落**：sc003_resolve
- **情绪**：她只给一个短的眼神就离开；熄灯后盒子还在架上，这一次没有被碰
- **剧情**：她看一眼应下，走向门口、拿外套、回头看一眼架上的盒子才推门出去；林遥关灯，房间暗下来，盒子仍看得清。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥：right，便服，微笑（沿用）→ 中性（周宁离场后切回 SPR_TEST_A_CASUAL_NEUTRAL）
  - 周宁：center，便服，中性 → 淡出离场（hide_character fade）
- **对话 / 旁白**：
  > 旁白：[SC003_L035] "她看了我一眼，那一眼比刚才短。"
  > 周宁（应下）：[SC003_L036] "我会说。"
  > 旁白：[SC003_L037] "她说完往门口走，拿起搭在椅背上的外套，又回头看了一眼架上的盒子，才推门出去。"
  > 旁白：[SC003_L038] "我关了靠窗那排灯。架上那个盒子在暗下来的房间里还看得清。这一回我没有再动它。"
- **视觉效果**：
  - 主要：周宁 fade 淡出离场；结尾画面 fade 收黑
  - 次要：无
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY → stop_music（fadeout 2.0 秒）
  - SFX：SFX_TEST_TAPE（关灯开关的短促机械声，一次）
  - 语音：无
- **转场进入**：None
- **转场出**：fade（熄灯后收黑）
- **玩家交互**：类型：click（旁白推进；离场后 pause 1.0 秒，收黑后再 pause 1.0 秒；结尾无跳转，对应 return）
- **预估时长**：~32 秒

---

## 实施备注（Implementation notes）

- **段界与控制流**：sc003_intro（L001–L012）末 jump sc003_conflict；sc003_conflict（L013–L024）末 jump sc003_resolve；sc003_resolve（L025–L038）末无跳转，对应 Ren'Py return。两处 jump 与源稿两处 `next:` 一一对应，不是新增分支。
- **素材使用（全部已登记）**：背景 BG_TEST_ROOM_NIGHT；立绘 SPR_TEST_A_CASUAL_NEUTRAL、SPR_TEST_A_CASUAL_SMILE、SPR_TEST_B_CASUAL_NEUTRAL、SPR_TEST_B_CASUAL_UNEASY；音乐 BGM_TEST_DAILY；音效 SFX_TEST_TAPE（镜头 2 盒响、镜头 11 关灯，各一次）。
- **登记但本场未用**：BG_TEST_ROOM_DAY（与“窗外天黑/靠窗灯亮”不符）、SPR_TEST_B_CASUAL_SMILE（本场不外放笑意）、SFX_TEST_RAIN（仅代表录音内容，本场不播放录音，故不触发）。
- **需配置的特效**：无 ★★ 以上效果；全部为注册转场、注册 ATL 动画与常规立绘淡入淡出，不需要 shader、Live2D 或额外贴图。
- **建议 .rpy 结构**：单文件，按三个 segment 各建一个 label（sc003_intro / sc003_conflict / sc003_resolve），每镜一组事件顺序落地；段末按上述 jump/return 收束。
- **连贯性**：无选项、无状态变量；所有 pause 与转场可被快进/跳过，自动播放与回滚不改变演出顺序；三个段界可作为存档点。
- **Ren'Py 映射提示**：背景用 `scene ... with fade`；立绘位移用注册 ATL；BGM 淡入用 `fadein`，结尾 `stop music fadeout 2.0`；音效用 `play sound`；旁白/对白逐句推进。

## 素材需求（仅记录，本轮演出不引用）

| 需求 ID | 类型 / 规格 | 使用位置 | 情绪与参考 | 优先级 |
| --- | --- | --- | --- | --- |
| BG_TEST_ROOM_NIGHT_LIGHTS_OFF | background / 1920×1080 | 镜头 11，L038 熄灯后“暗下来的房间” | 室内灯全灭、仅窗光与架上轮廓可辨；参考 BG_TEST_ROOM_NIGHT 压暗版 | P1 |
| SPR_TEST_B_CASUAL_SCARF_NEUTRAL | sprite / 500×760，底部锚点 | 镜头 3、5、10，围巾绕在手里与绕好 | 不安与迟疑落在围巾动作上；参考 SPR_TEST_B_CASUAL_NEUTRAL 加围巾 | P1 |
| SPR_TEST_B_CASUAL_SCARF_UNEASY | sprite / 500×760，底部锚点 | 镜头 5、9，围巾收紧 | 同上，表情取不安 | P2 |
| SPR_TEST_A_CASUAL_SORRY | sprite / 500×760，底部锚点 | 镜头 7，L018、L020 承认段落 | 收敛、放慢的致歉表情；参考 SPR_TEST_A_CASUAL_NEUTRAL | P2 |
| CG_TEST_TAPE_BOX | cg / 1920×1080 | 镜头 2、9、10，窗下待归还盒与盒内磁带 | 旧物件、克制；参考背景中桌上的待归还盒 | P2 |
| SFX_TEST_DOOR_OPEN_CLOSE | sfx / 0.5–1.2 秒 | 镜头 11，L037 推门出去 | 木门开合的短声，不抢旁白 | P3 |

以上需求不进入本轮实际演出；本轮事件只引用 manifest 已登记 10 个素材 ID 中、已有文件的 7 个：BG_TEST_ROOM_NIGHT、SPR_TEST_A_CASUAL_NEUTRAL、SPR_TEST_A_CASUAL_SMILE、SPR_TEST_B_CASUAL_NEUTRAL、SPR_TEST_B_CASUAL_UNEASY、BGM_TEST_DAILY、SFX_TEST_TAPE。

```yaml
scene_id: SC003
route_id: ROUTE_COMMON
source_script: SC003.yaml
shots:
- shot_id: SC003_SH01
  segment: sc003_intro
  emotional_intent: 闭馆前的安静例行，空场先把“待归还盒挡在过道中间”交代清楚
  events:
  - background: {asset_id: BG_TEST_ROOM_NIGHT, transition: fade}
  - music: {asset_id: BGM_TEST_DAILY, fadein: 1.5}
  - narration: {line_id: SC003_L001}
  - pause: {seconds: 1.0}
- shot_id: SC003_SH02
  segment: sc003_intro
  emotional_intent: 例行整理里的一点日常质感，盒内轻撞的闷响先落地
  events:
  - show_character: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL, position: right, animation: fade_in}
  - narration: {line_id: SC003_L002}
  - narration: {line_id: SC003_L003}
  - sound: {asset_id: SFX_TEST_TAPE}
  - pause: {seconds: 0.6}
- shot_id: SC003_SH03
  segment: sc003_intro
  emotional_intent: 她停在门口、手绕在围巾里，不往里走的那一下迟疑
  events:
  - show_character: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL, position: left, animation: fade_in}
  - narration: {line_id: SC003_L004}
  - pause: {seconds: 0.6}
- shot_id: SC003_SH04
  segment: sc003_intro
  emotional_intent: 不安从“位置不对”开始，她的句子越短，顾虑越具体
  events:
  - dialogue: {line_id: SC003_L005}
  - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_UNEASY}
  - dialogue: {line_id: SC003_L006}
  - dialogue: {line_id: SC003_L007}
  - dialogue: {line_id: SC003_L008}
- shot_id: SC003_SH05
  segment: sc003_intro
  emotional_intent: 她先确认磁带还在，再走进过道；目光移动的过程比问句更紧
  events:
  - dialogue: {line_id: SC003_L009}
  - dialogue: {line_id: SC003_L010}
  - dialogue: {line_id: SC003_L011}
  - position: {character_id: CHR_TEST_B, position: center, animation: move_center}
  - narration: {line_id: SC003_L012}
  - pause: {seconds: 0.5}
  - jump: {target: sc003_conflict}
- shot_id: SC003_SH06
  segment: sc003_conflict
  emotional_intent: 她把猜测说成陈述，语气平；林遥一时接不上话
  events:
  - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL}
  - dialogue: {line_id: SC003_L013}
  - narration: {line_id: SC003_L014}
  - pause: {seconds: 0.8}
  - dialogue: {line_id: SC003_L015}
  - dialogue: {line_id: SC003_L016}
- shot_id: SC003_SH07
  segment: sc003_conflict
  emotional_intent: 旁白先认出自己漏的那一步，承认分两句说，中间留一拍
  events:
  - narration: {line_id: SC003_L017}
  - dialogue: {line_id: SC003_L018}
  - narration: {line_id: SC003_L019}
  - pause: {seconds: 1.0}
  - animation: {character_id: CHR_TEST_A, animation: close_up}
  - dialogue: {line_id: SC003_L020}
- shot_id: SC003_SH08
  segment: sc003_conflict
  emotional_intent: 她用“分不出来”把界线重新划清；抿嘴那一下没收回去
  events:
  - dialogue: {line_id: SC003_L021}
  - dialogue: {line_id: SC003_L022}
  - dialogue: {line_id: SC003_L023}
  - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_UNEASY}
  - narration: {line_id: SC003_L024}
  - pause: {seconds: 0.8}
  - jump: {target: sc003_resolve}
- shot_id: SC003_SH09
  segment: sc003_resolve
  emotional_intent: 先让位、再问，主动权交回她手上
  events:
  - animation: {character_id: CHR_TEST_A, animation: step_back}
  - narration: {line_id: SC003_L025}
  - dialogue: {line_id: SC003_L026}
  - dialogue: {line_id: SC003_L027}
  - dialogue: {line_id: SC003_L028}
- shot_id: SC003_SH10
  segment: sc003_resolve
  emotional_intent: 她把盒子摆正、盒沿对成一条线；规则也在这一来一往中说定
  events:
  - narration: {line_id: SC003_L029}
  - pause: {seconds: 1.2}
  - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL}
  - dialogue: {line_id: SC003_L030}
  - narration: {line_id: SC003_L031}
  - dialogue: {line_id: SC003_L032}
  - dialogue: {line_id: SC003_L033}
  - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
  - dialogue: {line_id: SC003_L034}
- shot_id: SC003_SH11
  segment: sc003_resolve
  emotional_intent: 她只给一个短的眼神就离开；熄灯后盒子还在架上，这一次没有被碰
  events:
  - narration: {line_id: SC003_L035}
  - dialogue: {line_id: SC003_L036}
  - narration: {line_id: SC003_L037}
  - hide_character: {character_id: CHR_TEST_B, transition: fade}
  - pause: {seconds: 1.0}
  - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL}
  - sound: {asset_id: SFX_TEST_TAPE}
  - narration: {line_id: SC003_L038}
  - stop_music: {fadeout: 2.0}
  - transition: {transition: fade}
  - pause: {seconds: 1.0}
```
