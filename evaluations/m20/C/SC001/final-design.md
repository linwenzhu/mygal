# 故事板：SC001《闭馆前》

## 总览

- **基调**：闭馆前的阅览室，两个初次见面的人围绕一盒磁带的克制试探；紧张止于各自让一步，收在温和的告别。
- **角色**：林遥（CHR_TEST_A，偶尔来整理阅览室，先动手再问对方）；周宁（CHR_TEST_B，来还借阅物，句子短，护着自己的物件）。
- **场景**：BG_TEST_ROOM_DAY（窗外还亮着）；BG_TEST_ROOM_NIGHT（结尾窗外已黑）。
- **核心演出点**：① 周宁按住盒盖说“那盒是我的”，林遥把手收回来；② 十秒录音里的雨声与窗外无水的对照；③ 补好标签（或交还）之后的姓名交换与关灯收束。
- **画面规格**：1920×1080；立绘 500×760、底部锚点；左右双人站位；基础 UI 与 ATL 语义全篇统一。

---

## 镜头 1｜闭馆前的整理

- **剧情**：闭馆前的阅览室，林遥把录音机旁的磁带分进盒子；窗外还亮着，最后一盒的标签被水晕过，看不清。
- **情绪意图**：安静的日常整理，带一点“看不清”的悬置。
- **场景**：BG_TEST_ROOM_DAY（日间阅览室，窗外有光）
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral，便服，底部锚点
  - 周宁（CHR_TEST_B）：未出场
- **对话 / 旁白**：
  > 旁白：“我正把录音机旁的磁带分进盒子。窗外还亮着，最后一盒的标签被水晕过，看不清字。”
- **视觉效果**：
  - 主要：自黑场 fade 淡入，确立午后室内光
  - 次要：林遥 fade_in 入场；基础立绘呼吸（项目统一基线 ATL，非分镜事件）
- **音效 / 音乐**：
  - BGM：BGM_TEST_DAILY 起播，fadein 1.0s（全篇仅此一次触发）
  - SFX：无
  - 语音：无
- **转场进入**：fade（自黑场）
- **玩家交互**：类型：click（点击推进）
- **预估时长**：~11 秒

---

## 镜头 2｜那盒是我的

- **剧情**：周宁忽然开口，按住待处理盒的盖子，先声明这盒磁带是她的。
- **情绪意图**：打断与防备；她先护住属于自己的东西。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，uneasy，便服，底部锚点
- **对话 / 旁白**：
  > 周宁：“等一下。那盒是我的。”
- **视觉效果**：
  - 主要：周宁 enter_right 自右侧滑入，停在 right
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变（BGM_TEST_DAILY 延续）
  - SFX：无
  - 语音：无
- **转场进入**：None（硬切）
- **玩家交互**：类型：click
- **预估时长**：~4 秒

---

## 镜头 3｜推回的磁带

- **剧情**：林遥收回已经悬在盒口的手，把磁带推到她面前；两人用短句确认“里面有东西”。
- **情绪意图**：克制地各退一步，歉意与防线都压在短句里。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，uneasy
- **对话 / 旁白**：
  > 旁白：“她按住待处理盒的盖子，另一只手攥着借阅袋。我收回已经悬在盒口的手，把磁带推到她面前。”
  > 林遥：“抱歉，我以为是空带。还没放进去。”
  > 周宁：“里面有东西。”
  > 林遥：“嗯，是我收得太快了。”
- **视觉效果**：
  - 主要：无（表演压在立绘表情与停顿上）
  - 次要：旁白之后 pause 0.8s，留出推回磁带的动作
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（旁白后 pause 0.8 秒）
- **预估时长**：~17 秒

---

## 镜头 4｜她松开盒盖

