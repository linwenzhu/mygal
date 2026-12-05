# SC001 V2 独立复审（review-2，修订后）

- 审查对象：`evaluations/m21/SC001/v2/` 修订后候选（`scene.yaml` / `storyboard.md` / `state_trace.csv` / `run.json` / `notes.md` / `emotional-beats.md` / `asset_requests.yaml`），对照 `scene-round1.yaml` 与 `review-1.md`
- 固定交付 worktree：`/Users/Admin1/Projects/mygal/.local/m21/codex`，commit `b379fb7e07acc1bf68686071749b81969a1cd38e`（`git status` 仅显示 `evaluations/m21/SC001/`、`evaluations/m21/SC002/` 未跟踪，工作树无已跟踪文件改动）
- 复审时间：2026-12-05T12:02–12:06 (+08:00)
- 复审方式：独立会话、只读。未修改候选/工具/技能/实机工程；未读 M19/M20 内容、未读任何评分或其他候选；未联网。
- 本报告不包含审美评分，也不替作者做接受/拒绝决定。

## 0. 审查 Skill 加载记录（native 失败，使用显式读取 fallback）

| 项 | 记录 |
| --- | --- |
| native load | 调用 `skill` 工具，参数 `mygal-storyboard-review`；**失败**：`Error: skill "mygal-storyboard-review" is unknown or no longer available`（2026-12-05T12:02+08:00；本会话可用 Skill 目录中无此项）。失败后未重试，未声称 native 成功。 |
| fallback | 显式读取安装目录文件，成功：`/Users/Admin1/Projects/mygal/.agents/skills/mygal-storyboard-review/SKILL.md`（sha256 `918b8bf916c5092fd1de54d5a40183f14d677592132bbc0eb620e24b167c83a9`）、`/Users/Admin1/Projects/mygal/.agents/skills/mygal-storyboard-review/references/report.md`（sha256 `850f2091b969d226c1f012f46a90a28c54352a29e75496842d7f421673a751e9`） |

本报告只按 fallback 读到的两份规则文档执行；不存在“两种方式都成功”的声明。

## 1. 实际读取的只读材料与证据

**冻结输入（10 项文件哈希实测与 `run.json`/`input-hashes.json` 一致）**

- `.local/inputs/SC001.yaml`（47 个 line_id、46 条非 choice 文本、1 个 choice）
- `characters.md`、`writing_style.md`、`shared-context.md`、`capabilities.yaml`、`assets.md`
- 预览图 `A_expressions.png`、`B_expressions.png`、`backgrounds.png`（均用 `read_image` 实际查看）
- 实测 sha256 与 `run.json` 的 `inputs[]` 十项逐一相同（SC001.yaml `01ffedcc…f0`、characters `9bece3…1c`、writing_style `394b78…d9`、shared-context `a26dc8…38`、capabilities `fb11b9…45`、assets `1e3532…f4`、A_expressions `6d5f0f…5e`、B_expressions `4df8fe…2e`、backgrounds `8e56c7…9d`、storyboard-schema `4db9d4…6a`）。

**候选（7 个当前产物 + 修订前快照全读）**

- `scene-round1.yaml`（修订前快照）与 `scene.yaml`（修订后）逐行 diff
- `storyboard.md`（106 行，68 事件）、`state_trace.csv`（82 行含表头）、`run.json`、`notes.md`、`emotional-beats.md`、`asset_requests.yaml`

**编译器检查（`.local/v2-review2-check/`，已独立复跑）**

- 目录内 `summary.json` = `{"scene":"SC001","paths":2,"checks":81,"diagnostics":[]}`；`trace.jsonl` 81 行、`"deduplicated": true` 计数 **0**；`state_trace.csv` 81 行数据。
- 用固定 runtime（`/Users/Admin1/Projects/mygal/.local/m20/runtime`）的 venv python 重跑同一条 `m21.py check`，stdout：`Playable paths: 2` / `Recorded fallbacks/deduplications: 0`；输出写到 `/tmp/m21-r2-check`（不落候选目录），`summary.json` 与候选提供的完全一致，`storyboard.md`、`state_trace.csv`、`trace.jsonl` 与 `.local/v2-review2-check/` 三文件 **逐字节相同**（`cmp` 全 SAME）。
- 候选目录 `storyboard.md`、`state_trace.csv` 与 check 输出 `diff -q` 一致（逐字同步属实）。

**修订后真实实机证据（`.local/v2-native-evidence2/v1/`）**

- `path1.log`（stay 线，35/35 assertions PASSED）、`path2.log`（return 线，36/36 PASSED）、`save.log`（2/2）、`load.log`（3/3）、`preferences_rollback.log`（5/5）、`lint.log`
- `frames/` 76 张 PNG（两路线 L001–L047 + 存档/读档/回滚屏）
- Ren'Py `8.6.2.26112614`，macOS arm64。
- 实机工程 `v1/project/game/`：`generated/SC001.rpy`、`native_support.rpy`、`tests.rpy`、`script.rpy`、`transforms.rpy`、`screens.rpy`、`options.rpy`、`log.txt`（用于核对音效顺序、stop_music、断言内容）。

