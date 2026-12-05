# SC002 V2 独立复审（review-2）

- 审查对象：`evaluations/m21/SC002/v2/`（7 个交付文件；原审 `review-1.md`，sha256 `8e7d1c0b5d8ee8437b6ee63a65192a33fc286a4db8094f68d0b56308da961cca`）
- 工作树：`/Users/Admin1/Projects/mygal/.local/m21/codex`，HEAD `b379fb7e07acc1bf68686071749b81969a1cd38e`
- 审查会话：`m21-sc002-review2`（独立子会话，只读候选，只写本文件）
- 检查证据：`.local/sc002-check2/`（`paths 1 / checks 52 / diagnostics 0`）；本审查另从候选 `scene.yaml` 独立复跑到 `.local/sc002-review2-check/`，summary/storyboard/state_trace/trace 与 check2 逐文件同 sha256
- 实机证据：`.local/sc002-native2/v1/`（Ren'Py 8.6.2.26112614，单路线 path1；frames/ 35 张 = L001–L035，1920×1080）
- 时间：2026-12-05（Asia/Shanghai）

## 0. Skill 加载方式（如实记录）

- native load：**失败**。`skill("mygal-storyboard-review")` 返回
  `Error: skill "mygal-storyboard-review" is unknown or no longer available`。
- read fallback（未同时声称 native load 成功）：
  - `.agents/skills/mygal-storyboard-review/SKILL.md`（15 行），sha256 `918b8bf916c5092fd1de54d5a40183f14d677592132bbc0eb620e24b167c83a9`
  - `.agents/skills/mygal-storyboard-review/references/report.md`（25 行），sha256 `850f2091b969d226c1f012f46a90a28c54352a29e75496842d7f421673a751e9`
- 其它读取：候选 7 文件 + review-1；冻结源 `.local/inputs/SC002.yaml`；注册表 `.local/inputs/{capabilities.yaml,assets.md,characters.md}`；M21 夹具 `evaluations/m21/fixtures/scene.yaml`（仅核对 `source_script` 约定）；工具 `evaluations/m21/tools/{m21.py,asset_diff.py}`；check2 与 native2 证据。
- 禁读边界：未读 M20/M19 分镜、候选或评分；未打开 `.local/v2-*`、`.local/control-review`、`.local/m21-blind*` 等（仅 `ls` 见目录名）。M20 runtime venv 仅作 Python 解释器运行 check 与 PIL/asset_diff（工具，不读其评测内容）。
- 写入：仅本文件；另生成临时检查目录 `.local/sc002-review2-check/`（checker 输出，不影响候选）。

## 1. 结论摘要

- **总体结论：通过（无需再修订）。**
- **计数（本次复审后未关闭）：Blocker 0 / Major 0 / Minor 1 / Note 6。**
- 已关闭 3 条：**REV-001（Major）已解决**（L014 笑、L015 全程 NEUTRAL）；**REV-002（Minor）已解决**（动画记录统一为 1 处 close_up）；**REV-003（Minor）已解决**（候选含 state_trace.csv，53 行，且 hash 入 run.json）。
- **无残留阻断**：无 Blocker/Major。新问题 2 条（1 Minor 记录项 + 1 Note 时间戳），均不影响候选演出内容。
- 设计/状态/控制流：35/35 行逐字一致、顺序一致、说话者 0 错配；1 条可玩路径、52 项检查、0 diagnostics；11 镜、52 事件、10 表情、1 动画、1 BGM、0 SFX。
- 实机：path1 35/35 断言 `pass: true`；35 帧对应当前修订后工程（native rpy 与 build2 rpy 同 sha256；build2/check2 检查输出与候选副本同 sha256）。
- 素材/需求 Note（REV-004–REV-008）按本轮约定**记录但不要求候选修复**；素材未修复前相关表情切换镜头与桌面戏不计“视觉通过”。
- 未给审美评分（作者决定）。

