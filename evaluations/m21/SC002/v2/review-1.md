# SC002 V2 独立审查（review-1）

- 审查对象：`evaluations/m21/SC002/v2/`（M21 V2 泛化候选，35 行 / 2 段 / 无选项）
- 工作树：`/Users/Admin1/Projects/mygal/.local/m21/codex`，HEAD `b379fb7e07acc1bf68686071749b81969a1cd38e`
- 审查会话：`m21-sc002-review`（独立子会话，只读候选，只写本文件）
- 实机证据：`.local/sc002-native/v1/`（Ren'Py 8.6.2.26112614，单路线 path1，frames/ 35 张）
- 编译器证据：`.local/sc002-check/`（summary / trace / state_trace / storyboard）
- 时间：2026-12-05（Asia/Shanghai）

## 0. Skill 加载方式（如实记录）

- native load：**失败**。`skill("mygal-storyboard-review")` 返回
  `Error: skill "mygal-storyboard-review" is unknown or no longer available`。
- read fallback（未同时声称 native load 成功）：
  - `.agents/skills/mygal-storyboard-review/SKILL.md`（15 行），sha256 `918b8bf916c5092fd1de54d5a40183f14d677592132bbc0eb620e24b167c83a9`
  - `.agents/skills/mygal-storyboard-review/references/report.md`（25 行），sha256 `850f2091b969d226c1f012f46a90a28c54352a29e75496842d7f421673a751e9`
- 规则/工具只读补充：`.local/inputs/v2-prompts/{SC001-review.md,SC001-create.md,SC002-create-review.md}`、
  `docs/tasks/m21_storyboard_skill_v2.md` §2.2、`evaluations/m21/HANDOFF.md`、
  `evaluations/m21/tools/{compiler.py,m21.py,run_native.py}`、`evaluations/m21/tests/native_support.rpy`。
  未读取其它候选的分镜/评分文件，未读取 `.local/v2-build*`、`.local/control-review`、`.local/v2-review2-check` 的内容（仅见目录名）。

## 1. 结论摘要

- **总体结论：需修订。**
- 计数：**Blocker 0 / Major 1 / Minor 2 / Note 5**（共 8 条，见 §4）。
- 设计、状态与控制流：**无硬错误**。35/35 行逐字一致、顺序一致；无选项/单路径；`jump → return` 正确；站位/几何无重叠出界；动画复位；无角色/素材错配；无缺素材却执行。
- 候选可局部修复：**REV-001**（L015 笑脸与叹气同屏，Major）、**REV-002**（交付记录多报 1 处 close_up，Minor）、**REV-003**（候选目录缺 state_trace.csv，Minor）。
- 已知素材层 5 条 Note（AR01/AR02/AR03/AR04/AR06 + 钟声 SFX 记录）：按本轮约定**记录但不要求候选修复**；素材修复前，相关镜头不得计入“视觉通过”。
- 未给审美分（作者决定）。

## 2. 设计审查（源稿 → 分镜 → 状态）

### 2.1 覆盖、逐字与控制流（独立复核，非只信候选自述）

- 独立脚本比对 `.local/inputs/SC002.yaml` 35 行 ↔ 生成 `.rpy` 35 条 say：**数量 35/35、顺序一致、逐字文本 0 差异**；说话者 A→`lin`、B→`zhou` **0 错配**；narration/dialogue 类型一致。
- `scene.yaml`：35 个 line_id 各出现一次；两段 `sc002_intro`(26 行) → `sc002_end`(9 行)；`sc002_intro` 末事件 `jump: sc002_end`（scene.yaml:103）与源 `next` 一致；`sc002_end` 由引擎 `return` 收束；无 `choice`（源无选项）→ 1 条可玩路径。
- 检查器 `summary.json`：`{"scene":"SC002","paths":1,"checks":52,"diagnostics":[]}`。候选 `storyboard.md` 与检查器产出逐字相同（sha256 `43547f24…`），无第二演出源漂移。
- 输入 hash 与 run.json 记录逐项一致（SC002.yaml `5fcb0079…` 等 6 个文本输入 + 3 张预览）；候选输出 hash 与 run.json `outputs` 一致（run.json 自身按设计不自哈希）。