**工具（只运行/核对，不依赖工具自报）**

- `evaluations/m21/tools/m21.py check`（复跑见上）
- `evaluations/m21/tools/asset_diff.py`（跑在固定 runtime 上，得精灵差分口径数据）

**未打开**：`m19-anonymous/**`、`m20-handoff/**` 的内容，任何评分文件，`evaluations/m21/SC002/**`、`.local/sc002-check/**`、`.local/control-review/**`。仅在核对输入完整性时读到 `input-hashes.json` 顶层条目中的文件名与 sha256（未读内容）。

## 2. 授权改动核对（修订只改了授权项：逐字段确认）

### 2.1 `scene-round1.yaml` → `scene.yaml` 的完整 diff：3 处，均在授权范围

```text
SH03: - narration L019          →  + sound SFX_TEST_RAIN 前移（RAIN 由 L019 之后移到 L019 之前）
SH03: - sound SFX_TEST_TAPE     →  + sound SFX_TEST_TAPE  前移（按停键由 L023 之后移到 L023 之前）
SH07: + {type: stop_music}      （追加在 L047 之后、段末之前）
```

- `scene.yaml:57-59`：`sound TAPE` → `sound RAIN` → `narration L019`；`scene.yaml:64-65`：`sound TAPE` → `narration L023`；`scene.yaml:139`：`{type: stop_music}`。
- 除上述 3 处外，两文件其余内容**逐字符相同**（`diff -u` 只有这 3 个 hunk，无行尾/空行噪声）。

### 2.2 逐字段不变量（独立脚本核对，不依赖候选自报）

| 检查 | 结果 | 方法/证据 |
| --- | --- | --- |
| 表情事件 | **未变**：8 个 `expression`（L007/L012/L026/L033/L037/L040/L043/L044）的 character_id / asset_id / anchor_line_id / reason 全部与 round1 相同 | 逐字段比较：把 `sound`/`stop_music` 过滤后，两版事件数组 **完全相等**（Ruby 比较返回 true） |
| 站位 | **未变**：仅 L001 两次 `show_character`（A left / B right），无 position/center/hide 改动 | 同上；`capabilities.yaml:1` 允许 left/center/right，本场仍不用 center |
| 动画 | **未变**：唯一 `step_back`（A @L010）字段相同 | 同上 |
| 对白/旁白 | **未变**：`scene.yaml` 只存 `line_id`，不复制文本；两版生成脚本 `generated/SC001.rpy` 的 46 条文本行（对白/旁白）**逐字相同**（round1/round2 生成脚本 diff 仅 3 处音效/stop_music） | `diff -u .local/v2-build/project/game/generated/SC001.rpy .local/v2-native-evidence2/v1/project/game/generated/SC001.rpy`：只有 3 个 hunk |
| 选项 | **未变**：源稿 `SC001_L016` 两个选项 `SC001_L016_1 → sc001_stay`、`SC001_L016_2 → sc001_return`；scene 只引用 L016，不复制文本/顺序 | 源稿 L65-73 与 `generated/SC001.rpy:28-32` 对照 |
| jump/return | **未变**：两处 `jump target=sc001_end`；末段 `return` | scene 中 jump 仅为 `sc001_end`（2 处） |
| 镜头/分段 | **未变**：7 镜（SH01–SH07），segment 归属与 `emotional_intent` 全部与 round1 相同（Ruby 比较返回 true） | 逐字段比较 |
| 逐行覆盖 | **未变且无重无缺**：stay 路线 entry16+stay11+end8=35；return 路线 entry16+return12+end8=36；与源稿顺序逐项相等（脚本返回 true） | Ruby 按路线拼接源稿 line_id 严格比较 |
| 事件数 | 67 → **68**（只 +1 个 `stop_music`） | 两版事件总数 |
| 声音事件数 | 仍为 **3 个 sound**（TAPE / RAIN / TAPE），素材未变 | 两版 sound 事件列表 |

### 2.3 元数据改动核对

| 文件 | 实际改动 | 授权核对 |
| --- | --- | --- |
| `run.json` | `design.source_text_items` 48→46（与 lint 46 dialogue blocks 一致）；`events_total` 67→68；新增 `revision` 块；`outputs[]`/`validation` 哈希与数字按新产物更新 | 属 review-1 REV-009 要求的数字更正 + 修订记录，**授权范围内**；实测其 6 个输出 sha256 与磁盘一致（见下） |
| `notes.md` | 末尾追加「修订记录（review-1 → revision_round 1）」5 行 | 修订记录，授权范围内 |
| `storyboard.md` / `state_trace.csv` | 由同一条 `m21.py check` 重新生成（与 check 输出逐字一致） | 授权改动的必然重生成 |
| `emotional-beats.md` | **未变**（mtime 11:50，早于修订）；第 3 行仍为「47 行 / 48 文本项」 | review-1 REV-009 只改了一半（见 REV-009R） |
| `asset_requests.yaml` | **未变**（mtime 11:51）；无表情差分返工需求条目 | 见 REV-002R 的登记缺口 |