## 2. REV-001 复核：L014 笑、L015 全程 NEUTRAL —— 已解决

### 2.1 设计/状态层

- `scene.yaml` SH05：`expression A→SMILE anchor=SC002_L014` 位于 `dialogue SC002_L014` 之前（58–63 行）；SH06：`expression A→NEUTRAL anchor=SC002_L015` 位于 `narration SC002_L015` 之前（68–73 行）。
- `state_trace.csv`（及 `.local/sc002-check2/trace.jsonl`）：
  - 22–23 行（L014）：expression / dialogue 快照 A=`SPR_TEST_A_CASUAL_SMILE`（smile）；
  - 24–25 行（L015）：expression / narration 快照 A=`SPR_TEST_A_CASUAL_NEUTRAL`（neutral）。
- 生成 `.rpy` 顺序：`lin "我以为它被我弄丢了。"`(L013) → `show …neutral at m21_close_up(0.2)` → `pause 0.52` → `show …neutral at m21_idle(0.2)` → `show …smile` → `zhou "在桌上，我捡起来的。"`(L014) → `show …neutral` → `"她把卡翻过来…我小声叹了口气…"`(L015) → `zhou "你自己来。擦轻点。"`(L016)。
- 即 review-1 建议的 (a) 方案：笑随 B 的台词出现（L014 帧可见），L015 say 之前最后一条 A 表情事件为 neutral，叹气行不再同屏笑脸。

### 2.2 实机层（`read_image` + 像素差分）

- 实际查看 `.local/sc002-native2/v1/frames/v1-p1-SC002_L014.png`：A（左，CHR_TEST_A）**微笑**；`_L015.png`：A **neutral（闭嘴、无笑）**；`_L016.png`：A neutral。
- 机械差分（A 区裁剪 x349–755、y<795；同 DAY 背景，文本框在 y≈795 以下已排除；`L005↔L006` 同状态异文本对照为 0）：

| 对比 | A 区变化像素 | 判读 |
| --- | --- | --- |
| L013 ↔ L015 | **0** | L015 A 与 L013 neutral 帧逐像素相同 |
| L014 ↔ L015 | **123,388** | L014 笑 vs L015 neutral |
| L014 ↔ L023 | **0** | L014 A 与已知笑帧 L023 逐像素相同 |
| L015 ↔ L023 | **123,388** | L015 不是笑帧 |
| L015 ↔ L016 | **0** | L016 仍 neutral |
| B 区 L014 ↔ L015 | **0** | B 全程 neutral，未受牵连 |

- `path1.log` 每行 M21_STAGE：L014 `chr_test_a.image=m21_spr_test_a_casual_smile`，L015/L016 `…neutral`，均 `zoom=1.0`、`pass=true`。
- 动画复位：L014 A 区与 L023（动画结束后的常规 idle 笑帧）**逐像素相同**，且 M21_STAGE `zoom=1.0`，说明 close_up 已复位、无残留缩放；L013（动画前）与 L015 同为 neutral 且逐像素相同，亦支持复位。
- 结论：**REV-001 已解决**。L015 帧 A=NEUTRAL 由设计（scene.yaml 事件序）、状态轨迹、生成脚本、实机日志、实际帧像素五重证据互证；未引入连带问题（其余 9 处表情行状态见 §4.3）。

## 3. REV-002 / REV-003 复核 —— 均已解决

### 3.1 REV-002（动画记录多报 1 处 close_up）

| 来源 | 动画记录 |
| --- | --- |
| `scene.yaml` | animation 事件 1 条（`close_up` @ L013，CHR_TEST_A，53–57 行） |
| `trace.jsonl` / `state_trace.csv` | animation 事件 1 条（全局仅 `close_up`） |
| 生成 `.rpy` | 1 处 `at m21_close_up(0.2)` + `pause 0.52` |
| `run.json` | `result.animations=1`、`animation_ids=["close_up@SC002_L013(CHR_TEST_A)"]` |
| `emotional-beats.md` | 52 行“只有一处 `close_up`” |
| `notes.md` | 33 行“一处 `close_up`（L013 A）…其余 34 行静态” |