### 2.2 站位、在场、几何

- A `left`（xalign 0.2，可见 bounds 349–754），B `right`（0.8，1216–1555）；bottom_anchor 1.0、zoom 1.0、offset 0、alpha 1.0、z 1/2。
- 两人可见区水平间隙 **462 px，无重叠**；全程 L001–L035 在场（show_character 各一次，无 hide/position/move_center）；1920×1080 内无出界。
- 背景 DAY L001–L026 → NIGHT L027 起（`dissolve`），换景保留角色；BGM `BGM_TEST_DAILY` 单次触发（fadein 0.3）跨段延续、无 stop_music；无 SFX、无 CG、无未注册资产。

### 2.3 10 处表情变化 ↔ 实际可见行

“首次可见行”按 `.local/sc002-check/trace.jsonl` / `state_trace.csv` 的行事件快照推导（表情事件生效后，下一次显示该行的说/旁白）。

| # | 事件（scene.yaml 行号） | 锚行 | 首次可见行 | 判定 |
| --- | --- | --- | --- | --- |
| 1 | B→UNEASY（15–19） | L002 | L002 | 有据（“边要翘”） |
| 2 | B→NEUTRAL（26–30） | L003 | L004 | 有据（动作落实后） |
| 3 | A→SMILE（59–63） | L014 | **L015** | 触发有据，但与 L015“我小声叹了口气”冲突，见 REV-001 |
| 4 | A→NEUTRAL（69–73） | L015 | L016 | 与 REV-001 同因（收起晚一行） |
| 5 | A→SMILE（89–93） | L023 | L023 | 有据（自嘲推让） |
| 6 | B→SMILE（97–101） | L025 | L026 | 有据（口是心非；晚一行，无冲突） |
| 7 | A→NEUTRAL（109–113） | L027 | L027 | 有据（时间跳转） |
| 8 | B→NEUTRAL（114–118） | L027 | L027 | 有据（收回浅笑） |
| 9 | A→SMILE（131–135） | L031 | L031 | 有据（期待） |
| 10 | B→SMILE（139–143） | L034 | L034 | 有据（放心） |

- 其余“事件排在锚行之后”的 2 处（#2、#6）只延后一行且与文本无冲突，仅记录；#3/#4 是唯一语义冲突。
- 道具/背景/音乐均按缺口静态降级，未引用未注册效果（与 AR01–AR06 一致）。
- 文档自述与唯一演出源核对：`animations` 数不一致（见 REV-002），其余（10 表情、1 BGM、背景换场、无 center、无进退场）与 scene.yaml/trace 一致。

## 3. 实机画面审查（path1）

### 3.1 运行证据

- `lint.log`：Ren'Py 8.6.2.26112614；35 dialogue blocks、0 menus、11 screens。
- `path1.log`：35 条 M21_STAGE 断言 **35/35 `pass: true`**；逐行 x/y/zoom/alpha/z/背景/音乐与期望一致（zoom 恒 1.0，即无残留缩放）。
- `frames/`：35 张 1920×1080，一行一帧（`v1-p1-SC002_L001.png` … `_L035.png`）。
- 构建一致性：`.local/sc002-build/project/game/generated/SC002.rpy` 与 `.local/sc002-native/v1/project/game/generated/SC002.rpy` 逐字相同；`.local/sc002-build/review/SC002/{summary,trace,state_trace}` 与 `.local/sc002-check` 相同。
- `path2.log` / `save.log` / `load.log` / `preferences_rollback.log` 均为 `KeyError: No test cases match the provided filters`（run_native.py 固定套件要求 `m21.v1_{path2,save,load,preferences_rollback}`，SC002 的 tests.rpy 只有 `v1_path1`）。按任务约定**不据此判失败**；但也不能据此声称 SC002 存档/回滚已验收（见 §6）。
- 实机工程标题/版本沿用固定模板（`project/traceback.txt` 显示 `MyGal · 闭馆前 0.1.0-s0`），非候选演出内容，不计问题。