- **剧情**：周宁松开盒盖，说明磁带混在借阅袋里，自己是来还东西的。
- **情绪意图**：紧张缓下来，话头转向具体事实。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，neutral（镜内 uneasy→neutral）
- **对话 / 旁白**：
  > 旁白：“她松开盒盖，手指停在磁带边上。我把待处理盒挪到脚边。”
  > 周宁：“我是来还借的东西。这个混在袋子里了。”
- **视觉效果**：
  - 主要：周宁表情 uneasy→neutral（松开盒盖时切换）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~9 秒

---

## 镜头 5｜要不要听一下

- **剧情**：林遥顺势提议在这里试听，话说完却把伸向录音机的手收了回来。
- **情绪意图**：主动给出一个不勉强的选择，随即退半步。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile（镜内 neutral→smile）
  - 周宁（CHR_TEST_B）：right，neutral
- **对话 / 旁白**：
  > 林遥：“那你收好。要不要在这里听一下？机器还能用。”
  > 旁白：“话说完，我才把伸向录音机的手收回来。”
- **视觉效果**：
  - 主要：林遥微笑（提议时的温度）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~9 秒

---

## 镜头 6｜不听也行

- **剧情**：林遥补一句“不听也行”，不再催她；周宁看窗、摸标签边角，林遥解开缠住的耳机线。
- **情绪意图**：把选择权交还之后，一段不催促的静默。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral（镜内 smile→neutral）
  - 周宁（CHR_TEST_B）：right，neutral
- **对话 / 旁白**：
  > 林遥：“不听也行。”
  > 旁白：“她看了看窗户，又低头摸了一下标签的边角。我没有催她，接着把缠住的耳机线解开。”
- **视觉效果**：
  - 主要：无（以静默承担张力）
  - 次要：镜末 pause 1.5s
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（末尾 pause 1.5 秒）
- **预估时长**：~11 秒

---

## 镜头 7｜十秒

- **剧情**：周宁只肯让出十秒，并强调只听这么多；是否留下听，交给玩家决定。
- **情绪意图**：有限度的让步，和一个需要回应的空隙。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，uneasy（镜内 neutral→uneasy），close_up 推近
- **对话 / 旁白**：
  > 周宁：“可以留下听十秒。”
  > 林遥：“十秒？”
  > 周宁：“嗯。只听这么多。”
- **视觉效果**：
  - 主要：周宁 close_up 短促推近（让步的分量）
  - 次要：pause 1.0s 之后弹出选项
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：
  - 类型：menu（分支选择）
  - 选项：
    - “留下来，听完这十秒。” → 跳转到 label sc001_stay（option_id：SC001_L016_1）
    - “先把磁带交还给她。” → 跳转到 label sc001_return（option_id：SC001_L016_2）
- **预估时长**：等待玩家

---

## 镜头 8｜你来按

- **剧情**：进入 stay 支路：林遥把播放交给她，周宁装带、林遥拔耳机、拧低音量。
- **情绪意图**：共同的十秒即将开始，所有动作都放轻。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile（镜内 neutral→smile）
  - 周宁（CHR_TEST_B）：right，neutral（镜内 uneasy→neutral，close_up→step_back 复位）
- **对话 / 旁白**：
  > 林遥：“好，你来按。”
  > 旁白：“她把磁带装进去。我拔下耳机插头，将音量拧低，等她按下播放键。”
- **视觉效果**：
  - 主要：周宁 step_back 复位到基准缩放
  - 次要：林遥微笑
- **音效 / 音乐**：
  - BGM：不变
  - SFX：SFX_TEST_TAPE（装带与按键，短促机械声）
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~8 秒

---

## 镜头 9｜录音里的雨

- **剧情**：磁带先出沙沙声，接着是细密的雨；林遥抬眼看窗外，玻璃上没有水。
- **情绪意图**：录音里的雨与窗外的干燥形成落差，谁都没有点破。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral（镜内 smile→neutral）
  - 周宁（CHR_TEST_B）：right，neutral，镜内 close_up 推近