六处一致；候选交付文档已无“两处 / 2 处 close_up”表述（仅原审 review-1 保留历史措辞）。**REV-002 已解决。**

### 3.2 REV-003（候选缺 state_trace.csv）

- `evaluations/m21/SC002/v2/state_trace.csv` 存在：53 行（52 事件 + 表头），sha256 `16136a83e7466ec7a5358525cc38a3e0c228ec033150b78e7096abe9575aa917`。
- 与 `.local/sc002-check2/state_trace.csv`、`.local/sc002-build2/review/SC002/state_trace.csv`、本审查独立复跑 `.local/sc002-review2-check/state_trace.csv` **同 sha256**；`run.json.outputs.state_trace.csv` 记录同一 hash。**REV-003 已解决。**

## 4. 设计独立复核（源稿 → 分镜 → 状态）

### 4.1 覆盖、逐字、说话者、控制流

- 独立脚本比对 `.local/inputs/SC002.yaml`（sha256 `5fcb0079…`，35 行）与生成 `.rpy` 35 条 say：数量 35/35、顺序一致、逐字 0 差异；A→`lin`、B→`zhou` 0 错配；narration/dialogue 类型一致。
- 段结构：`sc002_intro`（26 行）→ `sc002_end`（9 行）；`sc002_intro` 末事件 `jump: sc002_end`（与源 `next` 一致），`sc002_end` 由引擎 `return` 收束；无 `choice`（源无选项）→ 1 条可玩路径（trace route 仅 `("entry",)`）。
- 检查器：`.local/sc002-check2/summary.json` = `{"scene":"SC002","paths":1,"checks":52,"diagnostics":[]}`；候选 `storyboard.md` 与 check2 产出逐字相同（sha256 `84f04c3d44dd8dc399dd36c90cffe6f2c375e250aaaae49a6fd7cfeabe3d07ed`）。
- 本审查独立复跑 check（候选 `scene.yaml` → `.local/sc002-review2-check`）：stdout `Playable paths: 1` / `Recorded fallbacks/deduplications: 0`，summary 同 1/52/0，四个产出文件与 check2 同 sha256 → 候选与检查器无漂移。
- 事件计数（trace 52 条）：background 2、music 1、show_character 2、expression 10、animation 1、dialogue 20、narration 15、jump 1；与 `run.json.result`（shots 11、events 52、expressions 10、animations 1、music_triggers 1、sfx 0）一致。

### 4.2 输入/输出 hash 与记录

- 9 个输入 hash 实测与 `run.json.inputs` 逐项一致（SC002.yaml、characters.md、writing_style.md、shared-context.md、capabilities.yaml、assets.md、A/B_expressions.png、backgrounds.png）。
- 6 个候选输出 hash 实测与 `run.json.outputs` 逐项一致（scene `d5b3e4e8…`、storyboard `84f04c3d…`、state_trace `16136a83…`、emotional-beats `785e54ba…`、asset_requests `50557797…`、notes `ed08bc50…`；run.json 自哈希按设计为 `not_self_hashed`）。
- 素材约束：使用 8 个已注册 ID（2 背景、5 立绘、1 BGM），未用 `SFX_TEST_TAPE/RAIN`（刻意停用，理由记录）；无未注册素材/效果；所用事件类型均在 `capabilities.yaml` 注册；`close_up` 在注册动画内。

### 4.3 10 处表情事件 ↔ 首次可见帧（修订后）

