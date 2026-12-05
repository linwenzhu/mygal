# SC001 V2 独立审查（review-1）

- 审查对象：`evaluations/m21/SC001/v2/`（`scene.yaml` / `storyboard.md` / `emotional-beats.md` / `state_trace.csv` / `run.json` / `notes.md` / `asset_requests.yaml`）
- 固定交付 worktree：`/Users/Admin1/Projects/mygal/.local/m21/codex`，commit `b379fb7e07acc1bf68686071749b81969a1cd38e`
- 审查时间：2026-12-05 11:53–12:00 (+08:00)
- 审查方式：独立会话、只读。未修改任何候选/工具/技能源码；未读 M20 九份旧分镜、M19 候选/评分/映射；未联网。
- 本报告不包含审美评分。

## 0. 审查 Skill 加载记录（native 失败，使用显式读取 fallback）

| 项 | 记录 |
| --- | --- |
| native load | 调用 `skill` 工具，参数 `mygal-storyboard-review`；**失败**：`Error: skill "mygal-storyboard-review" is unknown or no longer available`（2026-12-05T11:53+08:00，本会话可用 Skill 目录中无此项）。失败后未重试、未声称 native 成功。 |
| fallback | 显式读取安装目录文件，成功：`/Users/Admin1/Projects/mygal/.agents/skills/mygal-storyboard-review/SKILL.md`（sha256 `918b8bf916c5092fd1de54d5a40183f14d677592132bbc0eb620e24b167c83a9`）、`/Users/Admin1/Projects/mygal/.agents/skills/mygal-storyboard-review/references/report.md`（sha256 `850f2091b969d226c1f012f46a90a28c54352a29e75496842d7f421673a751e9`） |

本报告只按 fallback 读到的两份规则文档执行；不存在“两种方式都成功”的声明。

## 1. 实际读取的只读材料与证据

- 冻结源稿与公共事实：`.local/inputs/SC001.yaml`、`characters.md`、`writing_style.md`、`shared-context.md`、`capabilities.yaml`、`assets.md`、`storyboard-schema.md`、`A_expressions.png`、`B_expressions.png`、`backgrounds.png`（输入完整性：`.local/inputs/input-hashes.json` 中 6 个文本输入与 3 个预览 sha256 全部与实测一致）。
- 候选：`evaluations/m21/SC001/v2/` 全部 7 个文件（逐字读）。
- 编译器检查输出：`.local/v2-build/review/SC001/{summary.json, storyboard.md, state_trace.csv, trace.jsonl}`；其中 `storyboard.md`、`state_trace.csv` 与候选目录同名文件 `diff -q` **完全一致**；`summary.json` = `{"paths":2,"checks":79,"diagnostics":[]}`。
- 实机证据：`.local/v2-native-evidence/v1/` 的 `path1.log`、`path2.log`、`save.log`、`load.log`、`preferences_rollback.log`、`lint.log`、`frames/`（76 张 PNG）。Ren'Py `8.6.2.26112614`，两条路线（path1=stay 线、path2=return 线）均 PASSED；save/load、preferences+rollback 均 PASSED；lint：46 dialogue blocks、1 menu、14 images。
- 为核对实机行为，另读了该次实机构建的产物：`.local/v2-build/project/game/generated/SC001.rpy`、`generated/m21_resources.rpy`、`tests.rpy`、`transforms.rpy`、`script.rpy`、`characters.rpy`、`native_support.rpy`（均为本候选 scene.yaml 的编译产物/测试驱动，非 M19/M20 材料）。
- 未打开：`m19-anonymous/**`、`m20-handoff/**`（仅在输入哈希清单中看到其文件名/哈希条目，未读内容）。

## 2. 设计/转换第一遍核对（源稿 → 分镜 → 状态）