- **对话 / 旁白**：
  > 旁白：“先是一阵沙沙声，接着有细密的雨声，忽轻忽重。我抬眼看向窗外，玻璃上没有水。”
  > 林遥：“是雨啊。”
  > 周宁：“嗯。我录的。”
- **视觉效果**：
  - 主要：周宁在“我录的”之前 close_up 推近
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：SFX_TEST_RAIN（作为录音内容，仅此一次）
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~12 秒

---

## 镜头 10｜十秒到了

- **剧情**：林遥想问录音的出处，却看她手停在停止键旁，把话咽回去；十秒到，她按停，屋里只剩钟声。
- **情绪意图**：把好奇压下去陪她听完；停下之后房间更静。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，neutral（close_up→step_back 复位）
- **对话 / 旁白**：
  > 旁白：“我本来想问在哪里录的，她的手却一直停在停止键旁。我把话咽了回去，听着那阵雨。”
  > 旁白：“十秒到了，她按停机器。阅览室里重新只剩钟声。”
- **视觉效果**：
  - 主要：周宁 step_back 复位
  - 次要：两句旁白之间 pause 2.0s，留出听雨的时间
- **音效 / 音乐**：
  - BGM：不变
  - SFX：SFX_TEST_TAPE（按停，短促机械声）
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（两句旁白之间 pause 2.0 秒）
- **预估时长**：~14 秒

---

## 镜头 11｜还给你

- **剧情**：林遥取出磁带，放到她摊开的手上；周宁道谢。
- **情绪意图**：交还的动作很轻，信任只推进一小格。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，smile（镜内 neutral→smile）
- **对话 / 旁白**：
  > 林遥：“给你。”
  > 旁白：“我取出磁带，递到她摊开的手上。她接稳了，我才松手。”
  > 周宁：“谢谢。”
- **视觉效果**：
  - 主要：周宁微笑（接过时放下戒备）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~9 秒

---

## 镜头 12｜本来就是你的

- **剧情**：林遥把这件事轻轻放下，stay 支路结束，合流到共同结尾。
- **情绪意图**：一句“本来就是你的”，把归还说到底。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile（镜内 neutral→smile）
  - 周宁（CHR_TEST_B）：right，smile
- **对话 / 旁白**：
  > 林遥：“不用谢。本来就是你的。”
- **视觉效果**：
  - 主要：林遥微笑
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click；镜末 jump sc001_end（支路合流）
- **预估时长**：~4 秒

---

## 镜头 13｜先收好吧

- **剧情**：进入 return 支路：林遥拔掉耳机、收起线，把磁带交给她，提议今天不急着听。
- **情绪意图**：不急着处理，先把东西安稳收好。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，neutral（镜内 uneasy→neutral，close_up→step_back 复位）
- **对话 / 旁白**：
  > 旁白：“我拔掉耳机，把线收到一边，拿起桌上的磁带交给她。”
  > 林遥：“先收好吧。今天不急着听。”
- **视觉效果**：
  - 主要：周宁 step_back 复位
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无（机器全程不响）
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~10 秒

---

## 镜头 14｜有笔吗

- **剧情**：周宁接过去，拇指盖住模糊标签又慢慢移开，向林遥要笔，并说要补清楚。
- **情绪意图**：她介意那处看不清的地方，决定自己补上。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，uneasy（镜内 neutral→uneasy）
- **对话 / 旁白**：
  > 旁白：“她接过去，拇指盖住那块模糊的标签，又慢慢移开。”
  > 周宁：“有笔吗？”
  > 旁白：“我从登记本旁拿起笔，递给她。”
  > 周宁：“我把这里补清楚。”
- **视觉效果**：
  - 主要：周宁 uneasy（面对模糊标签的顾虑）
  - 次要：第一句旁白之后 pause 1.0s
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click（第一句旁白后 pause 1.0 秒）
- **预估时长**：~14 秒

---

## 镜头 15｜挪出地方