补充核对：`run.json` 的 6 个 `outputs[].sha256` 与磁盘实测逐一相同（emotional-beats `4174de6b…`、scene `db92eb6c…`、storyboard `26865c1c…`、asset_requests `8b7627cf…`、notes `38da1afb…`、state_trace `27a7f515…`）。

**结论：修订只动了 review-1 授权的音效锚点（2 处）+ stop_music（1 处）+ 相关元数据/重生成产物；表情、站位、动画、对白、选项、jump、镜头划分逐字段未变。未发现越权改动。**

## 3. 编译器与实机复核

### 3.1 编译器（复跑）

- 独立复跑结果：`paths=2 / checks=81 / diagnostics=[]`（与候选 `summary.json` 完全一致），`fallbacks/deduplications=0`。
- `storyboard.md` 68 个事件；`state_trace.csv` 81 行数据；`trace.jsonl` 81 行、deduplicated true 计数 0。
- 只能确认结构性检查通过；不能据此推断演出质量。

### 3.2 实机两路线 / 存读档 / 回滚 / lint

| 项目 | 结果 | 证据 |
| --- | --- | --- |
| path1（stay 线） | **PASSED**，35 assertions | `path1.log` 末段 |
| path2（return 线） | **PASSED**，36 assertions | `path2.log` 末段 |
| save → load | **PASSED**（2 + 3 assertions；读档回 choice 屏，状态 day/B uneasy/BGM 正确；随后可进 return 线） | `save.log`、`load.log`、`frames/v1-loaded-menu.png`、`v1-loaded-return.png` |
| preferences + rollback | **PASSED**（5 assertions；跨 choice 回滚后进入 return 线，状态正确） | `preferences_rollback.log`、`frames/v1-rollback-menu.png`、`v1-rollback-return.png` |
| lint | 46 dialogue blocks、1 menus、14 images、11 screens；无错误 | `lint.log`（Ren'Py 8.6.2.26112614） |
| 同源一致性 | 两轮实机工程的 `script.rpy`/`tests.rpy`/`native_support.rpy`/`transforms.rpy`/`characters.rpy`/`screens.rpy`/`options.rpy`/`generated/assets.rpy`/`generated/m21_resources.rpy` **逐字节相同**；唯一差异是 `generated/SC001.rpy` 的 3 处授权改动 | `cmp` 全 SAME |

### 3.3 音效顺序与 stop_music 的实际轨迹

**（a）修订后生成脚本（真实执行对象）已确认顺序**

- `generated/SC001.rpy:37-39`：`play m21_fx_sfx_test_tape …` → `play m21_fx_sfx_test_rain …` → L019 文本；即按放键声与雨声都在 **L019 显示前**开始。
- `generated/SC001.rpy:43-45`：`pause 3` → `play m21_fx_sfx_test_tape …` → L023 文本；按停键在 **L023 显示前**响。
- `generated/SC001.rpy:66-68`：L047 文本 → `stop music` → `return`；两路线汇合段同一处执行。

**（b）编译器状态轨迹（静态模型）**

- `state_trace.csv:27` `sound TAPE` → `:28` `sound RAIN` → `:29` `narration L019`；`:33` `pause 3` → `:34` `sound TAPE` → `:35` `narration L023`。即 review-1 指出的“晚一行”在模型上已修正。
- `state_trace.csv:54`（stay 汇合）与 `:82`（return 汇合）为 `stop_music`，两行 `music` 列为空；其余行 music 为 `BGM_TEST_DAILY`。两路线均有该事件，归属 SH07 正确。

**（c）素材实际时长（独立用 `afinfo` 测）**

- `sfx_test_rain-…opus` = **2.5065s**；`sfx_test_tape-…wav` = **0.2200s**；`bgm_test_daily-…opus` = **44.2565s**（与 `assets.md` 一致）。

**（d）运行期音频证据缺口（重要限制，非候选缺陷）**

- `native_support.rpy:73-77` 定义了 `m21_sound_control()`（打印 `M21_SOUND` 并断言两个 FX 通道同时在放），但 `tests.rpy` 全文**没有任何调用**；`path1.log`/`path2.log`/`save.log`/`load.log`/`preferences_rollback.log`/`project/log.txt` 中 **无一条 `M21_SOUND`**；本轮证据集也**无音频采集/录屏**。
- 因此：音效“顺序”由 YAML 事件序 + 生成脚本 + 静态 trace 三方一致确认，可信；但“播放时刻是否真的落在 L019/L023”“雨声在 L022/3 秒停顿内是否还在”“主菜单是否真的静音”**没有运行期听感或通道断言证据**（见 REV-011、REV-012）。

