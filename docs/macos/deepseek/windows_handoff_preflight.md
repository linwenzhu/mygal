# 双机素材集成准备 · Windows 交付预检

2026-12-04 · 分支 `feature/s0-macos-content`

## 当前状态：已交付、已批准、已导入（Windows 真机待验收）

| 检查 | 结果 |
| --- | --- |
| `origin/feature/s0-windows-assets` | 已出现，固定提交 `6e76047`；只取 `handoff/windows-s0/` 与 `docs/windows/` |
| `handoff/windows-s0/` | 10 项素材 + RAW WAV + workflows + previews，21 MB；原始 pending 快照在 `docs/macos/deepseek/evidence/windows-original/` |
| Mac 结构预检 | 最新 `import_assets` dry-run 10/10 通过，10 项 pending |
| 作者批准 | 质量 + 仅 S0 内部测试使用，已记录在 `S0_windows_handoff_approval.md`；公开发行未批准 |
| 导入 | `--apply` 导入 10 项，`test_only` 保持 true，旧占位不进包 |
| 构建 | 内部 Mac/Windows 包已构建；Mac 解压包 32 断言 + 跨进程读档通过；Windows 包待真机验收 |

下文保留交付前的完整预检/导入流程说明，作为复核与后续公开发行前的检查表。

## 已完成的准备

1. **导入器规格校验（已实现并测试）**
   - 默认预检是**结构预检**：未批准条目显示为 Pending approval，不阻断结构校验；`--apply` 时每一项都必须 `quality_status ∈ {approved, integrated}` 且许可 `approved`，缺一不可；
   - 替换已有 ID 时强制 `type`、`character_id`、`dimensions`、`anchor` 与索引占位一致（立绘 500×760、背景 1920×1080；`anchor` 缺省语义 `bottom_center`）；
   - 新增立绘必须是 500×760 画布；S0 通过导入工具写入的素材**一律** `test_only: true`（替换既有占位与全新 ID 相同），交接清单遗漏或写成 `false` 都不会隐式转正；
   - `validate_assets` 校验 SHA256、路径越界、图像尺寸/透明度、音频 ffprobe 时长；负例覆盖尺寸/锚点/回退降级。
2. **干净构建入口（已实现并测试）**
   - `tools.build_entry --channel public` fail-closed：严格台词、素材（release）、分镜、release gate 全部先跑，任一失败即中止；构建在干净暂存目录进行。
   - `--channel internal` 单独出内部包，同样跑严格台词，允许 `test_only`，不用于公开发行。
   - `--out` 安全：只允许新建目录，或复用带本项目管理标记的 `.local/build/<channel>`；既有其他目录、受保护源码目录（story/assets/handoff/game/.git 等）与 symlink 一律拒绝，绝不递归删除未知目录。
   - 本轮只验证 staging 与门禁；实际 SDK distribute、ZIP 哈希与双机实机要等真实素材到位后再做，staging 不等于打包通过。
   - 干净暂存只复制清单索引的媒体：未索引的旧占位/旧版本导入媒体不进入构建；源树只读，原交付保留。
   - 这是构建入口的强制门禁，**不是**对任意 Ren'Py Launcher 或手动打包的全局拦截；绕过该入口仍可能产生未验证包，不能据此宣称已验收。
2. **真实管道演练（合成包，一次性目录 `.local/handoff-test`，未进仓库）**
   - 用已存在占位文件的副本构造一份 approved 合成交付：预检 `2 assets verified (dry run)` → `--apply` 导入 2 项 → 复验 `Assets: 10 verified`；
   - 负例：把立绘尺寸改成 512×760 → 预检报 `dimensions mismatch`，exit 1。
   - 证据：[evidence/handoff-dry-run.txt](evidence/handoff-dry-run.txt)。