- **剧情**：林遥把桌上东西挪开，给她腾出地方；她低头补字，林遥转身收录音机的电线。
- **情绪意图**：两个人各自安静做事，距离放低。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，uneasy
- **对话 / 旁白**：
  > 林遥：“桌上这些，我挪一下。”
  > 旁白：“我给她空出一块地方。她把磁带平放在桌面，低头补字，我转身收起录音机的电线。”
- **视觉效果**：
  - 主要：无（动作由旁白承担）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~10 秒

---

## 镜头 16｜这回能认出来了

- **剧情**：笔尖停下后她等了一会儿才拿起磁带，说这回能认出来了。
- **情绪意图**：标签补好带来的释然。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral
  - 周宁（CHR_TEST_B）：right，smile（镜内 uneasy→smile），镜内 close_up 推近
- **对话 / 旁白**：
  > 旁白：“笔尖停下后，她等了一会儿，才拿起磁带。”
  > 周宁：“这回能认出来了。”
- **视觉效果**：
  - 主要：周宁 smile + close_up 推近（释然）
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~7 秒

---

## 镜头 17｜下次我也先问

- **剧情**：林遥认下自己刚才的急，说下次也先问；周宁收好笔，机器始终没有响过。
- **情绪意图**：一次小心的相互信任，落在“下次”上。
- **场景**：BG_TEST_ROOM_DAY
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile（镜内 neutral→smile）
  - 周宁（CHR_TEST_B）：right，smile（close_up→step_back 复位）
- **对话 / 旁白**：
  > 林遥：“下次我也先问。”
  > 旁白：“她盖好笔帽，把笔放回登记本旁。机器始终没有响过。”
- **视觉效果**：
  - 主要：周宁 step_back 复位、林遥微笑
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无（机器全程不响）
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click；镜末 jump sc001_end（支路合流）
- **预估时长**：~8 秒

---

## 镜头 18｜窗外黑了

- **剧情**：两支路合流：窗外已经黑了，玻璃上映出亮着灯的阅览室；磁带已回到她手里，林遥检查桌角，等她提好借阅袋。
- **情绪意图**：一天收尾，房间从日光过渡到夜灯。
- **场景**：BG_TEST_ROOM_NIGHT（夜间阅览室，窗外已黑）
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，neutral（表情统一回基准）
  - 周宁（CHR_TEST_B）：right，neutral（表情统一回基准）
- **对话 / 旁白**：
  > 旁白：“磁带已经回到她手里，窗外也黑了，玻璃上映出亮着灯的阅览室，我低头检查桌角有没有落下的东西，等她把借阅袋提好，才抱起整理完的盒子。”
- **视觉效果**：
  - 主要：背景 BG_TEST_ROOM_DAY→BG_TEST_ROOM_NIGHT，dissolve 交叉溶解
  - 次要：两名角色随换景重新显示、表情统一回 neutral；之后 pause 1.5s 看一圈桌面
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：dissolve（日景→夜景）
- **玩家交互**：类型：click（末尾 pause 1.5 秒）
- **预估时长**：~11 秒

---

## 镜头 19｜名字

- **剧情**：林遥自报名字，周宁也说出自己的名字。
- **情绪意图**：把陌生人变成以后可以打招呼的人。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile（镜内 neutral→smile）
  - 周宁（CHR_TEST_B）：right，neutral
- **对话 / 旁白**：
  > 林遥：“我叫林遥。偶尔来这里帮忙。”
  > 周宁：“周宁。”
- **视觉效果**：
  - 主要：林遥微笑
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~8 秒

---

## 镜头 20｜下次见

- **剧情**：林遥提议下次碰见再打招呼，周宁答应，露出一点笑意。
- **情绪意图**：告别前的松快，信任在这里落定。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left，smile
  - 周宁（CHR_TEST_B）：right，smile（镜内 neutral→smile）