| # | 事件 | 锚行 | 首次可见帧 | 判定 |
| --- | --- | --- | --- | --- |
| 1 | B→UNEASY（15–19） | L002 | L002 | 有据（“边要翘”） |
| 2 | B→NEUTRAL（26–30） | L003 | L004 | 动作后续行，无冲突 |
| 3 | A→SMILE（58–63） | L014 | **L014** | 已修订：笑随 B 台词出现，无冲突 |
| 4 | A→NEUTRAL（68–73） | L015 | **L015** | 已修订：叹气行全程 neutral |
| 5 | A→SMILE（89–93） | L023 | L023 | 有据（自嘲推让） |
| 6 | B→SMILE（97–101） | L025 | L026 | 动作后续行，无冲突 |
| 7 | A→NEUTRAL（109–113） | L027 | L027 | 有据（换场） |
| 8 | B→NEUTRAL（114–118） | L027 | L027 | 有据（收回浅笑） |
| 9 | A→SMILE（131–135） | L031 | L031 | 有据（期待） |
| 10 | B→SMILE（139–143） | L034 | L034 | 有据（放心） |

- 仍有两处“事件排在锚行之后”（#2、#6）生效晚一行，但与文本无冲突（review-1 已记录，本次复核维持不列缺陷）。
- 站位/几何：A `left` xalign 0.2（可见 bounds 349–754），B `right` 0.8（1216–1555）；水平间隙 462 px，无重叠；bottom_anchor 1.0、zoom 1.0、offset 0、alpha 1.0、z 1/2；L001–L035 全程在场，无 hide/position/move_center。
- 背景 DAY L001–L026 → NIGHT L027 起（`dissolve`），换景保留角色；BGM `BGM_TEST_DAILY` 单次触发（fadein 0.3）跨段延续、无 stop_music；无 SFX、无 CG、无未注册资产。

## 5. 实机复核（path1，35 帧）

### 5.1 运行与构建一致性

- `lint.log`：Ren'Py 8.6.2.26112614；35 dialogue blocks、0 menus、14 images、11 screens；无 error/warning。
- `path1.log`：35 条 M21_STAGE 断言 **35/35 `pass: true`**、0 fail；逐行 x/y/zoom/alpha/z/背景/音乐与期望一致（zoom 恒 1.0）。
- `frames/`：35 张（L001–L035 无缺号、无重复），均 1920×1080，mtime 12:13（修订后）。
- 构建链：`.local/sc002-native2/v1/project/game/generated/SC002.rpy` 与 `.local/sc002-build2/project/game/generated/SC002.rpy` 同 sha256 `b75d35d29bd5eaab8f4282dafe83b9fa1147d90ff5ae0ac94081b9bc6847b240`；build2 review 的 summary/storyboard/state_trace/trace 与 check2、候选副本同 hash → 实机帧对应的就是修订后候选，不是旧版。
- `path2.log` / `save.log` / `load.log` / `preferences_rollback.log`：均 `KeyError: No test cases match the provided filters: ['m21.v1_…']`（SC001 固定套件），按任务约定**不据此判失败**；`saves/` 只有 persistent/tokens/backups，无存档槽 → SC002 存档/读档仍未取证（见 §8）。

### 5.2 实际查看帧（11 张，`read_image`）

查看：`L001、L013、L014、L015、L016、L025、L026、L027、L030、L034、L035`（任务指定的 L013/L014/L015/L016/L025/L026/L030 全覆盖）。

- **L015：A=NEUTRAL**（目视 + §2.2 差分：与 L013 neutral 帧 0、与 L023 smile 帧 123,388）；`L014` A=SMILE；`L016` neutral。
- L025 B=NEUTRAL、L026 B=SMILE；L030 两人 NEUTRAL；L027 换 NIGHT 背景、两人 NEUTRAL；L034 两人 SMILE。
- **无立绘重叠、出界、遮脸、隐式跳位**；换表情不改 slot/scale/z/offset；另一角色区域差分为 0（B 区 L014↔L015=0、A 区 L025↔L026=0、A 区 L029↔L030=0）。
- L014↔L023 A 区逐像素相同 → close_up 复位无残留；L015↔L016 全局 y<795 差分为 0 → 无动作残留。
- 已知素材问题肉眼可见且与 AR02 记录一致：B 的笑脸变体风衣由 neutral 的单排束带款变为双排扣款（L025 vs L026/L034）；A 笑/neutral 切换带全身衣物像素变化。按约定归素材层 Note（REV-004）。
- 无新视觉问题：修订只调换 A 的表情事件顺序，帧差异仅限 L014/L015 的 A 表情及其素材差分。

