# SC003《抽屉里的磁带》原生分镜设计

## 全局约定

- 场景入口 `sc003_intro`；段落链：`sc003_intro` →（jump）`sc003_conflict` →（jump）`sc003_resolve`；`sc003_resolve` 末镜不发 jump，按规则对应 Ren'Py `return`。
- 本场无 `choice`、无任何分支与新增选项，三段按源稿线性推进；对话与旁白逐字取自源稿，不改写、不增删。各条 ｜ 后的文本带「周宁：/林遥：」前缀，仅为设计稿阅读标注；事件本身只带 `line_id`，演出文本与源稿 `text` 逐字一致，不加前缀。
- 画布 1920×1080；立绘 500×760 RGBA、底部锚定，底边贴 1080 下沿，水平中心对齐站位中心；同一角色同一画布，只替换立绘贴图，不改位置。
- 站位：`left`＝画面左三分之一（左侧书架前）；`center`＝画面中央、窗下空地靠过道一侧的地板区域（立绘中心对齐画面水平中心）；`right`＝画面右三分之一（右缘书架前、门侧方向）。`center` 只表示周宁所处的地板区域——待归还盒不入画，盒子落点以旁白为准，不由站位表示。
- 表情：`uneasy`＝不安、手部收紧（`SPR_TEST_B_CASUAL_UNEASY`）；`neutral`＝平稳（`SPR_TEST_*_CASUAL_NEUTRAL`）。林遥全程 `neutral`；周宁自入场至 S20（L029）为 `uneasy`，S21（L030）起换 `neutral` 并保持至离场。
- 演出事件：只用 `capabilities.yaml` 注册的事件与取值——positions `left/center/right`；transitions `fade/dissolve`；animations `enter_left/enter_right/fade_in/fade_out/shake/bounce/move_center/close_up/step_back/slow_zoom`。底部统一对话框＋角色名框，旁白不显示名字，点击继续。
- 动画语义（全局唯一，不得复用为第二种效果）：`enter_right`＝自画面右缘入场；`fade_in`＝立绘淡入；`move_center`＝移到 `center`；`step_back`＝**角色本人在自身站位上向后位移一小步**，不表示机位后撤、不表示道具移动、不改变 `position` 归属；`close_up`＝以该角色为对象的近景推近（镜内有效）；`slow_zoom`＝**画面级**缓慢推近，作用于整幅画面，省略 `character_id`。
- 景别与机位（全景/中景/近景/反打/镜头收窄/整幅缓推）：属人工分镜指引，**不进入事件流**（能力表无 camera 事件）。每镜开头按本镜标注的景别重新构图；相邻镜硬切，镜内 `close_up`/`slow_zoom` 的效果不延续到下一镜。
- 转场：相邻镜默认硬切（不发 `transition` 事件）；仅 S01 背景 `transition=fade` 与 S26 末尾 `transition=fade` 使用 fade。`hide_character` 不带 transition 时为硬隐藏（S25 退场），不属 fade 例外。
- 背景：全程 `BG_TEST_ROOM_NIGHT`（闭馆前、窗外天黑、室内灯亮；靠窗一排灯由旁白交代）。夜版画面：左缘一扇发光格子障子窗，中部为窗（窗下一道白色发光板、窗前为空出的木地板），左中与右中至右缘是通到地面的书架，右前为右侧书架下部与地板——**没有长桌、没有桌上旧设备、没有地面道具**。`BG_TEST_ROOM_DAY` 是唯一含右前长桌与旧设备的素材，本场不切入日景、不使用，也不得借其为画面依据；长桌、待归还盒、磁带、推车、围巾、椅背外套等一律不入画，全部由台词与旁白交代。
- 声音：`BGM_TEST_DAILY` 在 S01 登记一次（`fadein=2.0`），S26 停止（`fadeout=2.0`）；`fadein`/`fadeout` 为音乐参数，不是镜头时长。本场不触发任何 `sound`：`SFX_TEST_TAPE` 是短促机械按键声，与「盒内磁带轻撞的闷响」语义不符且易被听成按下播放，本轮不用；落盒闷响只列入素材需求。
- 连续性：承接 SC002（同一阅览室；关系仅小幅信任；不推定与 SC002 同日或紧接的具体时间）。磁带自始至终属于周宁且留在待归还盒内；本场无人播放、无人取出、无人翻看录音内容，也不暗示是否听过录音、是否补写过标签。
- 分段与镜头编号：`sc003_intro`＝S01–S09；`sc003_conflict`＝S10–S17；`sc003_resolve`＝S18–S26。