**结论：结构、覆盖、跳转、状态机无硬错误。**

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| 逐行覆盖 | 47/47 行；46 条文本（47 行含 1 个 choice）每条恰好一次、顺序与源一致 | 用 Ruby+Parsed 源稿与编译出的 `generated/SC001.rpy` 比对：46 个文本块，缺 0/重 0，`text` 逐字一致、说话人映射 A→`lin`、B→`zhou` 无错配 |
| choice | 文本/顺序/目标与源稿 L016 一致：`留下来，听完这十秒。`→`sc001_stay`、`先把磁带交还给她。`→`sc001_return`；option_id 由源 line_id 唯一确定 | `generated/SC001.rpy:28-32`；native path1 选 `route_option_0`、path2 选 `route_option_1` |
| jump / return | 仅两处 jump，目标均为源稿 `next: sc001_end`；末段无跳转 → 引擎 `return` | `generated/SC001.rpy:51,84,67` |
| 分段覆盖 | intro=SH01+SH02；stay=SH03+SH04；return=SH05+SH06；end=SH07；7 镜 / 67 事件 | `scene.yaml`；`run.json` 自报 67 事件实测一致 |
| 分镜↔状态轨迹 | `storyboard.md`/`state_trace.csv` 与编译器输出逐字一致；trace 79 行 = entry 23 + stay 29 + return 27；无 dedup（trace.jsonl `"deduplicated": true` 计数 0） | `diff -q` 一致；trace.jsonl |
| 站位机械约束 | 同场只用 left(0.2)/right(0.8)，无 `center`，无 `hide_character`；全员在场；A 可见外框 [349,754]，B [1216,1555]，中缝不重叠（间隙 462px） | `scene.yaml`、`state_trace.csv`、`frames/*` |
| 素材归属 | 全部 show/expression 素材属本人（A：neutral/smile；B：neutral/uneasy/smile）；10 个已导入素材全部被引用、无越界引用、无“缺素材却执行” | `scene.yaml`、`asset_requests.yaml`、`assets.md` |
| 动画复位 | 唯一人物动作 L010 `step_back`（`zoom 1.0→0.88→1.0`，共 0.42s）；生成脚本在动画后显式 `pause 0.42` 并回 `m21_idle(0.2)`；实帧 L009→L010 的 A 区域 **0 px 变化**，运行日志 A 的 zoom=1.0、xoffset=0 | `generated/SC001.rpy:18-21`、`generated/m21_resources.rpy` step_back、`path1.log:34-35`、帧差分 |
| 分支汇合 | 两路线在共享点与尾段真实一致：p1-L011 vs p2-L011、p1-L026 vs p2-L037、p1-L027 vs p2-L039、p1-L040 vs p2-L040、p1-L044/p2-L044、p1-L047/p2-L047 —— 立绘带（y300–720）像素差均 **0**；A 区域 0；L040/L047 全帧仅底部按钮区 441 px 差异（鼠标悬停 UI 痕迹） | 实测 PNG 差分；`path1.log`/`path2.log` |
| 表情事件有据 | 8 个 expression 事件均锚定具体 line、reason 与源稿动作/听者反应对得上（L007 松手→neutral、L012 看向窗户摸标签→uneasy、L026/L037 收下磁带/补好标签→smile、L040 收拾→neutral、L043 主动邀请→A smile、L044 答应→B smile）；无“同一素材重复下发无变化事件” | `scene.yaml`、`emotional-beats.md`、`state_trace.csv` |
| 聆听/回滚/存读 | path1/path2 全量 35/36 断言 PASSED；save→load 回到 choice 屏、状态（日间/B uneasy/day）正确；preferences 开关 + rollback 跨 choice 后进入 return 线，状态正确；无分支串场 | `save.log`、`load.log`、`preferences_rollback.log` |

## 3. 画面审查（分镜 → 真实帧）

实际用 `read_image` 看过 **17 张真实逐句帧**（均来自 `.local/v2-native-evidence/v1/frames/`，下列 sha256 前 8 位为实测文件哈希）：

1. `v1-p1-SC001_L001.png`（b0afaeaa）开场全景
2. `v1-p1-SC001_L007.png`（cca9e08d）B uneasy→neutral 后
3. `v1-p1-SC001_L010.png`（968944c4）收手/step_back 后
4. `v1-p1-SC001_L012.png`（5f87533f）B neutral→uneasy
5. `v1-p1-SC001_L016.png`（e34beb80）choice 选项屏
6. `v1-p1-SC001_L019.png`（fcaf8458）stay 听雨（雨声提示起点附近）
7. `v1-p1-SC001_L022.png`（de5fa2c2）stay“把话咽回去”+3 秒停顿前
8. `v1-p1-SC001_L026.png`（f5439f7c）stay B smile（谢谢）
9. `v1-p1-SC001_L027.png`（6ca5b26f）stay 分支末态
10. `v1-p1-SC001_L040.png`（e107304c）夜景共同段起点
11. `v1-p1-SC001_L043.png`（7cc86a75）A smile 主动约下次
12. `v1-p1-SC001_L044.png`（59ebe910）B smile 答应
13. `v1-p1-SC001_L047.png`（fa6dd039）结尾
14. `v1-p2-SC001_L030.png`（b040870d）return 拇指盖标签（uneasy）
15. `v1-p2-SC001_L033.png`（813ae5df）return B neutral“我把这里补清楚”
16. `v1-p2-SC001_L037.png`（799472da）return B smile“这回能认出来了”
17. `v1-loaded-menu.png`（406c0d78）读档后回到 choice 屏

