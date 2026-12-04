# MyGal S0-Windows 验收报告

2026-12-04 · `feature/s0-windows-assets`（基于 `origin/main` 3ca93bc，双端交付调度基线）· 素材版本 `0.1.0-s0`

**结论：按最新追加指令完成第一优先素材生产并在 Windows 实机验证了游戏运行；结构预检与 Ren'Py 全量自动化测试通过；双端交付后已补齐复现脚本、权重哈希、许可来源与 VNCCS 验证记录。素材质量与授权仍为 `generated` / `pending`，等待作者审核与 macOS 集成后的最终游戏包，未自行批准，也未正式导入游戏。** Windows 发行 ZIP 不在 Git，本轮以固定核心提交 `0feddb9` 的工程在本地临时副本上替换并验证；该旧核心临时副本**不能替代** macOS 集成后的最终包验收。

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

在核心工作树副本（未合并）用项目自带工具校验。

旧核心提交 `0feddb9` 的 `validate_assets`（结构校验）：

```text
tools.validate_assets(handoff/windows-s0, probe_audio=True, characters=registry)
  -> STRUCT_OK assets=10 licenses=10
```

最新内容分支 `origin/feature/s0-macos-content` 9b2b68e 的 `import_assets`（新导入器支持 pending dry-run）：

```text
python -m tools.import_assets --root . --handoff handoff/windows-s0
Handoff: 10 assets structurally verified (dry run)
Pending approval (not importable yet): 10
  - 10 项均提示 quality and license approval required before import
exit 0
```

`validate_assets` 完成：类型、1920×1080 背景、500×760 立绘、RGBA 透明、character_id、SHA256、ffprobe 音频编解码与时长、approved 时 terms/evidence 必填等校验，10/10 通过。最新导入器把 10 项全部列为待批准，而不是结构失败——符合「作者/许可审核后才导入」的门禁设计；本轮未 `--apply`。

## 交付物

- `handoff/windows-s0/manifest.yaml`、`licenses.yaml`：10 条素材与授权，含 SHA256、尺寸/时长、来源与模型版本；原始 pending 记录未改动。
- `handoff/windows-s0/characters/`（5）、`backgrounds/`（2）、`audio/`（3 + 原始 WAV）。
- `handoff/windows-s0/workflows/`：提交的 API 图、history、GPU 采样日志。
- `handoff/windows-s0/previews/`：A/B 表情对照表与日夜背景对照图。
- `handoff/windows-s0/scripts/`：复现脚本（`build_workflow.py`、`comfy_generate.py`、`remove_bg.py`、`bg_finalize.py`、`sfx_gen.py`、`audio_finalize.py`、`ace_generate_bgm.py`、`build_manifest.py`、`hash_weights.py`）及运行说明。
- `docs/windows/W01_environment.md`、`W04_model_selection.md`、`W05_W06_asset_log.md`、`W06_weights_versions.md`（权重哈希与工具版本）、`W07_rights_licenses.md`（许可来源与内/外分级）、`VNCCS_verification.md`（VNCCS 证据与未完成说明）。
- `docs/windows/logs/`：环境实测、生成 history/GPU、权重哈希、VNCCS 安装与探针日志。
- `docs/windows/evidence/`：实机截图 + `vnccs/`（版本、control_center、character config）。
- `docs/windows/licenses/`：ACE-Step MIT、Illustrious TERM_OF_USE、VNCCS MIT 本地副本。

## 补充证据（双端交付后补齐）

| 要求 | 证据 |
|---|---|
| 可复现去背/音效/音乐后处理脚本 | `handoff/windows-s0/scripts/` + 说明；工具与路径见 W06 |
| 固定权重哈希 | `docs/windows/W06_weights_versions.md`、`docs/windows/logs/weights_sha256.json`；Illustrious/ACE-Step/Qwen/VAE 本地 SHA256 与 HF LFS 一致，u2net 记录本地固定哈希 |
| 模型与输出授权来源 | `docs/windows/W07_rights_licenses.md`：Illustrious FAI PL 1.0-SD + TERM_OF_USE、ACE-Step MIT（含局限说明）、u2net/rembg 来源、SFX 自制可核查；内部测试与公开发行分别标记 |
| VNCCS 实际安装/调用证据 | `docs/windows/VNCCS_verification.md` + `evidence/vnccs/` + `logs/vnccs-install.txt`、`vnccs-profile-probe.json`；明确完整管线未跑通、最终立绘非 VNCCS 产物 |
| 最新 Mac 导入器预检 | 内容分支 9b2b68e `import_assets` dry-run：10 项结构通过、10 项待批准（未 apply） |

## 限制与后续

- 立绘是**同种子 txt2img + 共用 alpha**，不是冻结身体的局部 inpaint，不能证明身体/构图逐像素一致；夜景为日景 img2img（denoise 0.82）+ 调色派生，参数不能替代逐像素同机位证明。已交预览给作者，若判不合格再按固定底图做最小局部编辑返工。
- 授权：Illustrious 输出权利、ACE-Step 输出用途、u2net 权重来源均记录待复核；内部测试使用与公开发行分别标记（见 W07）。原始 pending 记录未改，未自行批准。
- 本轮**暂不批量生成新素材**，等待作者审核与 macOS 集成后的最终游戏包。
- 待 Mac 最新预检、作者批准和集成 ZIP 到位后：核对 SHA256，在 Windows 实机复跑两条路径、跨进程存读档、中文、音频、快进/回滚与显示并记录证据；**旧核心临时副本（0feddb9）不能替代最终包验收**。
- 未产出 Windows 发行包（远程无该 ZIP，不擅自打包）；未经批准不 `--apply`、不公开发布、不合并 main。

## Git

- 本分支 `feature/s0-windows-assets` 由 `origin/main` 949b3cc 建立，只新增 `handoff/windows-s0/` 与 `docs/windows/`，不改 core 游戏代码、公共配置或剧本。
- 素材文件来自本地生成，未入库权重与缓存；工作流与日志随包保留。