- **对话 / 旁白**：
  > 林遥：“下次碰见，再打个招呼？”
  > 周宁：“好。下次见。”
- **视觉效果**：
  - 主要：周宁微笑
  - 次要：无
- **音效 / 音乐**：
  - BGM：不变
  - SFX：无
  - 语音：无
- **转场进入**：None
- **玩家交互**：类型：click
- **预估时长**：~7 秒

---

## 镜头 21｜关灯

- **剧情**：林遥抱着盒子走到门边，腾手去够开关又停下等她；她说好了；她先跨门槛、回身扶门，林遥关灯，从她留出的空隙走过去。
- **情绪意图**：把灯关掉之前，先让另一个人通过。
- **场景**：BG_TEST_ROOM_NIGHT
- **角色状态**：
  - 林遥（CHR_TEST_A）：left→center（move_center 缓动到中央）；L047 之后 hide_character（fade 淡出）离场
  - 周宁（CHR_TEST_B）：right，smile；L047 之后先 hide_character（fade 淡出）离场
- **对话 / 旁白**：
  > 旁白：“我抱着盒子走到门边，腾出一只手去够开关，又停下来等她。”
  > 周宁：“我好了。”
  > 旁白：“她跨过门槛，回身扶住门。我关掉灯，抱着盒子从她留出的空隙里走过去。”
- **视觉效果**：
  - 主要：林遥 move_center 走向门边（left→center）
  - 次要：L047 之后周宁、林遥先后 fade 淡出（hide_character），以空舞台承接“跨门槛、走出去”的旁白动作；随后关灯以 fade 全屏淡出黑场收束
- **音效 / 音乐**：
  - BGM：停止（stop_music，fadeout 2.0s）
  - SFX：无
  - 语音：无
- **转场进入**：None
- **转场退出**：fade（全屏淡出至黑）
- **玩家交互**：类型：click；L047 之后依次淡出两名角色，末尾 pause 1.0 秒
- **预估时长**：~15 秒

---

## 实施备注

### 舞台与统一语义

- 画布 1920×1080；立绘统一 500×760、底部锚点；同一角色同一画布。
- 站位只用 left / center / right；日常双人对话保持 left+right，不做无意义走位。
- 基础 UI 与 ATL 语义全篇统一：立绘默认带轻微呼吸（项目统一基线 ATL，不在 YAML 事件内）；对话逐字显示；点击推进。
- 动画语义：`fade_in` / `enter_right` 为入场；`close_up` 为该角色短促推近（约 0.4–0.6s 的强调），`step_back` 为回到基准缩放的复位；`move_center` 为从当前站位缓动到 center 的位置变化。三组 `close_up` 分别在镜头 7、9、16 使用，均在其后镜头以 `step_back` 复位，不改变站位。

### 素材使用

- 背景：BG_TEST_ROOM_DAY（镜头 1–17）、BG_TEST_ROOM_NIGHT（镜头 18–21）。
- 立绘：林遥 SPR_TEST_A_CASUAL_NEUTRAL / SPR_TEST_A_CASUAL_SMILE；周宁 SPR_TEST_B_CASUAL_NEUTRAL / SPR_TEST_B_CASUAL_UNEASY / SPR_TEST_B_CASUAL_SMILE。
- 音频：BGM_TEST_DAILY（镜头 1 起播一次，镜头 21 淡出停止）；SFX_TEST_TAPE（镜头 8 装带/播放、镜头 10 按停）；SFX_TEST_RAIN（镜头 9 作录音内容）。
- 全部素材取自登记清单，共 10 个 ID；本轮不新增素材、许可证或分镜事件级演出能力（立绘呼吸属项目统一基线 ATL）。

### 分支与共同结尾