另用 `read_image` 看了素材预览 `backgrounds.png`、`A_expressions.png`、`B_expressions.png`，并做了帧/原图差分与裁剪比对（仅用于测量，未改任何文件）。

画面硬错误核对结果：**立绘重叠 0；出界 0；遮脸 0；隐式跳位 0；错人 0；动画未复位 0；错误在场 0；分支串场 0；漏改对白 0；缺素材却执行 0。** 具体：

- 两人始终 left/right 分列，可见外框不相交；脸完整可见，正文框只压到胸口以下。
- L010 step_back 在帧上完全复位（A 区域 0px 差），无“缩小后卡住”或“位移残留”。
- L040 夜景 dissolve 后两路线帧一致，无白天/夜晚混用；尾段两路线同帧。
- choice 屏：选项框（实测覆盖 x620–1299、y425–578）左缘压到 A 的右侧发梢（A 该高度带不透明区 x390–662）、右缘压到 B 左侧发绺（B x1272–1511），**未遮脸**，属固定测试 UI 叠层（见 REV-006）。
- 立绘 500px 同场全程未用 center。

---

## 4. 问题单

### 4.1 汇总表

| 问题ID | 分级 | 责任层 | route | line_id / shot_id | 证据（文件/帧/状态） | 影响 | 修改要求 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REV-001 | Minor | 设计 | stay | L018–L024 / SC001_SH03 | `scene.yaml` SH03 事件顺序；`generated/SC001.rpy:36-46`；`assets.md` SFX_TEST_RAIN=2.5065s、SFX_TEST_TAPE=0.22s；帧 p1-L019、p1-L022 | 声音事件比描述文本晚一行：L019 描述“接着有细密的雨声”时只有按键声，雨声在进入 L020 才起；L023 写“按停机器”，停止按键声到 L024 才响。且雨声单次 2.5s，无法覆盖“十秒”，L022 后 3 秒停顿期间基本为静音 | 把 `sound SFX_TEST_RAIN` 放到 L019 文本之前（或在其前后各补一次），把 L023 的停止按键声提前到 L023 文本之前；复验：在 L019/L023 显示时能听到对应声音，L022 与 3 秒停顿内仍有雨声 |
| REV-002 | Minor | 素材 | both | L007/L012/L026/L033/L037/L040/L043/L044（全部 8 个 expression） | 原图差分：A neutral↔smile 差 208,838 px、B neutral↔uneasy 165,521 px、B uneasy↔smile 184,520 px，均为**全身**差异（y0–760 各段都有），alpha 外框完全一致（A 65,2,470,760；B 80,0,419,760）；预览 `A_expressions.png`/`B_expressions.png` 与帧 p1-L007/L012/L026、p1-L042/L043 裁剪比对可见刘海走向、外套翻领/口袋/腰带、领口都变 | 每处表情切换是“整身重绘”而非只换脸：立绘轮廓不跳，但衣服/发型细节会跳变；8 次切换各产生一次可见跳水，L040→L044 连续两次切换处最明显。与 `assets.md` “同一画布/身体”的声明不符 | 素材层返工：以同一身体/服装重出表情差分，只允许脸部像素变化（验收：两图 alpha 外框一致且像素差仅落在脸部框内；实机帧在 expression 前后仅脸区变化）。本轮素材冻结时，至少把该缺陷登记为素材需求，并复核每个 expression 是否都有情绪依据（本次 8 处均有依据） |
| REV-003 | Note | 素材 | both | L004/L006/L010 / SC001_SH01–SH02 | `assets.md` A 仅 neutral/smile；`asset_requests.yaml` AR_SC001_01；帧 p1-L004/L006/L010 全为 neutral | 林遥的歉意/窘迫无表情素材，静态 neutral 降级；观众只能从台词读到情绪，画面无支撑 | 已有非阻塞素材需求，无需本轮改；若补 A uneasy，只在对应 line 各加一次 expression，并复验 slot/anchor 不变 |
| REV-004 | Note | 素材/设计 | both | L001/L003/L007/L013/L018/L023/L025/L028/L030/L033/L035/L036/L037/L039/L040 / 全段 | `asset_requests.yaml` AR_SC001_02/03；`scene.yaml` 无任何 prop 事件；帧可见桌面/地面道具属背景绘制、非可演道具 | 磁带（标签“模糊→补清楚”）、待处理盒、借阅袋、录音机、耳机、笔全部只由旁白承载；return 线的核心道具动作在画面上没有落点 | 已作为非阻塞需求记录，本轮不进入演出；补图后需新增 prop 事件能力并复验标签两态连戏 |
| REV-005 | Note | 素材 | stay | L023 / SC001_SH03 | 源稿 L023“阅览室里重新只剩钟声”；`assets.md` 无钟声 SFX；`asset_requests.yaml` 未登记 | 雨声结束后观众听到的是 BGM/静默，而旁白说“只剩钟声”，声音层与文本不闭合 | 可作“留白”接受；若要闭合，登记 SFX 钟声需求，或在 L023 前加一次时钟音效并复验 |
| REV-006 | Note | 渲染 | both | L016 / SC001_SH02 | 帧 p1-L016 差分：选项框 x620–1299、y425–578；A 不透明区 x390–662、B x1272–1511；裁剪图确认压到 A 发梢与 B 左发绺，未压脸 | 选项覆盖层轻微压到两侧立绘发缘，属固定测试 UI 布局，不影响读选项与看脸 | 非候选责任；正式 UI 复核时把选项框收窄/下移，或接受为风格 |
| REV-007 | Note | 素材 | both | L040/L047 / SC001_SH07 | 帧 p1-L040/L047 与 `backgrounds.png` 右半（room-night）：窗区仍是亮橙色渐变 + 深蓝山影，室内更暗；旁白“窗外也黑了，玻璃上映出亮着灯的阅览室” | 夜景窗格读感与“窗外黑了/玻璃映出室内灯”不完全一致（可能是把窗上暖色读作室内反射，也可能是素材本身是黄昏而非深夜），存在歧义 | 素材已冻结时不改；做正式版时补真正的夜间窗（暗窗+室内反射）或在美术说明中定义该窗的读法 |
| REV-008 | Note | 设计 | both | L045–L047 / SC001_SH07 | 帧 p1-L045/L047：旁白写“走到门边/跨过门槛/关掉灯/走过去”，画面仍是原位双人、无暗场、无走位 | 收尾三行是“离场”叙述，但舞台没有任何位移/关灯演出，读起来像旁白与画面各说各话 | 可用一次 fade 收场（或在 L047 前把 A 用 `step_back`/B 用 `fade_out` 表达离场，注意 500px 同场禁用 center）；复验：L047 时画面与“关灯/离场”不再冲突 |
| REV-009 | Note | 设计（文档） | — | — | `run.json:120` 与 `emotional-beats.md:3` 自报“47 行 / 48 文本项”；实测源稿 47 个 line_id、46 条非 choice 文本；`path1.log` 也显示 46 dialogue blocks | 自报数字多算 2 项，不影响演出，但会让复核者误判覆盖数 | 更正为“47 行 / 46 文本项（另 1 个 choice）” |
| REV-010 | Note | 设计 | both | L001–L047 / 全段 | `generated/SC001.rpy` 仅 L001 一处 `play music`、全脚本无 `stop_music`；`screens.rpy`/`options.rpy` 无主菜单音乐；`path1.log:45` 末行仍显示 music 播放中；设计备注称“场景结束由引擎处理” | 按脚本与 Ren'Py 默认行为，BGM 在 `return` 回主菜单后不会停止（本轮未采集主菜单音频，属代码级推断）；设计备注里的“引擎处理”不成立 | 若要收干净：在 SH07 末尾加 `stop_music`（capabilities 已注册）；复验：主菜单/场景结束无残留 BGM。若有意延续，可保留并在备注里改掉“引擎处理”的说法 |