## 素材需求（只登记，不进入本轮演出）

1. 待归还盒（含磁带）——三段位置状态：桌上（开场 L001–L002）→ 窗下空地（L003–L028）→ 进门第一排书架架面（L029–L038）；盒为纸盒，磁带卧在盒内。本轮无道具素材，位置与状态全部由旁白承担，盒与磁带不入画。
2. 长桌与桌上旧设备：只出现在 `BG_TEST_ROOM_DAY` 预览中，夜版背景没有长桌。本场不切日景，长桌入画需新增「夜版右前长桌」素材——本轮不登记该素材，也不得借日版背景替代；台词与旁白里的「桌上」「桌子右边」「桌边」「离桌不远」只作叙述存在，不要求入画。
3. 落盒闷响 SFX：纸盒落地、盒内磁带轻撞的一声闷响（低音量、与落地同步）。本轮无此素材，L003 的落盒声只由旁白承担；不使用 `SFX_TEST_TAPE`。
4. 关灯/暗场背景变体（或可注册的灯光关闭 overlay）：同一夜版阅览室、靠窗一排灯关闭后的暗场。本轮无此素材，S26 继续使用灯亮版 `BG_TEST_ROOM_NIGHT`，关灯只由 L038 旁白交代、收暗由末尾 `transition fade` 承担；暗场变体仅登记，不进入本轮演出。
5. 推车与旧书：林遥整理旧书用，需在画面左侧；本轮由旁白承担，不入画。
6. 围巾：周宁入场时手绕围巾、说话间收紧、后段绕好；本轮由旁白承担，不入画。
7. 椅背外套（S25）：旁白「拿起搭在椅背上的外套」所需；本轮由旁白承担，不入画。
8. 阅览室门与进门第一排书架：沿用 `BG_TEST_ROOM_NIGHT` 既有画面提示（左右书架、右缘书架下部与地板），不新增素材；门的具体形制不入画，只在旁白中成立。

本轮实际引用素材（5 个）：`BG_TEST_ROOM_NIGHT`、`SPR_TEST_A_CASUAL_NEUTRAL`、`SPR_TEST_B_CASUAL_UNEASY`、`SPR_TEST_B_CASUAL_NEUTRAL`、`BGM_TEST_DAILY`。不使用：`BG_TEST_ROOM_DAY`、`SPR_TEST_A_CASUAL_SMILE`、`SPR_TEST_B_CASUAL_SMILE`、`SFX_TEST_TAPE`、`SFX_TEST_RAIN`（场景为夜、源稿无笑容依据、按键声语义不符、录音内容不得被暗示）。

---

## 镜头 S01

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L001、SC003_L002
- 舞台状态：背景 `BG_TEST_ROOM_NIGHT`；林遥 `left` / `neutral` 淡入；周宁未入场。
- 机位与调度：全景（构图指引）：窗在画面中部，左右为书架，右前为右侧书架下部与地板，过道位于地板中央；长桌、待归还盒、推车均不入画，位置只由旁白交代。
- 事件序列：
  1. `background asset_id=BG_TEST_ROOM_NIGHT transition=fade`
  2. `music asset_id=BGM_TEST_DAILY fadein=2.0`
  3. `show_character character_id=CHR_TEST_A asset_id=SPR_TEST_A_CASUAL_NEUTRAL position=left animation=fade_in`
  4. `narration line_id=SC003_L001`｜闭馆前的阅览室只剩靠窗一排灯亮着。我把推车上的旧书按编号排好，回头看时，桌上那只待归还盒正挡在过道中间。
  5. `narration line_id=SC003_L002`｜这间阅览室不大，闭馆前得把推车推回门边，过道要留给最后一批还书的人。
- 镜末：同场景硬切 S02；周宁仍未上场。