### 3.2 实际查看帧（16 张，均用 read_image 目视）

`.local/sc002-native/v1/frames/` 下：

```
v1-p1-SC002_L001.png  v1-p1-SC002_L002.png  v1-p1-SC002_L010.png  v1-p1-SC002_L013.png
v1-p1-SC002_L014.png  v1-p1-SC002_L015.png  v1-p1-SC002_L016.png  v1-p1-SC002_L020.png
v1-p1-SC002_L022.png  v1-p1-SC002_L023.png  v1-p1-SC002_L025.png  v1-p1-SC002_L026.png
v1-p1-SC002_L027.png  v1-p1-SC002_L030.png  v1-p1-SC002_L034.png  v1-p1-SC002_L035.png
```

另用 read_image 核对原始素材：`bg_test_room_day-8e8ad4cf…webp`、`spr_test_a_casual_neutral…png`、`spr_test_a_casual_smile…png`、`spr_test_b_casual_uneasy…png`。

### 3.3 画面结论

- **无立绘重叠/出界/遮脸/隐式跳位**；换表情不改 slot/scale/z/offset（状态轨迹 + 帧差分互证）。
- **无错角色/素材**：A 区只变 A 图，B 区只变 B 图，另一角色区域差分为 0。
- **动画复位成立**：L013（动画前）与 L014（复位后）帧在文本框以上区域**逐像素相同**；L014 状态 `zoom = 1.0`。生成 rpy 中 `m21_close_up` 为 0.26s 推近 + 0.26s 复位（`pause 0.52`），随后回 `m21_idle`。
- 逐帧差分（y<800，排除文本框；控制：同状态异文本 L005→L006 差分为 **0**）：A 区 L014→L015 **124,373 px**、L022→L023 **124,373 px**；B 区 L001→L002 **109,536 px**、L025→L026 **109,510 px**。即换图带来的变化覆盖被换角色整个身体，不只是脸（见 REV-004）。
- 发现的问题见 §4：L015 笑脸与叹气同屏（Major）；整身/服装差分、无桌面道具/坐姿、A 缺尴尬表情、傍晚背景近似（素材层 Note）。

## 4. 问题单

## Major · REV-001 · 叹气行仍显示笑脸，“笑意收起”晚一行

位置  ROUTE_COMMON / path1 / SC002_L015 / SC002_SH06
证据  `.local/sc002-native/v1/frames/v1-p1-SC002_L015.png`：A=`SMILE`、B=`NEUTRAL`；`…_L016.png`：A=`NEUTRAL`。`.local/sc002-check/trace.jsonl`（及 `state_trace.csv`）L015 行事件快照 A=`SPR_TEST_A_CASUAL_SMILE`。生成 `.rpy` 顺序：`zhou "在桌上，我捡起来的。"`(L014) → `show m21_spr_test_a_casual_smile` → `"她把卡翻过来，背面还有我早上写错的一个数字。我小声叹了口气，她把橡皮递给我。"`(L015) → `show m21_spr_test_a_casual_neutral` → `zhou "你自己来。擦轻点。"`(L016)；`scene.yaml` 同序（smile 在 59–63，L015 在 68，neutral 在 69–73）。候选设计自述：emotional-beats 第 7–8 行“释然的笑 / 先前的笑意收起”，SH06 意图“林遥想起背面还写错数字而轻声叹气”。
影响  L015 台词明确“我小声叹了口气”，画面却是林遥笑脸；“笑意收起”实际发生在下一行 L016。该拍是“释然 → 自责”的转折落点，表情与旁白冲突，演出情绪读错。
修改要求  台词/站位/镜头不动，只调事件先后，使 L015 全程 A=`NEUTRAL`：(a) 推荐把 A→SMILE 移到 L014 dialogue 之前（笑脸随 B 的台词出现，L014 帧可验），A→NEUTRAL 保持在 L015 say 之前；或 (b) 保留现位置，在 A→SMILE 后插入 `pause` 0.4–0.6s（已注册能力），再切 NEUTRAL。验收：生成 rpy 中 L015 say 之前最后一条 A 表情事件为 neutral；`state_trace` L015 行 A=neutral；帧 L015 A=NEUTRAL。若作者本意确为“苦笑/释然中夹叹气”，须在 emotional-beats 明确改判并保留，不得同时声称“笑意收起”。
责任层  设计（scene.yaml 事件顺序）；转换层无错（编译器按序忠实生成）
依据  剧本与画面证据（含候选设计自述）
复审  重看 L014→L015→L016 三帧与生成 rpy；确认 L015 不再 SMILE；检查其余表情序未受连带影响；若用 (b)，需补 pause 中段帧（当前 harness 只采行帧，见 §6）。