## 4. 画面复核

### 4.1 帧非回归（强证据）

对照上一轮同源实机证据 `.local/v2-native-evidence/v1/frames/`：**76/76 张 PNG 逐字节相同**（`cmp` 全部 SAME，diff=0/missing=0）。说明修订未改变任何画面；本轮的画帧结论与上一轮相同，且不是“错用旧帧”（证据2工程的 `generated/SC001.rpy` 确为修订后脚本）。

### 4.2 实际用 `read_image` 查看的 12 张关键帧（均为 `v1-*.png`，sha256 前 8 位实测）

1. `v1-p1-SC001_L001.png`（b0afaeaa）开场全景
2. `v1-p1-SC001_L010.png`（968944c4）step_back 后
3. `v1-p1-SC001_L016.png`（e34beb80）choice 屏
4. `v1-p1-SC001_L019.png`（fcaf8458）stay 听雨起点
5. `v1-p1-SC001_L023.png`（b375df24）按停/只剩钟声
6. `v1-p1-SC001_L026.png`（f5439f7c）stay B smile“谢谢”
7. `v1-p1-SC001_L040.png`（e107304c）夜景汇合起点
8. `v1-p1-SC001_L044.png`（59ebe910）A smile + B smile“好。下次见。”
9. `v1-p1-SC001_L047.png`（fa6dd039）结尾
10. `v1-p2-SC001_L030.png`（b040870d）return 拇指盖标签
11. `v1-p2-SC001_L033.png`（813ae5df）return B neutral“我把这里补清楚。”
12. `v1-p2-SC001_L037.png`（799472da）return B smile“这回能认出来了。”

另实际查看预览：`A_expressions.png`、`B_expressions.png`、`backgrounds.png`。

### 4.3 硬错误核对结果

**立绘重叠 0；出界 0；遮脸 0；跳位 0；错人 0；错误在场 0；分支串场 0；动画未复位 0。**

- 两人始终 left(0.2)/right(0.8) 分列；可见外框 A [349,322,754,1080]、B [1216,320,1555,1080]，中缝约 462px，不相交（trace bounds 与实帧一致）。
- L010 帧上 A 保持 zoom=1.0/xoffset=0（`path1.log` L010 行亦为 zoom 1.0、xoffset 0.0），无缩小/位移残留。
- L040 夜色 dissolve 后两路线同帧；实测两路线 L040、L047 的 A/B 立绘区像素差 **0**。
- L016 选项屏：选项框仍轻压两侧发缘（A 右发梢、B 左发绺），未压脸——与 review-1 REV-006 相同，属固定测试 UI（carried）。
- 表情切换可见：见 4.4，属素材层问题（REV-002R）。

### 4.4 表情切换与差分（独立测量）

| 测量 | 结果 |
| --- | --- |
| 精灵 alpha 外框 | A：neutral 与 smile 均 `(65,2,470,760)`；B：neutral/uneasy/smile 均 `(80,0,419,760)`；**alpha 通道差异 0 px**（无轮廓/锚点跳变） |
| 仓库工具 `asset_diff.py` | A neutral↔smile `changed_visible_rgb_pixels=231,662`；B neutral↔uneasy `195,272`；B neutral↔smile `195,283`；`alpha_mask_identical=true` |
| 我的独立像素统计 | A neutral↔smile 可见 RGB 差 231,662 px（跨 y2–759）；B neutral↔uneasy 195,272（y0–759）；B uneasy↔smile 195,356（y0–759） |
| 实机帧：B neutral→uneasy（L007→L012） | B 区域（x1180–1600, y280–760）差 **98,208 px**，其中脸部带 y280–430 仅 18,549、脸部以下 79,659 |
| 实机帧：A neutral→smile（L042→L043） | A 区域差 **108,119 px**，其中脸部带 21,506、脸部以下 86,613 |
| 对照：同表情相邻句（B L019→L020、A L041→L042） | 对应立绘区 **0 px** |
| 对照：两路线汇合（L040、L047） | A/B 区 **0 px** |

结论：alpha 外框/锚点一致（不是立绘跳位），但表情切换时 **80% 以上变化像素在脸部以下（衣服/发/身体）**，即“整身重绘”仍在；REV-002 的结论不变。

数值口径差异说明：`review-1.md` 报的 208,838 / 165,521 / 184,520 与仓库工具 `asset_diff.py` 本轮输出（231,662 / 195,272 / 195,283）不一致（口径/笔误待核），但“alpha 外框一致、差异覆盖全身”的定性结论两边一致，不影响本轮判定。

## 5. review-1 两项 Minor 的判定

### 5.1 REV-001（stay 声音事件晚一行 + 单次雨声撑不住“十秒”）→ **部分解决，时长覆盖残留（Minor）**