## 镜头 S02

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L003
- 舞台状态：背景同前；林遥 `left` / `neutral`；周宁未入场。
- 机位与调度：中景，画面中部保留窗下空地与过道；无道具立绘，落地与闷响只由旁白承担。
- 事件序列：
  1. `animation character_id=CHR_TEST_A animation=step_back`
  2. `narration line_id=SC003_L003`｜我把它挪到窗下的空地上。盒子落地时里面轻轻撞了一声，闷闷的。磁带还躺在盒子原来的位置上。
- 说明：`step_back` 仅表示她挪完盒子后本人向后退开半步，仍计 `left`；不触发 `sound`；盒子、磁带、落地与闷响全部由旁白承担。

## 镜头 S03

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L004
- 舞台状态：背景同前；林遥 `left` / `neutral`；周宁 `right` / `uneasy` 入画。
- 机位与调度：全景，门口在画面右缘；周宁自右缘进画后停在右三分之一处，不再向内。
- 事件序列：
  1. `show_character character_id=CHR_TEST_B asset_id=SPR_TEST_B_CASUAL_UNEASY position=right animation=enter_right`
  2. `pause seconds=0.5`
  3. `narration line_id=SC003_L004`｜门口站着周宁。她的手还绕在围巾里，没有往里走。
- 镜末：周宁保持 `right` / `uneasy`，硬切 S04。

## 镜头 S04

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L005、SC003_L006
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` / `uneasy`。
- 机位与调度：双人中景，周宁在右、林遥在后景左；固定机位，让她把看到的事实一条条说完。台词里的桌上与桌右位置只在台词中成立，画面不出现长桌与盒。
- 事件序列：
  1. `dialogue line_id=SC003_L005`｜周宁：盒子原来在桌上。
  2. `dialogue line_id=SC003_L006`｜周宁：我上次走的时候，它在桌子右边。

## 镜头 S05

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L007、SC003_L008
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` / `uneasy`。
- 机位与调度：反打，林遥近中景在左，周宁留在右后景；林遥直接承认挪动，不加多余动作。
- 事件序列：
  1. `dialogue line_id=SC003_L007`｜林遥：是我挪的。
  2. `dialogue line_id=SC003_L008`｜林遥：搬书的时候它挡在过道中间，推车推不过去。

## 镜头 S06

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L009
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` / `uneasy`。
- 机位与调度：周宁近景在右，镜头收窄到她的问题；林遥留在左后景。
- 事件序列：
  1. `dialogue line_id=SC003_L009`｜周宁：磁带还在里面吗？

## 镜头 S07

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L010
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` / `uneasy`。
- 机位与调度：反打林遥近中景，答话时不加多余动作。
- 事件序列：
  1. `dialogue line_id=SC003_L010`｜林遥：在。我只挪了盒子，里面的东西没碰。