## Minor · REV-002 · 交付记录多报 1 处 close_up，与唯一演出源不一致

位置  ROUTE_COMMON / SC002_L025（文档所称第二次推近）/ SC002_SH08
证据  实际只有 1 条 animation 事件：`scene.yaml` 53–57（`close_up` @ L013，CHR_TEST_A）；`trace.jsonl` 1 条 animation；生成 rpy 1 条 `m21_close_up`。但 `run.json` 115–117 记 `"animations": 2`、`animation_ids` 含 `close_up@SC002_L025(CHR_TEST_B)`；`emotional-beats.md` 52–54 与 `notes.md` 32–33 亦称“两处 close_up（L013 A、L025 B）”。L025 附近生成 rpy 无动画事件。
影响  验收/复审会按“两处强调”预期画面与记录，实际只有一处；run.json 的交付结果不可直接采信，影响归档真实性。
修改要求  以 scene.yaml 为准统一：run.json `result.animations=1`、`animation_ids` 只保留 `close_up@SC002_L013(CHR_TEST_A)`，emotional-beats/notes 同步改为 1 处；若设计确需 L025 强调，先在 scene.yaml 补 animation 事件并重跑 check/build，再统一全部记录。验收：三份文档的动画数与 trace/rpy 的 animation 事件数一致。
责任层  设计（交付记录）
依据  机械不变量（事件计数）
复审  `grep animation` 对照 scene.yaml / trace.jsonl / 生成 rpy / run.json / emotional-beats / notes 六处。

## Minor · REV-003 · 候选目录缺 state_trace.csv

位置  ROUTE_COMMON / —（交付目录）/ —
证据  `evaluations/m21/SC002/v2/` 仅 6 个文件，无 `state_trace.csv`；SC002 任务按 SC001-create 输出规格执行，规格要求候选含 `state_trace.csv`；检查器已生成 `.local/sc002-check/state_trace.csv`（53 行含表头，sha256 `275831a65e108030a343cb7d4e47a1c129983d75dd2a48c592bd299dc1539003`），与 `.local/sc002-build/review/SC002/state_trace.csv` 相同，但不在候选目录，run.json `outputs` 也未记其 hash。
影响  复审/归档缺候选自带的逐行状态轨迹（本审查用检查器输出替代）；交付清单与规格不一致。
修改要求  将检查器输出复制为 `evaluations/m21/SC002/v2/state_trace.csv`，在 run.json `outputs` 记录 sha256；验收：文件存在、sha256 与检查器输出一致、行数 53。
责任层  设计（交付）
依据  流程规格 + 文件对照
复审  列目录与 hash 核对。

## Note · REV-004 · 表情素材整身差分（AR02，已知素材层，本轮不要求修复）