- **已解决部分**：RAIN 已移到 L019 文本前、按停 TAPE 已移到 L023 文本前；YAML（`scene.yaml:57-59,64-65`）、生成脚本（`generated/SC001.rpy:37-39,43-45`）、状态轨迹（`state_trace.csv:27-29,33-35`）三方一致。“文字说雨声/按停，声音晚一行”的问题在脚本/模型层不再存在。
- **残留部分**：RAIN 仍为**单次 2.5065s**（未重复、未延长；`sound` 事件在 `capabilities.yaml:15` 只有 `asset_id`，无 loop/时长字段）。按事件序，雨声从 L019 显示时开始，2.5065s 后结束；L019 是长句，L020“是雨啊”、L021、L022“听着那阵雨”以及其后 **3 秒 pause** 基本落在雨声结束之后（3 秒停顿内听到雨声需要 L019→L022 四次点击合计 <2.5s，实战几乎不可能）。按停键声虽已提前，但“十秒雨声”仍只剩旁白 + BGM。
- 作者已在 `notes.md:17`、`run.json` `not_addressed` 明说“未延长/重复素材，不保证覆盖”，属**已知取舍**，不是隐瞒。
- 判定：**Minor 残留（REV-001R）**，不阻断。修复与否则由作者按授权决定（可选：在 L022 前再补一次 RAIN，或接受留白；两者都需作者批准“改声音数量/素材”）。

### 5.2 REV-002（表情差分整身重绘）→ **未处理，残留（Minor，素材层）**

- 本轮授权只含音效/stop_music/元数据，**素材冻结，REV-002 未修**；帧与精灵实测均再次确认“整身重绘”（见 4.4）。
- review-1 要求的“最低限度”也没做完：`asset_requests.yaml` 仍只有 AR_SC001_01（A 缺 uneasy）与 AR_SC001_02/03（道具），**没有“表情差分返工”需求条目**；`scene.yaml:6`、`emotional-beats.md:6`、`run.json` `staging` 中“只替换脸图/只换脸图”的说法仍在（与整身重绘的实测不符）。
- 判定：**Minor 残留（REV-002R）**，责任层=素材，不阻断技术验收。
- **“技术通过、表情视觉复验待素材”是否仍允许：允许。** 前提是本 fixture 的定位是技术夹具：结构/机械不变量/两路线/存读档/回滚/lint 已全部通过，表情差分属素材债；若该 fixture 用于正式出片，必须先做素材返工并按“expression 前后仅脸区变化”复验。

### 5.3 review-1 其余 Note 的状态（供对照，不计入本轮新单的主体）

| 原项 | 本轮状态 |
| --- | --- |
| REV-003 A 缺 uneasy | 未变（素材冻结），维持 Note |
| REV-004 道具无素材 | 未变，维持 Note |
| REV-005 L023 缺钟声 SFX | 未变，维持 Note |
| REV-006 choice 叠层压发缘 | 未变（固定测试 UI），维持 Note |
| REV-007 夜景窗读法歧义 | 未变（帧 76/76 相同），维持 Note |
| REV-008 收尾离场无演出 | 未变，维持 Note |
| REV-009 自报 48 文本项 | **部分解决**：`run.json` 已改为 46；`emotional-beats.md:3` 仍为 48 → 残留 Note（REV-009R） |
| REV-010 无 stop_music | **已解决（脚本/轨迹层）**：`scene.yaml:139`、`generated/SC001.rpy:67`、`state_trace.csv:54,82` 均有 `stop_music` 且 music 为空；实机到 `main_menu` 的路径经过该语句。**但无音频采集证明主菜单听感**（见 REV-011 证据缺口） |

## 6. 新问题单

### 6.1 汇总表