### 4.2 详情（按 report.md 模板）

#### Minor · REV-001 · stay 线声音事件整体晚一行，且单次雨声撑不住“十秒”
位置  stay / SC001_L018–L024 / SC001_SH03
证据  `scene.yaml` SH03 事件序为 `L018 → sound TAPE → L019 → sound RAIN → L020`；`generated/SC001.rpy:36-39` 同序；`assets.md` 记 SFX_TEST_RAIN 2.5065s、SFX_TEST_TAPE 0.22s；`state_trace.csv` 24/26/28 行的 `sfx_started` 只是静态“已启动”模型，不能当播放时长；实帧 p1-L019、p1-L022（无音频信息，作为位置参照）
影响  L019 文字写“先是一阵沙沙声，接着有细密的雨声”时，雨声还没起（按键声刚在 L019 前响）；雨声实际在进入 L020 时才响，2.5s 后结束。到 L022“听着那阵雨”以及其后 3 秒停顿，雨声已结束（最慢也在停顿中段结束），观众听到的是 BGM/静默；“十秒”只剩旁白。L023“她按停机器”的按键声也在 L024 才响。
修改要求  把 `sound SFX_TEST_RAIN` 挪到 L019 文本之前（或在其前后各补一次），把 L023 的停止按键声挪到 L023 文本之前；最小复验：在 L019、L023 显示时能听到对应声音，且 L022 的 3 秒停顿内仍有雨声（可用 M21_SOUND 式日志或实际试听）。
责任层  设计
依据  剧本与画面证据（源稿文字 + 事件顺序 + 素材时长）
复审  重看 L018–L024 的事件顺序与声音；若只补一次雨声，确认它落在 L022 的 3 秒停顿内

