# SC002 V2 创作备忘

独立创作会话，工作目录 `.local/m21/codex`（commit `b379fb7e07acc1bf68686071749b81969a1cd38e`）。只写了 `evaluations/m21/SC002/v2/`。

## 1. 交付与唯一演出源

| 文件 | 说明 |
| --- | --- |
| [scene.yaml](scene.yaml) | 唯一机器演出源（schema_version 2），11 镜 / 52 事件 |
| [storyboard.md](storyboard.md) | 由 `m21.py check` 生成后原样复制，未手改 |
| [emotional-beats.md](emotional-beats.md) | 三遍设计记录：情绪节拍、站位调度、能力约束 |
| [asset_requests.yaml](asset_requests.yaml) | 6 条缺项/合规需求，均未进入演出 |
| [run.json](run.json) | 模型、Skill 方式、输入 hash、检查结果、偏差 |
| [notes.md](notes.md) | 本文件 |

检查命令（工作树根执行）：

~~~sh
/Users/Admin1/Projects/mygal/.local/m20/runtime/.venv/bin/python \
  evaluations/m21/tools/m21.py check \
  --runtime /Users/Admin1/Projects/mygal/.local/m20/runtime \
  --board evaluations/m21/SC002/v2/scene.yaml \
  --source .local/inputs/SC002.yaml \
  --out .local/sc002-check2
~~~

结果：`Playable paths: 1`、`Recorded fallbacks/deduplications: 0`；`.local/sc002-check2/summary.json` 为 `checks: 52`、`diagnostics: []`。首跑即通过；独立审查 REV-001 后只调整表情事件顺序（未改台词/素材/镜头划分），重跑仍为 0 diagnostics。

## 2. 情绪触发与镜头对应

- 11 镜按有意义变化切分，不逐句切：L001–002 开场与不安、L003–004 接管、L005–007 问与自述、L008–010 发现错日期、L011–014 轻擦与释然、L015–018 交还橡皮、L019–022 学写字距、L023–026 口是心非、L027 时间跳转、L028–030 明日安排、L031–035 保留空卡与收束。
- 表情变化 10 次，全部有文本触发（见 emotional-beats 表）：B uneasy → neutral（L002→L003）；A smile（L014 释然、L023 自嘲、L031 期待）与 A neutral（L015 自责、L027 换场）交替；B smile（L025 接过卡、L034 应声）与 neutral 交替。
- 一处 `close_up`（L013 A）是“这一拍值得看清”的短强调，`.52s` 回基准；其余 34 行静态。未用抖动/弹跳/慢放/进退场，没有仅为炫技的运动。

## 3. 道具与状态连戏

- 借书卡：L001 在桌面 → L002–L011 在周宁手里交接/整理 → L021 林遥试写一张 → L026 窗边空卡被推到里侧 → L027 桌上分三摞 → L030 未填的束好放在空卡旁。始终没有“卡被收走”的相反动作。
- 橡皮：L011 周宁从笔筒抽出，擦一半再擦一半 → L015 递给林遥 → L016“你自己来” → L017 林遥拿着擦。递出后没有回到周宁手里，与后文一致。
- 橡皮屑：L018 周宁用手心拢到一边、不往地上掸；全片没有扫地/清理动作。
- 窗边空卡：L026 林遥推进窗台里侧 → L030 束卡放在空卡旁（位置周宁挑）→ L032“窗边那张，别收” → L035 空卡仍在原处、边角没有卷。空卡全程未被收起，是全片“继续”的物证。
- 借阅袋：L035 周宁提起，前面不出现，避免提前持物。
- 背景：DAY（L001–L026）→ NIGHT（L027–L035，dissolve）。换景不重建角色，编译器按背景层独立处理。

## 4. 停用与未用 ID 映射

- 已用素材（8/10）：`BG_TEST_ROOM_DAY`、`BG_TEST_ROOM_NIGHT`、`SPR_TEST_A_CASUAL_NEUTRAL`、`SPR_TEST_A_CASUAL_SMILE`、`SPR_TEST_B_CASUAL_NEUTRAL`、`SPR_TEST_B_CASUAL_UNEASY`、`SPR_TEST_B_CASUAL_SMILE`、`BGM_TEST_DAILY`。
- 未用素材（2/10）：`SFX_TEST_TAPE`、`SFX_TEST_RAIN`。两者描述为磁带按键/磁带噪声，本场是卡片戏，用了会把声音语义指回磁带（公共事实规定磁带已归还、留在待归还盒，SC003 才处理）；故主动停用，不登记为演出。
- 未用角色：无（夹具只有 A、B 两人，均在场）。
- 未用效果：`enter_left`、`enter_right`、`fade_in`、`fade_out`、`shake`、`bounce`、`move_center`、`step_back`、`slow_zoom`；未用事件：`hide_character`、`position`、`stop_music`、`sound`、`transition`、`pause`、`show_cg`、`choice`。
- 新增 ID：无。全部引用注册表既有 ID；未新写、未改名、未借他人素材。

## 5. 已知限制与近似

1. **傍晚背景为近似**：源稿 L027“窗外已经发灰”、L035“窗玻璃上映出两盏灯”，没有 dusk 素材，本轮用 `BG_TEST_ROOM_NIGHT`（夜间、室内灯亮）+ dissolve 近似；需求见 AR03。
2. **表情图身体像素差异**：5 张立绘 alpha 轮廓与 neutral 完全一致（`alpha_mask_identical: true`），几何安全；但 `asset_diff` 实测可见 RGB 变化像素 A_SMILE 231662、B_UNEASY 195272、B_SMILE 195283，说明现有表情图在身体/服装上也变了。本轮只能用已注册素材，未改图，需求见 AR02。
3. **无道具/CG**：卡片、橡皮、橡皮筋、借阅袋、空卡均无素材，桌面动作只能由旁白与表演承担，需求见 AR04。
4. **站姿与坐姿语义偏差**：两条立绘均为全身站姿，而本场是伏案整理；未自造动作或坐标，需求见 AR06。
5. **未实机**：本轮只跑 `check`（机械/状态校验），没有 build 出 Ren’Py 工程、没有引擎回放与截图；画面遮挡、身体连戏、听感仍需独立审查或后续实机验证。

## 6. 边界与偏差

- 未读 M20/M19 旧分镜、候选或评分；未读 `evaluations/m21/SC001/`、`.local/control-review/`、`.local/v2-build/` 的内容（仅在列目录时见到路径名，未打开文件）。
- 未联网；未改 Codex 工具、Skill 安装目录、运行时；未写 `evaluations/m21/SC002/v2/` 以外的创作文件（`.local/sc002-check2/` 为检查命令要求的临时输出）。
- Skill 加载：`skill` 工具返回 `Error: skill "mygal-storyboard-v2" is unknown or no longer available`；按任务约定改显式读取安装目录 `SKILL.md` + `references/contract.md`（SHA 见 run.json），未同时声称 native load 成功。
- 额外读取：为恢复任务引用的“三遍法与输出规格”，显式读了 `.local/inputs/v2-prompts/SC001-create.md`（流程规格，非旧分镜/候选/评分）；读 `evaluations/m21/HANDOFF.md`、`evaluations/m21/fixtures/scene.yaml`、`evaluations/m21/tools/{m21,compiler,staging}.py` 与运行时 `validate_storyboard.py` 用于确认工具契约与事件字段。
- 生成物：`storyboard.md` 为检查器输出原样复制；模板中的分镜 Markdown 未手写第二份。