## 镜头 S08

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L011
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` / `uneasy`。
- 机位与调度：周宁近景在右，说出她进门先看桌子的理由；桌上空着只在台词中成立，画面无桌无盒。
- 事件序列：
  1. `dialogue line_id=SC003_L011`｜周宁：我进门先看桌子。桌上是空的。

## 镜头 S09

- 段落：`sc003_intro`
- 覆盖 line_id：SC003_L012
- 舞台状态：林遥 `left` / `neutral`；周宁 `right` → `center` / `uneasy`（本镜内移动）。
- 机位与调度：全景接住她的移动；周宁从右缘向画面中央走两步，停在窗下空地靠过道一侧（记为 `center`；盒子落点以旁白为准、不入画）；目光的两次落点由旁白承担。
- 事件序列：
  1. `position character_id=CHR_TEST_B position=center animation=move_center`
  2. `pause seconds=0.4`
  3. `narration line_id=SC003_L012`｜她往前走了两步，目光从我手上移到窗下，又落回我脸上。围巾在她手里收紧了一点。
  4. `jump target=sc003_conflict`
- 镜末：进入 `sc003_conflict`；周宁保持 `center` / `uneasy`，林遥保持 `left` / `neutral`。

## 镜头 S10

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L013
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：双人中景，周宁在中央正对林遥；她第一次把猜疑说出口，机位不动。
- 事件序列：
  1. `dialogue line_id=SC003_L013`｜周宁：我以为你把磁带当阅览室的东西用了。

## 镜头 S11

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L014
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：固定近中景对着林遥，画面留出周宁等待的空间；她不接话的这段时间用 `pause` 留白。
- 事件序列：
  1. `narration line_id=SC003_L014`｜我一时没接上话。
  2. `pause seconds=0.8`

## 镜头 S12

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L015
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：林遥近景在左，两个字单独成镜，语气短。
- 事件序列：
  1. `dialogue line_id=SC003_L015`｜林遥：用它？

## 镜头 S13

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L016
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：反打周宁近景，把她的理由说完，不加动作。
- 事件序列：
  1. `dialogue line_id=SC003_L016`｜周宁：我以为这里的东西，谁整理谁就能拿去用。我的也一样。

## 镜头 S14

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L017
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：双人中景，固定；旁白落在林遥的视角，周宁保持不动，用 `pause` 让这句话沉一下。
- 事件序列：
  1. `narration line_id=SC003_L017`｜她讲得很平，一句一句都落在具体的地方。我听完，才意识到自己漏了哪一步。
  2. `pause seconds=0.5`

## 镜头 S15

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L018、SC003_L019、SC003_L020
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：推近林遥（`close_up`），把承认的部分放在近景里说完；中段停顿单独留白；本镜不做收尾动画，`close_up` 只在本镜有效。
- 事件序列：
  1. `animation character_id=CHR_TEST_A animation=close_up`
  2. `dialogue line_id=SC003_L018`｜林遥：我动盒子之前，该先跟你说一声。这件事我忘了说。
  3. `narration line_id=SC003_L019`｜话到这儿我停了一下，想把剩下的解释放后面，先让她听见我承认的那部分。
  4. `pause seconds=1.0`
  5. `dialogue line_id=SC003_L020`｜林遥：我把它当成桌上的一个盒子，忘了它是你的。
- 镜末：无 `step_back`；硬切 S16，S16 的双人同框即回到原构图（`close_up` 不延续）。

## 镜头 S16

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L021、SC003_L022
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：双人同框，不切碎；她说完，林遥立刻接住。
- 事件序列：
  1. `dialogue line_id=SC003_L021`｜周宁：它一直在盒子里。
  2. `dialogue line_id=SC003_L022`｜林遥：我知道。我只是不想让它挡着推车。

## 镜头 S17

- 段落：`sc003_conflict`
- 覆盖 line_id：SC003_L023、SC003_L024
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：周宁近景在中央；抿嘴的动作由旁白承担，说完即转段。
- 事件序列：
  1. `dialogue line_id=SC003_L023`｜周宁：你说只是挡了推车。跟我以为的，我分不出来。
  2. `narration line_id=SC003_L024`｜她抿了一下嘴，像是觉得这话太直，却没有收回去。
  3. `jump target=sc003_resolve`
- 镜末：进入 `sc003_resolve`；周宁保持 `center` / `uneasy`，林遥保持 `left` / `neutral`。

## 镜头 S18

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L025
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：中景；桌上、桌边、盒子与推车均不入画，「空出桌边」与「盒子还在窗下」只由旁白承担。`step_back` 仅表示林遥本人随推车向后退半步，仍留在 `left`。
- 事件序列：
  1. `animation character_id=CHR_TEST_A animation=step_back`
  2. `narration line_id=SC003_L025`｜我把推车往后挪了半步，空出桌边那块位置。盒子还在窗下，桌上空着，怎么放由她定。

## 镜头 S19

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L026、SC003_L027、SC003_L028
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：双人同框，固定机位；一问一拒一交权在同一个构图里完成，不切碎。
- 事件序列：
  1. `dialogue line_id=SC003_L026`｜林遥：要我放回桌上吗？
  2. `dialogue line_id=SC003_L027`｜周宁：不用。别放桌上，那儿人来人往。
  3. `dialogue line_id=SC003_L028`｜林遥：你说放哪儿，我照你说的放。

## 镜头 S20

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L029
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `uneasy`。
- 机位与调度：中景，画面中央给周宁的动作留空间；她在 `center` 内靠近盒子所在位置（盒不入画）低身蹲下，绕围巾、端起盒子由旁白与 `pause` 承担，不新增未注册动作。
- 事件序列：
  1. `narration line_id=SC003_L029`｜她没有立刻回答。她把围巾绕好，蹲下去，双手把盒子端起来。
  2. `pause seconds=0.8`

## 镜头 S21

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L030
- 舞台状态：林遥 `left` / `neutral`；周宁 `center`，本镜内表情换为 `neutral`。
- 机位与调度：周宁近景在中央；她已经做出决定，语气回到平稳。本镜**开始时**即换 `neutral`，L030 在 `neutral` 下说出（不再表述为「随台词换表情」）。
- 事件序列：
  1. `expression character_id=CHR_TEST_B asset_id=SPR_TEST_B_CASUAL_NEUTRAL`
  2. `dialogue line_id=SC003_L030`｜周宁：放架上。进门这一排，一眼看得见。

## 镜头 S22

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L031
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `neutral`。
- 机位与调度：全景偏中，右侧书架下部与地板入画作为落点；「架子离桌不远」由旁白成立，画面无桌无盒；她把盒子放上架、对齐边线、直起身，全程由旁白承担。
- 事件序列：
  1. `narration line_id=SC003_L031`｜架子离桌不远，比窗下显眼。她把盒子摆正，盒沿和架子的边对成一条线，才直起身。
  2. `pause seconds=0.5`

## 镜头 S23

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L032、SC003_L033、SC003_L034
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `neutral`。
- 机位与调度：双人同框，固定机位；两人的约定一口气说完，不切碎，让回应接得紧。
- 事件序列：
  1. `dialogue line_id=SC003_L032`｜林遥：下次我要动你的东西，先问一句。
  2. `dialogue line_id=SC003_L033`｜周宁：嗯。
  3. `dialogue line_id=SC003_L034`｜林遥：要是你先看见我动了，也直接说，别自己猜。

## 镜头 S24

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L035、SC003_L036
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `neutral`。
- 机位与调度：周宁近景在中央；那一眼比刚才短，用 `pause` 停一下再接回答。
- 事件序列：
  1. `narration line_id=SC003_L035`｜她看了我一眼，那一眼比刚才短。
  2. `pause seconds=0.3`
  3. `dialogue line_id=SC003_L036`｜周宁：我会说。

## 镜头 S25

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L037
- 舞台状态：林遥 `left` / `neutral`；周宁 `center` / `neutral`，本镜离场。
- 机位与调度：全景，画面右缘为门侧方向（门不入画、不新增素材）。周宁自 `center` 离场：走向门口、拿起椅背上的外套、回头看架上盒子、推门，全部由旁白交代；能力表无向右位移动画，故不设 `position` 瞬移，镜末以不带 transition 的 `hide_character` 硬隐藏表示她已出门。
- 事件序列：
  1. `narration line_id=SC003_L037`｜她说完往门口走，拿起搭在椅背上的外套，又回头看了一眼架上的盒子，才推门出去。
  2. `hide_character character_id=CHR_TEST_B`
- 镜末：周宁离场，画面只剩林遥与书架。

## 镜头 S26

- 段落：`sc003_resolve`
- 覆盖 line_id：SC003_L038
- 舞台状态：林遥 `left` / `neutral`；周宁已退场；背景 `BG_TEST_ROOM_NIGHT`（夜、室内灯亮版；关灯仅由 L038 旁白交代，暗场变体见素材需求）。
- 机位与调度：画面级缓推整间空房（`slow_zoom`，省略 `character_id`），收在空下来的房间；关灯后的暗与架上盒子由旁白承担，最后整屏淡出。
- 事件序列：
  1. `animation animation=slow_zoom`
  2. `narration line_id=SC003_L038`｜我关了靠窗那排灯。架上那个盒子在暗下来的房间里还看得清。这一回我没有再动它。
  3. `stop_music fadeout=2.0`
  4. `transition transition=fade`
  5. 段末无 jump：按规则对应 Ren'Py `return`（结束本场，返回上层标签）。