#### Minor · REV-002 · 表情差分不是“只换脸”，每次切换整身重绘
位置  both / SC001_L007、L012、L026、L033、L037、L040、L043、L044 / SC001_SH02–SH07
证据  原图差分（RGBA 像素）：A neutral↔smile 208,838 px；B neutral↔uneasy 165,521 px；B uneasy↔smile 184,520 px；差异覆盖 y0–760（头/发/外套/下摆全段），而 alpha 外框三者完全一致（A (65,2,470,760)、B (80,0,419,760)）。素材预览 `A_expressions.png`、`B_expressions.png` 与实帧裁剪（p1-L007/L012/L026、p1-L042/L043）显示刘海走向、外套翻领/口袋/腰带、领口不同。
影响  立绘位置/锚点/透明度不跳（不是“立绘跳位”），但每次表情切换会看到衣服与发型的细节跳变；本场 8 次切换各一次，L040→L044 连续两次切换处最明显，削弱“只换表情”的连续感，也与 `assets.md`“同一画布/身体”的声明不符。
修改要求  素材层返工：以同一身体/服装为基座重出表情差分，只允许脸部像素变化。验收：同角色两表情图 alpha 外框一致，且像素差仅落在脸部框；实机在每次 expression 前后，立绘除脸区外 0 px 变化。本轮素材冻结时，至少把该缺陷登记进素材需求，并在 notes 里删掉“只替换脸图”的说法。
责任层  素材
依据  机械不变量（同角色同 alpha/锚点）+ 素材原文差分的画面证据
复审  重做差分后逐个 expression 前后帧差分；确认 L040/L044 连续切换处不再有服装/发型跳变

#### Note · REV-003 · A 缺 uneasy，歉意/窘迫只有 neutral
位置  both / L004、L006、L010 / SH01–SH02
证据  `assets.md` A 仅 neutral/smile；`asset_requests.yaml` AR_SC001_01（non_blocking_optional）；实帧 p1-L004/L006/L010 全 neutral
影响  林遥道歉、承认手快、收手的情绪只能从台词读到，画面无可见支撑（听者 B 的 uneasy/neutral 有支撑，A 侧没有）。
修改要求  已登记为非阻塞素材需求，本轮不需改；补图后在对应 line 各加一次 expression，复验 slot/scale/anchor 不变。
责任层  素材
依据  素材清单与实帧
复审  补图后看 L004/L006/L010 是否只多出表情变化、无位置变化

