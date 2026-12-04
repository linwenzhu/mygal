# Windows S0 素材交付 · macOS 只读预检与作者审核单

2026-12-04 · 分支 `feature/s0-macos-content` · 来源 `feature/s0-windows-assets` `6e76047cb12f4f025e4b7bd656835a6ebc1ffe81`

## 状态

**2026-12-04 更新：作者已明确批准全部 10 项（质量 + 仅 S0 内部测试使用），本审核单对应的待审状态已结束。** 批准记录见 [S0_windows_handoff_approval.md](S0_windows_handoff_approval.md)；10 项已用 `--apply` 导入（`test_only` 保持 true），内部 Mac/Windows 包已构建，Mac 解压包 32 断言通过，Windows 包待真机验收。公开发行权仍未批准。

以下是预检当时的原始审核单，保留以备复核。交付时 10 项为 `quality_status: generated` / `license_status: pending` / `test_only: true`。

## 取回范围与保留

| 项 | 记录 |
| --- | --- |
| 来源 commit | `6e76047`（`fix(s0-windows): deliver generated art/audio, manifest and windows acceptance`） |
| 只取路径 | `handoff/windows-s0/`（21 MB，含 10 素材 + RAW WAV + workflows + previews）、`docs/windows/`（验收、日志、许可、截图） |
| 未取 | 其他分支文件、`docs/management`、`docs/tasks`、`docs/reviews`（管理文档只从 main 合入） |
| 原始待审清单 | 快照保存在 [evidence/windows-original/](evidence/windows-original/)，来源 commit 与 pending 状态可核对 |
| 修改原始记录 | 未修改 `docs/windows/` 中的 Windows 记录；导入用清单将在作者批准后单独更新并注明批准依据 |

## 结构预检（最新 Mac `import_assets`，未 apply）

```text
$ uv run --locked python -m tools.import_assets --handoff handoff/windows-s0
Handoff: 10 assets structurally verified (dry run)
Pending approval (not importable yet): 10
  - SPR_TEST_A_CASUAL_NEUTRAL / SPR_TEST_A_CASUAL_SMILE / SPR_TEST_B_CASUAL_NEUTRAL
  - SPR_TEST_B_CASUAL_UNEASY / SPR_TEST_B_CASUAL_SMILE
  - BG_TEST_ROOM_DAY / BG_TEST_ROOM_NIGHT
  - BGM_TEST_DAILY / SFX_TEST_TAPE / SFX_TEST_RAIN
exit=0
```

- `validate_assets(handoff, probe_audio=True)`：`STRUCT_OK assets=10 licenses=10`；SHA256 与清单逐项一致，路径无越界。
- 图像：5 张立绘均 500×760 RGBA、有透明通道；2 张背景 1920×1080 WebP。
- 音频：BGM 44.2565 s Opus 48 kHz 立体声（原始 45 s WAV 保留）；SFX 0.22 s WAV PCM16 / 2.5065 s Opus；编解码与时长均与清单一致。
- ID / 类型 / 角色归属：10 项与 SC001 需求及现有索引一致（A 2 表情、B 3 表情、日夜背景、BGM、2 SFX）；替换规格（尺寸、type、character_id）通过 S0 兼容校验。
- 完整日志：[evidence/windows-preflight.txt](evidence/windows-preflight.txt)。

## 逐项审核单

“内部使用”指 S0 内部测试包与开发期试玩；“公开发行”指 itch.io/Steam 等对外发布。两者分开记录，本轮只申请内部使用。

| # | asset_id | 规格 / 哈希前 16 | 技术预检 | 质量（作者审） | 内部测试使用权（作者/许可审） | 公开发行权 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SPR_TEST_A_CASUAL_NEUTRAL | 500×760 RGBA / `b7e7fc254c401e32` | 通过 | 待作者确认：橙发女性便服，同种子立绘 | 待批准（Illustrious 输出） | **未申请**，保持 pending |
| 2 | SPR_TEST_A_CASUAL_SMILE | 500×760 RGBA / `02d18ff70236e74a` | 通过 | 待作者确认：同角色微笑；与 neutral 同种子非局部重绘，身体并非逐像素一致 | 待批准 | **未申请** |
| 3 | SPR_TEST_B_CASUAL_NEUTRAL | 500×760 RGBA / `ad6845cdb8a93934` | 通过 | 待作者确认：蓝发女性，卡其风衣 | 待批准 | **未申请** |
| 4 | SPR_TEST_B_CASUAL_UNEASY | 500×760 RGBA / `59fec24150232c5f` | 通过 | 待作者确认：同角色不安表情；同上，非局部重绘 | 待批准 | **未申请** |
| 5 | SPR_TEST_B_CASUAL_SMILE | 500×760 RGBA / `3fff3f0deaf30b31` | 通过 | 待作者确认：同角色微笑；同上 | 待批准 | **未申请** |
| 6 | BG_TEST_ROOM_DAY | 1920×1080 WebP / `8e8ad4cfbaebee99` | 通过 | 待作者确认：阅览室日景/黄昏光；画面含 CRT 显示器等原文未点名的道具 | 待批准 | **未申请** |
| 7 | BG_TEST_ROOM_NIGHT | 1920×1080 WebP / `53da360312ceb175` | 通过 | **需作者裁决**：夜景由日景 img2img 派生，但预览可见窗景、书架与地面物件与日景不一致，未严格同机位 | 待批准 | **未申请** |
| 8 | BGM_TEST_DAILY | 44.2565 s Opus 48 kHz 立体声 / `899d148c7fd2ae52` | 通过（时长在 30–60 s） | 待作者试听：ACE-Step 器乐，循环接缝 Mac 端未试听 | 待批准（ACE-Step MIT 文本已存，权重许可仍待复核） | **未申请** |
| 9 | SFX_TEST_TAPE | 0.22 s WAV PCM16 48 kHz 单声道 / `edba7085c57f7fdd` | 通过 | 待作者试听：numpy 合成按键短响 | 待批准（Windows 记录可随内部测试包分发） | **未申请** |
| 10 | SFX_TEST_RAIN | 2.5065 s Opus 48 kHz 单声道 / `f675c335c56b60ba` | 通过 | 待作者试听：numpy 合成磁带沙沙+细雨 | 待批准（同上） | **未申请** |