| 问题ID | 分级 | 责任层 | route | line_id / shot_id | 证据（文件/帧/状态） | 影响 | 修改要求 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REV-001R | Minor（残留，review-1 改判） | 设计 | stay | SC001_L019–L023 / SC001_SH03 | `scene.yaml:57-65`；`generated/SC001.rpy:37-39,43-45`；`state_trace.csv:27-29,33-35`；`afinfo` 实测 rain=2.5065s、tape=0.22s；`notes.md:17` 自述不保证覆盖 | 雨声锚点已前移到 L019，但单次 2.5s 只够覆盖 L019 长句；L022“听着那阵雨”与其后 3 秒 pause 基本无雨声，“十秒”仍由旁白承担；L020“是雨啊”前后也可能已静音 | 二选一（需作者授权）：(a) 在 L022 前再补一次 `sound SFX_TEST_RAIN`，使 3 秒 pause 内有雨声；(b) 明确接受留白，并在 `notes.md` 写清“雨声只覆盖 L019、L022/停顿靠 BGM/静默”。复验：L019、L022 显示时及 pause 内能听到雨声（需音频证据，见 REV-011） |
| REV-002R | Minor（残留，未处理） | 素材 | both | L007/L012/L026/L033/L037/L040/L043/L044 / SH02–SH07 | 见 §4.4：alpha 外框一致、alpha 差 0 px；`asset_diff.py` A 231,662 / B 195,272 / B 195,283；实机帧 expression 切换时 79,659–86,613 px 差异在脸部以下 | 每次表情切换仍是整身重绘（衣服/发型细节跳变），与 `assets.md` “同一画布/身体”的声明不符；8 次切换各一次可见跳变 | 素材轮返工：同一身体/服装重做差分，只允许脸部像素变化（验收：alpha 外框一致且像素差仅落在脸区；实机 expression 前后脸区外 0 px）。本轮至少补登 1 条素材需求，并把 scene/notes/emotional-beats/run.json 里“只替换脸图”改成“只替换整张精灵，素材差分非仅脸区” |
| REV-009R | Note（残留） | 设计（文档） | — | — | `emotional-beats.md:3` 仍为“47 行 / 48 文本项”；实测源稿 47 个 line_id、46 条非 choice 文本；lint “46 dialogue blocks”；`run.json` 已改 46 | 同一候选中两个文件对覆盖数口径不一致，复核者可能误判 | 改为“47 行 / 46 文本项（另 1 个 choice）”；属低风险文档订正 |
| REV-011 | Note（证据缺口） | 验证（工具用法） | both | L019/L023/L047 / SH03、SH07 + 主菜单 | `native_support.rpy:73-77` 定义 `m21_sound_control()`，`tests.rpy` 无调用；全部 log 与 `project/log.txt` 无 `M21_SOUND`；证据集无音频/录屏 | REV-001R 的“雨声何时结束”、REV-010 的“主菜单是否静音”只有脚本/模型级证据，没有听感或通道断言 | 若要闭环：在 L019、L022、L023 与回主菜单前后调用 `m21_sound_control()`（或 `renpy.music.get_playing` 断言）+ 采集音频；若不做，在复审/交付说明中标注“音频仅脚本级确认” |
| REV-012 | Note（轨迹模型局限） | 工具/轨迹（非候选） | stay | L019–L047 / SH03–SH07 | `state_trace.csv:35,54` 在 L023 及 L047 仍列 `SFX_TEST_RAIN SFX_TEST_TAPE`；模型只有 `sfx_started`、没有时长/结束 | 若把 state_trace 当播放时序，会误判“雨声持续到 L047”；该表不能证明 REV-001R 覆盖问题 | 在 `state_trace`/复审说明中标注 `sfx_started` = “已启动通道集合”，不代表仍在播放；或扩展模型记录时长/结束（工具层改动，不在候选授权） |
| REV-013 | Note（可选，音频收尾） | 设计 | both | SC001_L047 / SC001_SH07 | `scene.yaml:139` `{type: stop_music}` 无 fadeout；`capabilities.yaml:14` `stop_music` 支持 `fadeout`；`generated/SC001.rpy:67` `stop music` | BGM 在 L047 点击后立即硬切；是否可接受属演出取舍，非硬错误 | 若想柔收：改 `{type: stop_music, fadeout: 1.0}` 并复验（需授权）；否则在 notes 标注“有意硬切”。不影响技术通过 |
| REV-014 | Note（文档/复现） | 设计（文档） | — | — | `run.json.validation.command` 的 python 路径 `.local/m20/runtime/.venv/bin/python` 在工作树内不存在（相对路径），按原命令无法复跑；本轮改用绝对路径成功复现 2/81/0。`run.json.deviations` 仍称“未做 Ren'Py native replay / build”，但存在 12:01 的 `.local/v2-native-evidence2/v1/` 且与修订 scene 对应，run.json 未登记该实机复跑 | 复核者按 run.json 会以为无实机证据、且无法按记录复跑 | 更正 command 为可执行路径或注明 cwd；在 run.json 登记 native 复跑（路线/断言数/lint/证据目录）或注明由审查流程提供 |

### 6.2 review-1 遗留 Note（未变，维持）

| 问题ID | 分级 | 责任层 | 摘要 |
| --- | --- | --- | --- |
| REV-003 | Note | 素材 | A 无 uneasy，L004/L006/L010 静态 neutral 降级 |
| REV-004 | Note | 素材/设计 | 磁带/标签两态、盒、袋、录音机、耳机、笔无道具素材，仅旁白承载 |
| REV-005 | Note | 素材 | L023“只剩钟声”无对应 SFX |
| REV-006 | Note | 渲染 | choice 框轻压两侧发缘（固定测试 UI），未压脸 |
| REV-007 | Note | 素材 | 夜景窗“窗外黑了/玻璃映室内灯”读法有歧义 |
| REV-008 | Note | 设计 | L045–L047 写离场/关灯，画面无位移/暗场演出 |

### 6.3 详情（按 `report.md` 模板，仅列本轮新增/改判项）

