# MyGal S0-Windows 验收报告

2026-12-04 · `feature/s0-windows-assets`（基于 `origin/main` 949b3cc）· 素材版本 `0.1.0-s0`

**结论：按最新追加指令完成第一优先素材生产并在 Windows 实机验证了游戏运行，结构预检与 Ren'Py 全量自动化测试通过；素材质量与授权仍为 `generated` / `pending`，等待作者与许可复核，未自行批准，也未正式导入游戏。** Windows 发行 ZIP 不在 Git，本轮以固定核心提交 `0feddb9` 的工程在本地临时副本上替换并验证，未提交到核心分支。

## 依据

- 管理基线与任务：`origin/main` 949b3cc 的 `docs/tasks/windows_deepseek.md`「最新追加指令」。
- 分镜与交付格式，取自 macOS 核心固定提交 `origin/feature/s0-macos-core` 0feddb9（`git show` 读取，未合并、未覆盖本分支）：
  - `handoff/README.md`、`storyboard/asset_requests/SC001.yaml`、`assets/manifest.yaml`、`docs/macos/S0_macos_acceptance.md`
  - `story/fixtures/characters.md`、`story/fixtures/scripts/SC001.yaml`
- 复用工作区既有成果：`work/mygal/scripts/windows/` 的 `comfy_generate.py`、`build_workflow.py`、`vnccs_preview.py`、`ace_generate.py` 思路，以及 `work/mygal/docs/windows/` 的 W01/W04 与许可证文本。

## 按追加任务逐项

| 追加要求 | 状态 | 实际交付 / 结果 |
| --- | --- | --- |
| 替换《占位图》A neutral/smile | 完成 | `characters/lin-neutral.png`、`lin-smile.png`，500×760 RGBA，去背 |
| 替换《占位图》B neutral/uneasy/smile | 完成 | `characters/zhou-neutral.png`、`zhou-uneasy.png`、`zhou-smile.png`，500×760 RGBA |
| 日常同框背景 1920×1080 | 完成 | `backgrounds/room-day.webp`；另补同机位 `room-night.webp` |
| BGM_TEST_DAILY 30–60 s | 完成 | `audio/daily.opus`，Opus 48 kHz 立体声，44.2565 s 循环版（原始 45 s WAV 保留） |
| SFX_TEST_TAPE | 完成 | `audio/tape.wav`，WAV PCM16 48 kHz 单声道，0.22 s 机械按键短响 |
| SFX_TEST_RAIN | 完成 | `audio/rain.opus`，Opus 48 kHz 单声道，2.5065 s 磁带沙沙+细雨 |
| 立绘 500×760、固定视角、character_id | 完成 | 五张均 500×760，manifest 标注 CHR_TEST_A / CHR_TEST_B |
| 清单关联 assets/licenses，status/terms/evidence | 完成 | `handoff/windows-s0/manifest.yaml` + `licenses.yaml`，各 10 条，SHA256 已写入 |
| 测试资产 test_only:true，generated/pending | 完成 | 全部 `test_only: true`、`quality_status: generated`、`license_status: pending` |
| 不自行标记 approved | 遵守 | 未经作者/许可审核，未写 approved |
| A angry、额外表情、双人 CG 不合并 | 遵守 | 未生产未纳入 |
| 实际运行并记录两条路径及读档 | 完成 | 见下「运行验收」，5 用例 32 断言全过 |
| Windows ZIP / 打包 | 未完成 | 远程无 Windows ZIP；未擅自打包，待双机集成时按核心流程构建 |

## 运行验收（Windows 实机）

以核心固定提交 0feddb9 的 `game/` 制作临时副本（`work/game-test`），用本轮新素材覆盖同名占位文件后运行；未改动核心分支与 Git。

```text
Ren'Py 8.6.2.26112614
renpy.exe <project> lint --error-code          -> exit 0
  48 dialogue blocks / 828 characters / 1 menu / 7 images / 11 screens
renpy.exe <project> test s0.save_and_stay      -> PASSED  11 assertions
renpy.exe <project> test s0.reload_and_return  -> PASSED   8 assertions
renpy.exe <project> test s0.rollback_reselect s0.preferences_and_skip s0.atl_registry
                                                -> PASSED  13 assertions
```

- `save_and_stay`：起标题→开始→等「等一下。那盒是我的。」→断言双角色+日景+BGM→推进→存档 1-1→选「留下来」→断言 stay 分支、雨声、夜景、B 微笑→回到主菜单。
- `reload_and_return`：读 1-1→选择菜单→选「先把磁带交还给她。」→断言 return 分支、夜景、历史→继续。
- 合计 5 用例、32 断言全过，与 macOS 核心验收的断言口径一致。
- 证据截图：`docs/windows/evidence/01-title.png`、`02-choice.png`、`03-zh-dialogue.png`、`04-save.png`（1920×1080，含中文对白、双角色、日/夜背景、选项与存档界面）。

## 结构预检

在核心工作树副本（未合并）用项目自带工具校验：

```text
tools.validate_assets(handoff/windows-s0, probe_audio=True, characters=registry)
  -> STRUCT_OK assets=10 licenses=10
tools.import_assets --root . --handoff handoff/windows-s0
  -> SPR_TEST_A_CASUAL_NEUTRAL: import requires quality and rights approval
```

`validate_assets` 完成：类型、1920×1080 背景、500×760 立绘、RGBA 透明、character_id、SHA256、ffprobe 音频编解码与时长、approved 时 terms/evidence 必填等校验，10/10 通过。`import_assets` 在授权门禁按设计拦截 `pending` 条目——这正是「作者/许可审核后才导入」的预期行为，不是素材结构错误。

## 交付物

- `handoff/windows-s0/manifest.yaml`、`licenses.yaml`：10 条素材与授权，含 SHA256、尺寸/时长、来源与模型版本。
- `handoff/windows-s0/characters/`（5）、`backgrounds/`（2）、`audio/`（3 + 原始 WAV）。
- `handoff/windows-s0/workflows/`：提交的 API 图、history、GPU 采样日志。
- `handoff/windows-s0/previews/`：A/B 表情对照表与日夜背景对照图。
- `docs/windows/W01_environment.md`、`W04_model_selection.md`（沿用此前实测与选型）、`W05_W06_asset_log.md`（本轮生产日志）、`licenses/`（ACE-Step MIT、Illustrious TERM_OF_USE、VNCCS MIT）。

## 限制与后续

- 素材为 `test_only` 技术夹具：人物不确立正式设计，A angry/额外表情/双人 CG 未做；夜景为日景配准派生，是否采用待作者审美复核。
- 授权：Illustrious 输出权利、ACE-Step 输出用途均记录为 `pending`，正式发行前须作者与许可复核。
- 未产出 Windows 发行包（远程无该 ZIP，本轮不擅自打包）；双机集成时在核心流程中构建并复验。
- 正式导入：待作者确认质量与授权后，用 `import_assets --apply` 将 approved 条目复制进游戏并更新索引；本轮不越权。

## Git

- 本分支 `feature/s0-windows-assets` 由 `origin/main` 949b3cc 建立，只新增 `handoff/windows-s0/` 与 `docs/windows/`，不改 core 游戏代码、公共配置或剧本。
- 素材文件来自本地生成，未入库权重与缓存；工作流与日志随包保留。