- 选项在镜头 7：SC001_L016 两个选项分别跳转 sc001_stay / sc001_return，互斥；两支路各自末镜（镜头 12、17）jump sc001_end 合流，共同结尾从镜头 18 开始。
- 共同结尾只演“磁带已回到她手里、窗外已黑、交换名字、关灯让行”，统一使用夜景与 neutral 基准表情；不出现标签特写、补字动作回放、录音机状态或任何路线专属物件状态，避免暗示她是否听过录音、是否补写过标签。
- 两支路的差异全部留在镜头 8–12 / 13–17 内；镜头 18 起重新确立背景与表情，保证两路读进来一致。

### 缺失素材需求（本轮不进入演出）

- 需求 ID：CG_TAPE_LABEL_CLOSEUP。规格：1920×1080 单幅 CG；场景/角色：阅览室桌面、周宁的手与周宁的磁带；情绪：犹豫、珍惜；优先级：中；参考：BG_TEST_ROOM_DAY 的桌面与灯光（日景阅览室）。用于替代旁白承担“标签被水晕过/拇指盖住标签”的动作特写；本轮以旁白与立绘表情演出，不引用该素材。
- 需求 ID：CG_RECORDER_DESK。规格：1920×1080；场景/角色：无角色，录音机、耳机线与登记本局部；情绪：安静的日常；优先级：低；参考：BG_TEST_ROOM_DAY 的桌面。用于支路中录音机的具体操作特写；本轮不进入演出。
- 需求 ID：BG_ROOM_DOORWAY。规格：1920×1080；场景/角色：阅览室门口与开关；情绪：告别、让行；优先级：低；参考：BG_TEST_ROOM_NIGHT 的室内灯。用于结尾关灯镜头的门口空间；本轮以背景定格、立绘淡出与 fade 收束代替，不进入演出。

### 播放系统连续性（快进 / 自动 / 读档 / 回滚）

- 每个 line_id 对应一条独立 dialogue / narration 事件，无跨镜累积隐藏状态；镜头内 pause 均不超过 2.0s，快进与自动播放可完整走完。
- 表情与站位变化均由显式事件触发；从选项前后、支路任意位置回滚，都能按本镜事件序列重建背景、显隐、表情与缩放复位，不依赖未记录的中间状态。
- 关灯黑场以镜头 21 末尾的 fade 一次性完成，之后接 return；BGM 在 transition（fade）之后发出 stop_music（fadeout 2.0s），其后的 pause 1.0s 覆盖淡出前半段，剩余约 1.0s 尾音跨过 return 完成：读档停在结尾黑场时淡出已发出，无新的循环音源或悬空语音。
- BGM 全篇只触发一次；两支路都不存在“第二首音乐”或未停止的循环音效。

### 建议 .rpy 结构

- 单文件 `SC001.rpy`：`label sc001_intro` → 镜头 1–7 事件；`menu` 两选项 `jump sc001_stay` / `jump sc001_return`。
- `label sc001_stay`（镜头 8–12）末 `jump sc001_end`；`label sc001_return`（镜头 13–17）末 `jump sc001_end`。
- `label sc001_end`（镜头 18–21）按事件收尾，最后依次 `hide` 周宁与林遥（fade）、`with fade`、`stop music fadeout 2.0`、`pause 1.0`、`return`（与 YAML 事件顺序 hide_character → transition → stop_music → pause 一致）。
- 场景与立绘在文件顶部按素材 ID 定义，确保与已登记素材一一对应。

### Ren'Py 映射提示

- background → `scene <bg>`（首镜 `with fade`，换夜景 `with dissolve`）；换景后按镜头 18 重新 `show` 两名角色。
- show_character / expression → `show <角色> <表情> at <站位>`；hide_character → `hide <角色> with fade`；animation 事件 → 对应 ATL transform（`enter_right` / `fade_in` / `close_up` / `step_back` / `move_center`）。
- dialogue / narration → 角色对白与旁白行；pause → `renpy.pause(<秒>)`；sound → `play sound`；music → `play music ... fadein 1.0`；stop_music → `stop music fadeout 2.0`。
- choice → `menu`（选项文本、顺序、目标与源稿一致）；jump → `jump`；结尾 transition → `with fade`。效果可行性以 `.agents/skills/renpy-storyboard/references/renpy-mapping.md` 为准。