## 6. 问题单（本次复审）

### 6.1 已关闭

- **REV-001（Major）已关闭**：L015 全程 A=NEUTRAL，见 §2。
- **REV-002（Minor）已关闭**：动画记录 1 处 close_up，六处一致，见 §3.1。
- **REV-003（Minor）已关闭**：候选含 state_trace.csv（53 行）且 hash 入 run.json，见 §3.2。

### 6.2 新问题

## Minor · REV-009 · 交付记录仍把修订前检查目录指为当前检查输出

位置  ROUTE_COMMON / — / 交付记录（run.json boundaries、notes.md）
证据  `run.json` 184 行 `"writes"` 写 “`.local/sc002-check/` 为检查命令要求的输出目录”；`notes.md` 63 行同样写 `.local/sc002-check/`。但 `run.json` 88 行 check.command 为 `--out .local/sc002-check2`，95/103/105 行 summary_path/storyboard_source/state_trace_source 全部指向 `.local/sc002-check2`。`.local/sc002-check/` 是修订前（mtime 12:01）产物：其 trace L015 narration 快照 A=`SPR_TEST_A_CASUAL_SMILE`（即 REV-001 的旧缺陷状态）；修订后输出在 `.local/sc002-check2/`（12:11–12:12，L015 A=neutral）。
影响  复审/归档若按 boundaries 去 `.local/sc002-check/` 取证，会读到修订前轨迹，可能误判 L015 仍是笑脸；交付记录与实际检查输出不一致。
修改要求  把两处目录名改为 `.local/sc002-check2`，或明确写“check=修订前历史产物、check2=当前输出”；验收：候选记录中不再把 `.local/sc002-check/` 单独指为当前输出，`grep sc002-check` 两文件一致；演出文件无需改动。
责任层  设计（交付记录）；转换/渲染无错。
依据  文件对照 + 机械证据（旧轨迹 L015=smile vs 新轨迹 neutral）。
复审  重 grep `sc002-check`；比对候选 `state_trace.csv` 与 `.local/sc002-check2/state_trace.csv` 的 sha256。

## Note · REV-010 · run.json 时间戳未覆盖 REV-001 修订与重跑

位置  ROUTE_COMMON / — / 交付记录
证据  `run.json` `timestamps.finished_at=2026-12-05T12:02:55+08:00`、`approx_duration_seconds=194`；但修订后 `scene.yaml` mtime 12:11:49、state_trace/storyboard 12:12:02、emotional-beats 12:12:17、notes 12:12:19、run.json 12:12:29，check2 输出 12:11–12:12；`revisions` 数组无时间字段。
影响  不影响内容与验收；按 `finished_at` 会把“完成”读在修订/重跑之前约 9 分钟，归档可追溯性略弱。
修改要求  可选：增加 `revised_at` / `checked_at`，或注明 finished_at 为“首版完成”，并记录修订与重跑时间。
责任层  设计（交付记录）
依据  文件 mtime 与记录对照
复审  对照 mtime 与 run.json 时间字段。

### 6.3 遗留未关闭 Note（与 review-1 同，按约定本轮不要求候选修复）

## Note · REV-004 · 表情素材整身/服装差分（AR02，素材层）