#### Note · REV-004 · 道具无素材，标签线只能靠旁白
位置  both / L001、L003、L007、L013、L018、L023、L025、L028、L030、L033、L035–L037、L039、L040 / 全段
证据  `asset_requests.yaml` AR_SC001_02/03；`scene.yaml` 无 prop 事件；实帧里磁带/盒/笔均不在立绘层，只在背景绘制中
影响  return 线的“标签模糊→她补清楚→能认出来”是核心道具动作，画面上没有落点，玩家只能从旁白得知标签变化；磁带归属的连戏也全部由文本承担。
修改要求  已登记，本轮不进入演出；补图后需扩 capabilities 的 prop 事件，并按 L030→L033→L037 验证“模糊→补写→可认”两/三态连戏。
责任层  素材/设计
依据  素材缺口与实帧
复审  补图后逐镜看标签状态与旁白是否同拍

#### Note · REV-005 · L023 的“钟声”没有对应声音
位置  stay / SC001_L023 / SC001_SH03
证据  源稿“阅览室里重新只剩钟声”；`assets.md` 仅 BGM、磁带按键、雨声 3 个音频；`asset_requests.yaml` 未登记钟声
影响  雨声结束后观众听到 BGM/静默，与“只剩钟声”不闭合；属于声音层的文本承诺未兑现。
修改要求  可作留白接受；若要闭合，登记钟声 SFX，或在 L023 前补一次时钟音效，复验 L023–L024 的声音。
责任层  素材
依据  剧本与素材清单
复审  L023 显示时是否可听到钟声

#### Note · REV-006 · choice 覆盖层轻压两侧立绘发缘（固定 UI）
位置  both / SC001_L016 / SC001_SH02
证据  帧 p1-L016 与 p1-L015 差分：选项框 x620–1299、y425–578；A 在该高度带不透明区 x390–662、B x1272–1511；裁剪确认压到 A 右侧发梢约 42px、B 左发绺约 27px，未压脸。
影响  选项屏左右两侧立绘发缘被半透明选项框轻微压住；不影响看选项/看脸。
修改要求  非候选责任（固定测试 UI）；正式 UI 复核时收窄/下移选项框或接受。
责任层  渲染
依据  实帧差分与裁剪
复审  更换最终 UI 后复看 L016

#### Note · REV-007 · 夜景窗格与“窗外也黑了 / 玻璃映出亮着灯的阅览室”读感有歧义
位置  both / SC001_L040、L047 / SC001_SH07
证据  实帧 p1-L040/L047 与 `backgrounds.png` 右半：窗区为亮橙色渐变 + 深蓝山影，室内比日间暗；旁白“窗外也黑了，玻璃上映出亮着灯的阅览室”
影响  窗仍是亮的暖色，可被读作“室内灯在玻璃上的反射”（支持旁白），也可被读作“黄昏未黑”（冲突旁白）；未加说明时两位观众可能读成两种时间，属素材语义不清，不是硬错误。
修改要求  素材冻结时不改；正式版补真正夜间窗（暗窗+室内反射），或在美术说明中固定该窗读法；复验以 L040 实帧与旁白逐句对照。
责任层  素材
依据  剧本与画面证据（读图歧义）
复审  换/补夜景素材后重看 L040

#### Note · REV-008 · 收尾三行写离场，画面无位移/关灯演出
位置  both / SC001_L045–L047 / SC001_SH07
证据  实帧 p1-L045/L047：两人仍在原站位、背景仍亮；旁白写“走到门边、跨过门槛、关掉灯、从空隙走过去”
影响  “离场”只发生在文字里，画面停留在双向站立的对话构图；作为收尾的最后三行，舞台与叙述有落差（AVG 静止舞台的常见妥协，非硬错误）。
修改要求  可用一次 `transition fade` 收场，或在 L047 前给 A/B 加离场演出；注意本场 500px 同场禁用 center，若移动只能用 step_back/fade_out。复验：L047 时画面不再与“关灯/离场”冲突。
责任层  设计
依据  剧本与画面证据
复审  改后重看 L045–L047