#### Minor · REV-001R · 雨声锚点已前移，但单次 2.5s 仍覆盖不到 L022 与 3 秒停顿
位置  stay / SC001_L019–L023 / SC001_SH03
证据  `scene.yaml:57-59`（TAPE→RAIN→L019）、`scene.yaml:64-65`（TAPE→L023）；`generated/SC001.rpy:37-39,43-45`；`state_trace.csv:27-29,33-35`；`afinfo`：rain 2.5065s、tape 0.22s；`notes.md:17` 自述“L022 后 3 秒停顿内是否仍有雨声取决于演出节奏（不保证覆盖）”
影响  晚一行的错位已消除；但雨声从 L019 显示时起 2.5s 结束，L019 为长句，L020“是雨啊”到 L022“听着那阵雨”及其后 3 秒 pause 基本处于静音/BGM，只有旁白说“十秒”；听感上“十秒雨声”仍不成立
修改要求  需作者授权后二选一：(a) L022 前再补一次 `sound SFX_TEST_RAIN`（可覆盖 3 秒 pause 的开始段）；(b) 接受留白并在 notes 写清覆盖范围。验收：L019/L022 显示时与 pause 内可听到雨声（需真实音频，见 REV-011）
责任层  设计
依据  剧本与画面/素材证据（源稿文字 + 事件顺序 + 素材实测时长）
复审  补声后重看 L019–L024 事件序；确认 pause 期间声音仍在；若接受留白则只核对 notes 表述

#### Minor · REV-002R · 表情差分仍是整身重绘（素材层，未在本轮修复）
位置  both / SC001_L007、L012、L026、L033、L037、L040、L043、L044 / SC001_SH02–SH07
证据  精灵 alpha 外框一致（A `(65,2,470,760)`，B `(80,0,419,760)`）、alpha 差 0 px；`asset_diff.py` 输出 A 231,662 / B neutral↔uneasy 195,272 / B neutral↔smile 195,283 可见 RGB 差；实机帧 B L007→L012 立绘区 98,208 px 差（脸部带仅 18,549、脸部以下 79,659），A L042→L043 108,119 px（脸部带 21,506、以下 86,613）；对照同表情相邻句 0 px、两路线汇合 0 px；预览 `A_expressions.png`/`B_expressions.png` 可见外套/发型/领口整身不同
影响  立绘不跳位，但每次表情切换会看到衣服/发型细节跳变；与 `assets.md` “同一画布/身体”声明不符；8 次切换各一次
修改要求  素材轮返工（只允许脸部像素变化）；本轮至少补登 1 条素材需求，并订正 scene/notes/emotional-beats/run.json 中“只替换脸图”的表述。若用于正式出片必须返工；作为技术夹具可登记为素材债
责任层  素材
依据  机械不变量（alpha/锚点）+ 素材与实机帧差分
复审  素材返工后逐个 expression 前后帧差分：脸区外应 0 px

#### Note · REV-009R · `emotional-beats.md:3` 的“48 文本项”未订正
位置  — / —
证据  `emotional-beats.md:3`“47 行 / 48 文本项”；`run.json` 已改 46；源稿 47 个 line_id、46 条非 choice 文本；lint 46 dialogue blocks
影响  同一候选内数字口径不一致，复核者可能误判覆盖
修改要求  改为“47 行 / 46 文本项（另 1 个 choice）”
责任层  设计（文档）
依据  源稿与 lint
复审  重读 emotional-beats.md 首行

#### Note · REV-011 · 无运行期音频证据（sound probe 未调用、无音频采集）
位置  both / L019/L023/L047 与主菜单 / SH03、SH07
证据  `native_support.rpy:73-77` 有 `m21_sound_control()` 定义；`tests.rpy` 无调用；所有 log 无 `M21_SOUND`；无音频/录屏
影响  REV-001R 的雨声结束时刻、REV-010 的主菜单静音只有脚本/模型级证据
修改要求  在三处调用 sound probe 或加 channel 断言，并采集音频；否则在交付说明标注音频未验
责任层  验证（证据缺口，非候选缺陷）
依据  机械不变量/证据缺口
复审  有音频证据后复核 L019/L022/L023 与主菜单

#### Note · REV-012 · `state_trace` 的 `sfx_started` 只增不减
位置  stay / L019–L047 / SH03–SH07
证据  `state_trace.csv:35,54` 仍列 `SFX_TEST_RAIN SFX_TEST_TAPE`；表头只有 `sfx_started`
影响  不能用于判断有限时长音效是否仍在播放
修改要求  标注模型语义或扩展时长字段
责任层  工具/轨迹
依据  轨迹模型局限
复审  任何用 trace 论证音效时长的结论都应加注

#### Note · REV-013 · `stop_music` 无 fadeout（可选）
位置  both / SC001_L047 / SC001_SH07
证据  `scene.yaml:139` 无字段；`capabilities.yaml:14` 支持 `fadeout`；`generated/SC001.rpy:67`
影响  BGM 硬切；是否可接受属演出取舍
修改要求  可选加 `fadeout: 1.0`；或注明有意硬切
责任层  设计
依据  剧本与能力表（建议，非缺陷）
复审  若改则复听收尾