位置  path1 / L001→L002、L014→L015、L025→L026、L030→L034 / SH01–SH11
证据  本次用 `evaluations/m21/tools/asset_diff.py` 复现 review-1 数字：`alpha_mask_identical=true`（三组 alpha 轮廓与 neutral 完全一致），`changed_visible_rgb_pixels`：A_SMILE **231,662**、B_UNEASY **195,272**、B_SMILE **195,283**；帧差分（y<795）A 区 L014↔L015 **123,388**、B 区 L025↔L026 **108,335**。肉眼 L025 vs L026：B 风衣由单排束带款变双排扣款。
影响  换表情像换装/身体变化，B 的笑脸变体最明显；与“expression 只换脸图、不改几何与身体”的规则不符。
修改要求  按 AR02 修素材（同底、同姿势、仅脸部像素变化）；本轮不要求候选改图；修复前这些切换镜头不计“视觉通过”。
责任层  素材
依据  画面证据 + 机械像素差分
复审  素材修复后重看 L001/L002、L014/L015、L025/L026、L030/L034。

## Note · REV-005 · 桌面道具/坐姿缺失，“整理借书卡”动作全靠旁白（AR04/AR06，素材层）

位置  path1 / L001–L035 / SH01–SH11
证据  L001/L030/L035 实际帧：两人全程站姿全身立绘，画面无桌面道具；旁白含推卡、抹平、写字、擦橡皮、递橡皮、束卡、提借阅袋等动作；scene.yaml 无道具/CG 事件。
影响  卡片戏的可视信息缺失，结尾空卡物证不可见；属已登记素材缺口。
修改要求  记录 AR04/AR06；本轮不要求新增素材；补坐姿/道具后复看 L011–L018、L026–L035。
责任层  素材（设计已按缺口静态降级）
依据  剧本与画面证据
复审  素材到位后检查道具连戏与桌面动作。

## Note · REV-006 · A 缺“尴尬/自责”表情（AR01，素材层）

位置  path1 / L009、L010、L013、L015 / SH04–SH06
证据  实际帧 L010/L013/L015 A=NEUTRAL；AR01 登记 uneasy 缺失；emotional-beats 第 5 条已记录。
影响  自责/尴尬由台词与中性脸承担，情绪浓度低于文本。
修改要求  记录 AR01；本轮不要求；素材补齐后复看 L009–L015。
责任层  素材
依据  画面证据
复审  素材修复后检查 A 尴尬/自责是否可读。

## Note · REV-007 · 傍晚背景用夜间版近似（AR03，素材层）

位置  path1 / L027、L030、L035 / SH09、SH11
证据  帧 L027/L030/L035 为 `BG_TEST_ROOM_NIGHT`；源稿 L027“窗外已经发灰”、L035“窗玻璃上映出两盏灯”；无 dusk 素材（AR03）。
影响  傍晚→深夜过渡近似，“两盏灯映窗玻璃”不可见。
修改要求  记录 AR03；本轮不要求；补 dusk 素材后复看 L027/L035 与 dissolve 中段。
责任层  素材
依据  剧本与画面证据
复审  素材修复后检查 L027 背景与灯影。

## Note · REV-008 · L027“钟敲了一下”仍未登记音效需求（AR05，设计需求完整性）

位置  path1 / L027 / SH09
证据  源稿 L027 明确“钟敲了一下”；scene.yaml 无 sound/sfx 事件；path1 无 sfx 通道；本次复核 `asset_requests.yaml` AR05 的 needed_for_lines 仍只含 L001/L011/L017/L030，未含 L027。
影响  时间提示只由文字承担，不影响可读性。
修改要求  可继续静态降级；建议 AR05 补记 bell/chime（0.2–1.5s，温和）；本轮不要求执行。
责任层  设计（需求完整性）
依据  剧本证据
复审  检查 AR05 是否覆盖 L027；不实现则文档保持静态说明。

## 7. 已核对无问题的硬错误清单