#### Note · REV-009 · 自报“48 文本项”与实际 46 不符
位置  — / —
证据  `run.json:120` “source_text_items: 48”；`emotional-beats.md:3` “47 行 / 48 文本项”；实测源稿 47 个 line_id、其中 1 个 choice，非 choice 文本 46；lint 也报 “46 dialogue blocks”。
影响  自报数字多 2 项；不影响演出，但会让复核者误判覆盖（例如以为有 48 句被覆盖）。
修改要求  改为“47 行 / 46 文本项（含 1 个 choice）”；同时核对 `run.json` 其余自报数（7 镜 / 67 事件 / 2 路径 / 79 checks 均实测一致）。
责任层  设计（文档）
依据  源稿与 lint
复审  改后重读 run.json/emotional-beats.md 数字

#### Note · REV-010 · 场景结束无 stop_music，BGM 会带进主菜单
位置  both / SC001_L001–L047 / 全段
证据  `generated/SC001.rpy` 只在 L001 一处 `play music`，全脚本无 `stop_music`；`screens.rpy`/`options.rpy` 未配主菜单音乐；`path1.log:45` 末行仍显示 music 播放；`notes.md` #6 称“场景结束时引擎处理”
影响  按生成脚本与 Ren'Py 默认行为，`return` 回主菜单后 BGM 继续（本轮未采集主菜单音频，属代码级推断）；设计备注里的“引擎处理”不成立，属未闭合的音频状态。
修改要求  若要收干净：SH07 末尾加 `stop_music`（capabilities 已注册），复验主菜单无残留 BGM；若有意延续，改掉备注措辞并在实机确认主菜单听感。
责任层  设计
依据  生成脚本 + 引擎默认行为
复审  实机到主菜单后检查/试听 BGM

## 5. 结论

**通过（无 Blocker、无 Major）。**

- Blocker：**0**
- Major：**0**
- Minor：**2**（REV-001 音频事件时序/时长；REV-002 表情差分整身重绘，素材层）
- Note：**8**（REV-003…REV-010）
- 机械不变量与两路线状态全部通过；两条路线实机跑通、save/load 与 rollback 通过，无串场/重叠/出界/遮脸/跳位/错误在场/漏改对白/缺素材执行。
- 建议修订顺序：REV-001（只改事件顺序，低成本、直接改善“十秒听雨”）→ REV-009/REV-010（文档与音频收尾）→ REV-002（素材层，本轮素材冻结，登记缺陷并复核 expression 依据即可；若该 fixture 要用于正式出片，应视为素材缺陷返工）。
- 本结论不含审美评分；是否接受 REV-002 的素材现状，由作者决定。

## 6. 无法确认的限制（证据缺口）

1. **没有动作中间帧**：`step_back` 只有动画前后帧（L009/L010）与生成脚本 + 运行日志；0.42s 内的运动是否顺滑、`pause 0.42` 期间玩家能否点击，本证据集无法确认（测试断言只校验每句显示时的静止状态 zoom=1.0 / xoffset=0）。
2. **没有实际音频/录屏**：本证据集无音频采集（M21_STAGE 只记录 music 通道路径，SFX 无回放校验）。REV-001 的“雨声在 L022 前后结束”、REV-010 的“BGM 带进主菜单”均由素材时长/生成脚本/引擎默认行为推断，未经实际听感确认。
3. **夜间窗格读法**（REV-007）为读图歧义，不是可判定的硬错误；需要美术说明或正式素材才能定读法。
4. **测试覆盖面**：仅 2 条自然路线 + 1 次存档点（L015）读回 + 1 次 rollback；未覆盖后期存档/读档、快速跳过/自动模式下的表现、窗口缩放与不同分辨率下的立绘裁切。
5. **未复核**：创建侧 Skill 的 contract 细节（本轮审查只使用审查 Skill 的 SKILL.md/report.md）；`anchor_line_id`/`reason` 等扩展字段是否完全符合创建契约，只以编译器 strict check（0 diagnostics）为准。
6. **未读 M19/M20 任何内容**：不掌握旧分镜/评分/映射，因此本报告不与历史候选做比较，也不评价改进幅度。

## 7. 范围声明

- 本审查只针对 `evaluations/m21/SC001/v2/` 候选与其同源实机证据；未修改候选、工具或技能源码；唯一写入的文件是本报告 `evaluations/m21/SC001/v2/review-1.md`。
- 帧/预览均来自 `.local/v2-native-evidence/v1/frames/` 与 `.local/inputs/`，未从其他候选或 M19/M20 材料取图。