3. **发行门禁**：`tools.release_gate.py` 已可阻断 `test_only`、未批准剧本、未纳入索引的媒体；当前 fixture 树必须被拦截（见 [evidence/test-results.txt](evidence/test-results.txt)）。
4. **素材需求对照**：SC001 的替换需求已在 `storyboard/asset_requests/SC001.yaml`；SC002 候选只用已登记素材，不需要新需求。

## 真实交付到位后的执行顺序

```sh
# 1. 取回 Windows 分支，不改 main
git fetch origin feature/s0-windows-assets
git checkout feature/s0-macos-content
git checkout origin/feature/s0-windows-assets -- handoff/windows-s0

# 2. 只读结构预检（不写入游戏目录）
uv run --locked python -m tools.import_assets --handoff handoff/windows-s0
#    期望：校验 manifest/license/文件/SHA256/尺寸/时长/路径与 S0 替换规格；
#    未批准的条目显示为 Pending approval（不阻断结构预检），但 --apply 会拒绝。
#    内部测试允许 test_only: true；它只用于内部包，导入仍要求质量+许可双批准。

# 3. 作者审核（视觉/听觉 + 授权分别确认）
#    Agent 不得自行把 quality_status 改为 approved，也不得把 test_only 改为 false

# 4. 作者批准后导入（全部条目双批准才可通过）
uv run --locked python -m tools.import_assets --handoff handoff/windows-s0 --apply

# 5. 回归
uv run --locked python -m tools.validate_assets --probe-audio
uv run --locked python -m tools.validate_storyboard
uv run --locked python -m tools.check_dialogue --strict
uv run --locked python -m tools.release_gate        # 仍应在正式剧情/素材未批准时拦截
RENPY_SDK=... bash tools/test_renpy.sh

# 6. 干净构建隔离（不在源树直接打包）
python -m tools.build_entry --channel internal --out .local/build/internal --dry-run
#    公开包必须走门禁入口：先 strict/素材/分镜/release gate，再构建
python -m tools.build_entry --channel public --out .local/build/public --dry-run
#    通过后才用 SDK 构建；旧占位与旧导入媒体不进入公开暂存目录
RENPY_SDK=... python -m tools.build_entry --channel public --sdk "$RENPY_SDK" --packages mac,win

# 7. 记录实际 SHA256、来源、模型/工作流版本、人工审核结论到 docs/windows/ 与本地交付记录
```

## 交付契约要点（以固定核心提交为准）

- 交付根 `handoff/windows-s0/`，清单根键 `assets` / `licenses`，按 `asset_id` 关联。
- 每个素材：`asset_id`、`type`、`relative_path`（相对交付根）、`dimensions` 或 `duration`、`source`、`model_version`、`quality_status`、`license_status`、`sha256`；立绘另需 `character_id`，可选 `anchor`。
- 许可独立记录：`status`、`terms`、`evidence`。
- 所有测试素材 `test_only: true`，先 `generated/pending`；作者审核后才进入 `approved`。内部测试允许 `test_only`，但导入仍要求质量与许可双批准；`test_only` 不会因导入被清除或降级。
- 立绘透明 PNG/WebP，500×760，同角色固定锚点；背景/ CG 1920×1080；BGM 目标 30–60 秒（20–30 秒仅首测）；保留 WAV 与工作流 JSON/预览。
- 原交付文件保留，不覆盖；导入到 `game/images/imported/`、`game/audio/imported/` 并重算路径与索引。旧占位及旧版本导入媒体不会被删除，但会在 `tools.build_entry` 的干净暂存目录中被排除（未索引媒体不进入构建），公开包另由 release gate 阻断 `test_only` 与未批准素材。

## 待作者/Windows 端解决

- 提供真实交付目录（或可复现的固定核心提交重建说明与哈希），否则本端无法完成真实素材验收；
- 确认 A 微笑立绘与日夜背景为第一优先，其它实验列非阻塞；
- 明确授权范围（发行平台、AI 披露），许可以人工审核结论为准。