---

## 项目执行数据（YAML）

```yaml
scene_id: SC001
route_id: ROUTE_COMMON
source_script: .local/m20/inputs/source/SC001.yaml
shots:
  - shot_id: SC001_SH01
    segment: sc001_intro
    emotional_intent: "闭馆前的日常整理，窗外余光里带着一点看不清的悬置。"
    events:
      - background: {asset_id: BG_TEST_ROOM_DAY, transition: fade}
      - show_character: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL, position: left, animation: fade_in}
      - music: {asset_id: BGM_TEST_DAILY, fadein: 1.0}
      - narration: {line_id: SC001_L001}
  - shot_id: SC001_SH02
    segment: sc001_intro
    emotional_intent: "打断与防备；她先护住属于自己的东西。"
    events:
      - show_character: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_UNEASY, position: right, animation: enter_right}
      - dialogue: {line_id: SC001_L002}
  - shot_id: SC001_SH03
    segment: sc001_intro
    emotional_intent: "克制地各退一步，歉意与防线都压在短句里。"
    events:
      - narration: {line_id: SC001_L003}
      - pause: {seconds: 0.8}
      - dialogue: {line_id: SC001_L004}
      - dialogue: {line_id: SC001_L005}
      - dialogue: {line_id: SC001_L006}
  - shot_id: SC001_SH04
    segment: sc001_intro
    emotional_intent: "紧张缓下来，话头转向具体事实。"
    events:
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL}
      - narration: {line_id: SC001_L007}
      - dialogue: {line_id: SC001_L008}
  - shot_id: SC001_SH05
    segment: sc001_intro
    emotional_intent: "主动给出一个不勉强的选择，随即退半步。"
    events:
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L009}
      - narration: {line_id: SC001_L010}
  - shot_id: SC001_SH06
    segment: sc001_intro
    emotional_intent: "把选择权交还之后，一段不催促的静默。"
    events:
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL}
      - dialogue: {line_id: SC001_L011}
      - narration: {line_id: SC001_L012}
      - pause: {seconds: 1.5}
  - shot_id: SC001_SH07
    segment: sc001_intro
    emotional_intent: "有限度的让步，和一个需要回应的空隙。"
    events:
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_UNEASY}
      - animation: {character_id: CHR_TEST_B, animation: close_up}
      - dialogue: {line_id: SC001_L013}
      - dialogue: {line_id: SC001_L014}
      - dialogue: {line_id: SC001_L015}
      - pause: {seconds: 1.0}
      - choice: {line_id: SC001_L016}
  - shot_id: SC001_SH08
    segment: sc001_stay
    emotional_intent: "共同的十秒即将开始，所有动作都放轻。"
    events:
      - animation: {character_id: CHR_TEST_B, animation: step_back}
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL}
      - dialogue: {line_id: SC001_L017}
      - narration: {line_id: SC001_L018}
      - sound: {asset_id: SFX_TEST_TAPE}
  - shot_id: SC001_SH09
    segment: sc001_stay
    emotional_intent: "录音里的雨与窗外的干燥形成落差，谁都没有点破。"
    events:
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL}
      - sound: {asset_id: SFX_TEST_RAIN}
      - narration: {line_id: SC001_L019}
      - dialogue: {line_id: SC001_L020}
      - animation: {character_id: CHR_TEST_B, animation: close_up}
      - dialogue: {line_id: SC001_L021}
  - shot_id: SC001_SH10
    segment: sc001_stay
    emotional_intent: "把好奇压下去陪她听完；停下之后房间更静。"
    events:
      - animation: {character_id: CHR_TEST_B, animation: step_back}
      - narration: {line_id: SC001_L022}
      - pause: {seconds: 2.0}
      - narration: {line_id: SC001_L023}
      - sound: {asset_id: SFX_TEST_TAPE}
  - shot_id: SC001_SH11
    segment: sc001_stay
    emotional_intent: "交还的动作很轻，信任只推进一小格。"
    events:
      - dialogue: {line_id: SC001_L024}
      - narration: {line_id: SC001_L025}
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L026}
  - shot_id: SC001_SH12
    segment: sc001_stay
    emotional_intent: "一句“本来就是你的”，把归还说到底。"
    events:
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L027}
      - jump: {target: sc001_end}
  - shot_id: SC001_SH13
    segment: sc001_return
    emotional_intent: "不急着处理，先把东西安稳收好。"
    events:
      - animation: {character_id: CHR_TEST_B, animation: step_back}
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL}
      - narration: {line_id: SC001_L028}
      - dialogue: {line_id: SC001_L029}
  - shot_id: SC001_SH14
    segment: sc001_return
    emotional_intent: "她介意那处看不清的地方，决定自己补上。"
    events:
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_UNEASY}
      - narration: {line_id: SC001_L030}
      - pause: {seconds: 1.0}
      - dialogue: {line_id: SC001_L031}
      - narration: {line_id: SC001_L032}
      - dialogue: {line_id: SC001_L033}
  - shot_id: SC001_SH15
    segment: sc001_return
    emotional_intent: "两个人各自安静做事，距离放低。"
    events:
      - dialogue: {line_id: SC001_L034}
      - narration: {line_id: SC001_L035}
  - shot_id: SC001_SH16
    segment: sc001_return
    emotional_intent: "标签补好带来的释然。"
    events:
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_SMILE}
      - animation: {character_id: CHR_TEST_B, animation: close_up}
      - narration: {line_id: SC001_L036}
      - dialogue: {line_id: SC001_L037}
  - shot_id: SC001_SH17
    segment: sc001_return
    emotional_intent: "一次小心的相互信任，落在“下次”上。"
    events:
      - animation: {character_id: CHR_TEST_B, animation: step_back}
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L038}
      - narration: {line_id: SC001_L039}
      - jump: {target: sc001_end}
  - shot_id: SC001_SH18
    segment: sc001_end
    emotional_intent: "一天收尾，房间从日光过渡到夜灯。"
    events:
      - background: {asset_id: BG_TEST_ROOM_NIGHT, transition: dissolve}
      - show_character: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_NEUTRAL, position: left}
      - show_character: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_NEUTRAL, position: right}
      - narration: {line_id: SC001_L040}
      - pause: {seconds: 1.5}
  - shot_id: SC001_SH19
    segment: sc001_end
    emotional_intent: "把陌生人变成以后可以打招呼的人。"
    events:
      - expression: {character_id: CHR_TEST_A, asset_id: SPR_TEST_A_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L041}
      - dialogue: {line_id: SC001_L042}
  - shot_id: SC001_SH20
    segment: sc001_end
    emotional_intent: "告别前的松快，信任在这里落定。"
    events:
      - dialogue: {line_id: SC001_L043}
      - expression: {character_id: CHR_TEST_B, asset_id: SPR_TEST_B_CASUAL_SMILE}
      - dialogue: {line_id: SC001_L044}
  - shot_id: SC001_SH21
    segment: sc001_end
    emotional_intent: "把灯关掉之前，先让另一个人通过。"
    events:
      - position: {character_id: CHR_TEST_A, position: center, animation: move_center}
      - narration: {line_id: SC001_L045}
      - dialogue: {line_id: SC001_L046}
      - narration: {line_id: SC001_L047}
      - hide_character: {character_id: CHR_TEST_B, transition: fade}
      - hide_character: {character_id: CHR_TEST_A, transition: fade}
      - transition: {transition: fade}
      - stop_music: {fadeout: 2.0}
      - pause: {seconds: 1.0}
```