#### Note · REV-014 · run.json 的 check 命令不可按原样复跑，native 复跑未登记
位置  — / —
证据  `run.json.validation.command` 的 `.local/m20/runtime/.venv/bin/python` 在工作树内不存在；`run.json.deviations` 仍称“未做 Ren'Py native replay / build”，而 `.local/v2-native-evidence2/v1/`（12:01，Ren'Py 8.6.2）存在且其 `generated/SC001.rpy` 与修订 scene 对应
影响  复核者按记录无法复跑、且会误以为无实机证据
修改要求  更正命令路径/注明 cwd；登记 native 复跑结果与证据目录
责任层  设计（文档）
依据  文件与命令实测
复审  按更新后的命令复跑一次

## 7. 结论

**通过（技术通过）。没有需要返修的 Blocker 或 Major。**

- Blocker：**0**
- Major：**0**
- Minor：**2**（REV-001R 雨声时长覆盖残留；REV-002R 表情整身差分，素材层未处理）
- Note：**11**（本轮新增 REV-011/012/013/014 共 4 项；遗留 REV-003/004/005/006/007/008 + REV-009R 共 7 项）
- **是否残留阻断：否。** 未发现选项跳错、冻结文字漂移、进不去、机械不变量不可满足等 Blocker 级问题；也未发现新的 Major。

依据：修订只改了授权的 2 处音效锚点 + 1 处 stop_music + 元数据，表情/站位/对白/选项/jump/镜头逐字段未变；compiler check 独立复跑 `paths 2 / checks 81 / diagnostics 0`，`storyboard.md`/`state_trace.csv`/`trace.jsonl` 与候选逐字节一致；两路线、save/load、preferences+rollback、lint 全部 PASSED；修订后实机帧与上一轮 76/76 逐字节一致；两路线汇合帧立绘区 0 px 差。

**接受边界（由作者决定，非审查打分）：**

1. **技术通过、表情视觉复验待素材——允许。** 前提：REV-002R 作为素材债登记；用于正式出片前必须按“只允许脸区变化”返工并复验。本轮素材冻结、授权不包含素材，故不作为阻断。
2. **REV-001R 的雨声时长**：是已知取舍（作者已在 notes/run.json 声明），可接受留白，也可在授权后补一次雨声；不做也通过。
3. **REV-011 音频证据缺口**：本轮所有音效/stop_music 结论为“脚本 + 静态轨迹 + 实机执行路径”级；若要“实际听感”级闭环，需补音频断言/采集，但不影响本轮技术通过。

## 8. 无法确认的限制（证据缺口）

1. **无音频/录屏**：没有实际听感，也没有 `M21_SOUND`/通道断言日志；REV-001R 的“雨声何时结束”、REV-010 的“主菜单是否静音”均由素材时长、生成脚本、引擎行为与执行路径推断，未经实际试听。
2. **未自行驱动 Ren'Py**：本轮为只读复核，未重建/重跑实机（以免改动工作树与候选）；采用提供的 12:01 同源证据，且已核对“两轮 harness 逐字节相同、仅生成脚本 3 处授权改动、帧 76/76 一致”，视为对修订候选的真实复跑证据。
3. **`state_trace` 不表达 SFX 结束**：不能作为音效时长证据（REV-012）。
4. **step_back 无中间帧**：只有前后帧（L009/L010）+ 生成脚本 + 日志；0.42s 运动过程与 `pause 0.42` 期间的可点击性无法从本证据集确认（与 review-1 相同）。
5. **测试覆盖**：仅 2 条自然路线 + 1 个存档点（L015）读回 + 1 次 choice 回滚；未覆盖后段存档/读档、`stop_music` 之后的存档/回滚、跳过/自动模式、窗口缩放与分辨率变化。
6. **数值口径**：review-1 REV-002 的像素计数（208,838/165,521/184,520）与仓库 `asset_diff.py` 输出（231,662/195,272/195,283）不一致，本次无法复原其口径；仅定性结论可交叉确认。
7. **未读 M19/M20 内容与任何评分/其他候选**：不掌握历史分镜与评分，本报告不做跨候选比较，也不评改进幅度。

## 9. 范围声明

- 本复审只针对 `evaluations/m21/SC001/v2/` 修订后候选及其同源证据（`.local/v2-review2-check/`、`.local/v2-native-evidence2/v1/`、`.local/v2-build2/`）。
- 未修改任何候选/工具/技能/实机工程文件；候选目录内文件 mtime 与本轮开始时一致。唯一写入是 `/tmp` 下的 check 输出与 `/tmp/verify_sc001.rb`，以及本报告 `evaluations/m21/SC001/v2/review-2.md`。
- 帧/预览均取自 `.local/v2-native-evidence2/v1/frames/` 与 `.local/inputs/`；未从其他候选、M19/M20 材料取图。
- 本报告不包含审美评分；是否接受 REV-002R 素材现状与 REV-001R 留白，由作者决定。