位置  path1 / SC002_L002 / SH01；SC002_L014→L015 / SH05–SH06；SC002_L025→L026 / SH08；SC002_L034 / SH11
证据  独立像素比对（500×760，与 neutral 同画布）：alpha 差分 **0**、alpha bbox 完全相同；可见 RGB 差分 A_SMILE **231,662**、B_UNEASY **195,272**、B_SMILE **195,283**（与 AR02 记录数字可复现一致），差分 bbox 覆盖头到躯干。帧差分（y<800，控制 L005→L006=0）：A 区 L014→L015 **124,373 px**；B 区 L025→L026 **109,510 px**、L001→L002 **109,536 px**。肉眼：A 换 smile 时开衫轮廓/阴影/衣领变化；B 的 smile 变体风衣由 neutral 的单排束带款变为双排扣款（`v1-p1-SC002_L025.png` vs `_L026.png`）。
影响  换表情时角色像换装/身体抖动，B 的笑脸变体最明显；与“expression 只换脸图、不改几何与身体”的规则不符。
修改要求  按 AR02 素材单修复（同底、同姿势、仅脸部像素变化）；本轮不要求候选改图；修复前这些切换镜头不计入视觉通过。验收：三组差分只落在脸部区域，前后帧衣物/身体像素一致。
责任层  素材
依据  画面证据 + 机械像素差分
复审  素材修复后重看 L001/L002、L014/L015、L025/L026、L034。

## Note · REV-005 · 桌面道具/坐姿缺失，“整理借书卡”动作全靠旁白（AR04/AR06，已知素材层）

位置  path1 / SC002_L001–L035 / SH01–SH11
证据  帧 L001/L030/L035：两人全程站姿全身立绘，画面中央无桌（背景仅右侧有桌角）；旁白含推卡、抹平、写字、擦橡皮、递橡皮、拢橡皮屑、束卡、提借阅袋、窗边空卡等动作，固定素材无道具/CG/坐姿版本；scene.yaml 未引用任何未注册资产。
影响  玩家看到的是“两人站在书架前说话”，卡片戏的可视信息缺失；结尾“空卡还在原处、边角没有卷”的物证不可见。属已知素材缺口。
修改要求  记录 AR04/AR06；本轮不要求新增素材或自造动作；后续补坐姿/道具后复看 L011–L018、L026–L035。
责任层  素材（设计已按缺口静态降级）
依据  剧本与画面证据
复审  素材到位后检查道具连戏与桌面动作。

## Note · REV-006 · A 缺“尴尬/自责”表情，L009/L010/L013/L015 只能中性（AR01）

位置  path1 / SC002_L009、L010、L013、L015 / SH04–SH06
证据  帧 L010（A=NEUTRAL 说“我写的。我刚才还在找它。”）、L013（A=NEUTRAL“我以为它被我弄丢了。”）；`state_trace` 这几拍 A=`NEUTRAL`；AR01 已登记。
影响  自责/尴尬由台词与中性脸承担，情绪浓度低于文本。
修改要求  记录 AR01；本轮不要求；素材补齐后复看 L009–L015。
责任层  素材
依据  画面证据
复审  素材修复后检查 A 的尴尬/自责是否可读。

## Note · REV-007 · 傍晚背景用夜间版近似（AR03）

位置  path1 / SC002_L027、L035 / SH09、SH11
证据  帧 L027/L030/L035：NIGHT 背景（窗外深蓝/暗山、室内暗），源稿 L027“窗外已经发灰”、L035“窗玻璃上映出两盏灯”；无 dusk/灯影素材（AR03）；L026→L027 仅端点帧，过渡中段未采。
影响  时间从“发灰的傍晚”直接到深夜；“两盏灯映在窗玻璃”不可见。
修改要求  记录 AR03；本轮不要求；素材补齐后复看 L027/L035 与 dissolve。
责任层  素材
依据  剧本与画面证据
复审  素材修复后检查 L027 背景与灯影。