- 立绘重叠：无（462 px 水平间隙）。
- 出界：无（A 349–754 / B 1216–1555，均在 1920×1080 内）。
- 遮脸：无（文本框只覆盖立绘下段，固定 UI，不遮脸）。
- 隐式跳位 / 动画残留：无（x/y/zoom/offset/alpha/z 恒定；L014 与 L023 笑帧逐像素相同，zoom 1.0）。
- 角色/素材错配：无（35/35 说话者与 A/B 映射 0 错配；A/B 区域互不串图）。
- 错误在场：无（两人 L001–L035 全程在场，无 hide/position）。
- 分支串场：无（无选项、单路径；`jump → return` 正确；trace 仅 entry）。
- 漏改对白 / 冻结文字漂移：无（35/35 逐字、顺序、说话者一致）。
- 缺素材却执行：无（未引用未注册素材/效果；无道具/CG/SFX 事件）。
- 唯一演出源漂移：无（候选 storyboard = 检查器输出；候选 state_trace = 检查器输出；native rpy = build2 rpy；check2/build2/native2 与候选同 hash 链）。

## 8. 限制与未检验（证据缺口）

1. **close_up 无动作中帧**：harness 只在每行铺帧，L013 在动画前、L014 在复位后，无法目视 0.26+0.26 s 推近的中段；机械复位（L014 与 L023 逐像素相同、zoom 1.0）成立，视觉强调效果仍未验证。
2. **dissolve 无中段帧**：只有 L026（DAY）与 L027（NIGHT）端点帧，未见过渡中段。
3. **未实听**：BGM 只有日志中的 playing 路径与每行 expected_music 匹配；无音频试听，无法判断响度/时机；本场无 SFX。
4. **SC002 无存档/读档/回滚/自动快进证据**：四个日志均为固定套件过滤器 `KeyError`；`saves/` 无存档槽。按任务约定不据此判失败，但 SC002 读档仍未取证。
5. **单路线**：SC002 无选项，path1 即全路径；不覆盖分支汇合（本场无分支）。
6. **素材层限制**：AR01/AR02/AR03/AR04/AR06 未修复前，L002、L014/L015、L023、L025/L026、L031–L035 的表情切换与全片桌面戏不得宣称“视觉通过”；AR05/REV-008 未决。
7. **实机证据来源**：native2/build2/check2 为本次复审前由外部实机套件生成（mtime 12:11–12:13，晚于候选文档 12:12）；候选 run.json 的“未实机”描述仍是创作会话自述，本复审以 native2 帧与日志为准，不依赖候选自述。
8. **`source_script` 约定路径**：`scene.yaml` 的 `source_script: story/fixtures/scripts/SC002.yaml` 在本 worktree 不存在（与 `evaluations/m21/fixtures/scene.yaml` 的约定一致）；实际冻结源为 `.local/inputs/SC002.yaml`（hash 已记录），按约定路径处理，未判为缺陷。
9. **未做作者审美评分**；未对静态日常的自然度、节奏、表演审美作结论。

## 9. 复审建议（最小操作）

1. 修 REV-009：改 `run.json` boundaries 与 `notes.md` 的旧检查目录名（无需重跑、无需重建）。
2. 可选补 REV-010：在 run.json 记录修订/重跑时间。
3. 素材/需求关闭后重看：AR02 修复后重看 L001/L002、L014/L015、L025/L026、L030/L034；AR01 修复后 L009–L015；AR03 修复后 L027/L035；AR04/AR06 到位后 L011–L018、L026–L035；AR05 决策后补 L027 钟声。
4. 补 close_up 与 dissolve 中段帧/录屏；如 M21 验收仍要求，补 SC002 存档/读档用例。
5. 结论：REV-001/002/003 已关闭，无 Blocker/Major，可进入下一环节；REV-009（记录）建议归档前修正，REV-004–REV-008 与 REV-010 记录在案。