### 视觉复核记录（只读预览，不代表质量批准）

- [A 表情预览](../../../../handoff/windows-s0/previews/A_expressions.png)、[B 表情预览](../../../../handoff/windows-s0/previews/B_expressions.png)：同角色表情可区分，角色间辨识度足够；但同角色身体/构图由同种子生成，**不是**冻结身体后的局部 inpaint，不能视为同姿势逐像素一致。
- [背景预览](../../../../handoff/windows-s0/previews/backgrounds.png)：日景与夜景**构图差异明显**（窗景由夕阳变为山景、书架与地面物件位置变化），与“同机位”的交付要求不符；作为 `generated` 级内部测试素材可用与否由作者裁决。
- 未做主观审美评分；未试听音乐/音效；以上仅记录客观可见差异。

## 许可记录（交付原样，pending）

| 类别 | 交付证据 | 当前状态 |
| --- | --- | --- |
| 7 项 Illustrious-XL v0.1 输出（5 立绘 + 2 背景） | [Illustrious TERM_OF_USE](../../../../docs/windows/licenses/Illustrious-TERM_OF_USE.txt)、W04 模型记录 | `pending`；模型许可 FAIPL 1.0-SD，输出权利/发行条件待作者与许可复核；模型卡另有 monetization 立场，需一并审阅 |
| BGM（ACE-Step 1.5） | [ACE-Step MIT](../../../../docs/windows/licenses/ACE-Step-MIT.txt) | `pending`；MIT 文本不等于单独权重许可的完整证明，内部使用待批准 |
| 2 项自制 SFX | [W05_W06 素材日志](../../../../docs/windows/W05_W06_asset_log.md) | `pending`；确定性 numpy 合成、无第三方样本；Windows 记录称可随内部测试包分发 |

许可复核限制（不阻塞结构预检，但影响后续公开发行）：W01 引用的 `hardware.json` / `nvidia-smi` 原始日志、去背/ACE-Step/SFX 脚本与固定权重哈希未全部随分支提交；VNCCS 局部编辑链路未在本次交付中证明。本轮不要求补齐，但公开发行前必须补可复现证据。

## 作者决定（需要明确批准）

1. **质量**：是否接受上述 10 项作为 S0 内部测试素材（`generated` 级，不确立正式人物/美术风格）？
2. **内部测试使用权**：是否批准这 10 项随 S0 内部构建包与开发期试玩使用？该批不用于公开发行。
3. **夜景构图差异**：接受当前夜景用于内部测试，或要求 Windows 端按“同机位”最小修复后再集成？
4. **立绘一致性**：接受同种子 txt2img 的表情变体，或要求先做身体冻结的局部编辑？
5. **公开发行权**：本轮不申请，保持 `pending`；将来公开发行前另行复核。

## 批准后执行步骤（已准备，未执行）

1. 记录批准对象/范围/哈希（新建 `S0_windows_handoff_approval.md`，含 10 项 SHA256 与作者决定）。
2. 备份原始 pending 清单（已完成），更新导入用 `handoff/windows-s0/manifest.yaml` 与 `licenses.yaml`：质量按作者批准记为 approved，许可按“内部测试使用”记为 approved 并写明范围与证据；`test_only` **永远 true**。
3. `import_assets --apply` → `validate_assets --probe-audio`、`validate_story`、`validate_storyboard`、`check_dialogue --strict`、pytest、`release_gate`（应仍被 test_only/fixture 阻断）。
4. Ren'Py Lint + 5 项原生用例（32 断言）。
5. `build_entry --channel internal --out <新建、非 symlink 目录>` + 实际 SDK distribute mac/win，记录 ZIP SHA256、源码 commit、素材清单哈希；Mac 解压后跑两条路径与跨进程读档。
6. 公开构建入口 `--channel public` 仍应阻断；Windows ZIP 交给 Windows 端同版本实机验收；不合并 main。