## Note · REV-008 · L027“钟敲了一下”未登记音效需求（AR05 补记，低）

位置  path1 / SC002_L027 / SH09
证据  源稿 L027 明确“钟敲了一下”；scene.yaml 无 sound/sfx 事件；`path1.log` 无 sfx 频道触发；AR05 的 `needed_for_lines` 只含 L001/L011/L017/L030（纸/橡皮类），未含 L027 钟声。
影响  时间提示只由文字承担；不影响可读性。
修改要求  可继续静态降级；建议 AR05 补记 bell/chime 需求（0.2–1.5s，温和），本轮不要求执行。
责任层  设计（需求完整性）
依据  剧本证据
复审  检查 AR05 是否覆盖 L027；不实现则文档保持静态说明。

## 5. 已核对无问题的硬错误清单

- 立绘重叠：无（462 px 水平间隙）。
- 出界：无（A 349–754 / B 1216–1555，均在 1920×1080 内）。
- 遮脸：无（文本框只覆盖立绘下段，属固定 UI，不遮脸）。
- 隐式跳位：无（x/y/zoom/offset 恒定；换图仅像素差分且只落在被换角色区域）。
- 角色/素材错配：无（A/B 资产与说话者映射正确，0 错配）。
- 动画不复位：无（close_up 复位；L013 与 L014 帧文本框以上逐像素相同；L014 zoom 1.0）。
- 错误在场：无（两人 L001–L035 全程在场，无 hide/position）。
- 分支串场：无（无选项，单路径；`jump: sc002_end` 与源 `next` 一致；末段 `return`）。
- 漏改对白/冻结文字漂移：无（35/35 逐字一致、顺序一致、说话者一致）。
- 缺素材却执行：无（未引用未注册资产；无道具/CG/SFX 事件）。

## 6. 限制与未检验（证据缺口）

1. **close_up 无动作中帧**：harness 只在每行铺帧；L013 帧在动画前、L014 帧在复位后，无法目视 0.52s 推近的中段与强调效果。生成 rpy 可证其存在（`at m21_close_up(0.2)` + `pause 0.52` + 复位），机检复位通过；视觉语义仍需补中段帧/录屏。
2. **dissolve 无中段帧**：只有 L026（DAY）与 L027（NIGHT）端点帧，无法判断换景过渡观感。
3. **未实听**：BGM 仅日志中的 playing 路径与每行 `expected_music` 匹配；无音频试听，无法判断响度/时机；本场无 SFX。
4. **SC002 无存档/读档/回滚/自动快进证据**：`save.log`/`load.log`/`preferences_rollback.log` 为套件过滤器错误，`saves/` 只有 persistent/tokens、无存档槽。按任务约定不作为失败，但 M21 §5 的“SC002 基本读档”尚未取证。
5. **单路线 only**：SC002 无选项，path1 即全路径；本审查不覆盖分支汇合（本场无分支）。
6. **素材层视觉限制**：AR01/AR02/AR03/AR04/AR06 未修复前，L002、L015、L023、L026、L031–L035 的表情切换与全片桌面戏不得宣称“视觉通过”。
7. **未做作者审美评分**；未对“静态日常”的自然度、节奏与表演审美作结论。

## 7. 复审建议（最小操作）

1. 按 REV-001 调整 scene.yaml 事件顺序（L015 显示 NEUTRAL），重跑 `check` + `build` + path1，重看 L014/L015/L016 帧。
2. 按 REV-002 统一三份文档的动画记录（1 处 close_up），或补实现 L025 后重跑。
3. 按 REV-003 把检查器 `state_trace.csv` 纳入候选目录并在 run.json 记录 hash。
4. 素材修复后重看三组表情切换前后帧与 L027/L035 背景；补 close_up/dissolve 中段帧；补 SC002 存档/读档用例。
5. Blocker/Major 清零前不得标“实机视觉通过”；素材 Note 未关闭前仅在“素材限制说明”下交付。
