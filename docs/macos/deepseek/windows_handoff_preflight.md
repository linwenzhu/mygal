# 双机素材集成准备 · Windows 交付预检

2026-12-04 · 分支 `feature/s0-macos-content`

## 当前状态：阻塞（无真实交付）

| 检查 | 结果 |
| --- | --- |
| `origin/feature/s0-windows-assets` | **不存在**（2026-12-04 执行 `git fetch origin --prune` 后远端仅 `main`、`feature/s0-macos-core`） |
| `handoff/windows-s0/` | 不存在（仓库只有 `handoff/README.md` 约定） |
| Windows 真实素材 | 未交付；核心端报告里的 `MyGal-S0-win.zip` 不在 Git 树，且只是构建产物，不是素材交付 |
| 作者视觉/许可批准 | 无记录，按规则不能由 Agent 自行标为 approved |

因此本轮**只做预检能力和流程准备，不导入任何真实素材**。真实图像/音乐必须以 Windows 端交付目录与作者审核为准；在交付到位前不虚构下载地址、不把内部占位包当正式发布。

## 已完成的准备

1. **导入器规格校验（已实现并测试）**
   - `tools/import_assets.py` 预检与 `--apply` 都要求条目 `quality_status ∈ {approved, integrated}` 且 `license_status = approved`；
   - 替换已有 ID 时强制 `type`、`character_id`、`dimensions`、`anchor` 与索引占位一致（立绘 500×760、背景 1920×1080；`anchor` 缺省语义 `bottom_center`）；
   - 新增立绘必须是 500×760 画布；导入后保留 `test_only`，不会自动变成可发行；
   - 33 项异步/同步校验（`validate_assets`）含 SHA256、路径越界、图像尺寸/透明度、音频 ffprobe 时长。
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

# 2. 只读预检（不写入游戏目录）
uv run --locked python -m tools.import_assets --handoff handoff/windows-s0
#    期望：逐项校验 manifest/license/文件/SHA256/尺寸或时长；test_only、待审、越界、路径不符会直接失败

# 3. 作者审核（视觉/听觉 + 授权分别确认）
#    Agent 不得自行把 quality_status 改为 approved，也不得把 test_only 改为 false

# 4. 作者批准后导入
uv run --locked python -m tools.import_assets --handoff handoff/windows-s0 --apply

# 5. 回归
uv run --locked python -m tools.validate_assets --probe-audio
uv run --locked python -m tools.validate_storyboard
uv run --locked python -m tools.check_dialogue --strict
uv run --locked python -m tools.release_gate        # 仍应在正式剧情/素材未批准时拦截
RENPY_SDK=... bash tools/test_renpy.sh

# 6. 记录实际 SHA256、来源、模型/工作流版本、人工审核结论到 docs/windows/ 与本地交付记录
```

## 交付契约要点（以固定核心提交为准）

- 交付根 `handoff/windows-s0/`，清单根键 `assets` / `licenses`，按 `asset_id` 关联。
- 每个素材：`asset_id`、`type`、`relative_path`（相对交付根）、`dimensions` 或 `duration`、`source`、`model_version`、`quality_status`、`license_status`、`sha256`；立绘另需 `character_id`，可选 `anchor`。
- 许可独立记录：`status`、`terms`、`evidence`。
- 所有测试素材 `test_only: true`，先 `generated/pending`；作者审核后才进入 `approved`。
- 立绘透明 PNG/WebP，500×760，同角色固定锚点；背景/ CG 1920×1080；BGM 目标 30–60 秒（20–30 秒仅首测）；保留 WAV 与工作流 JSON/预览。
- 原交付文件保留，不覆盖；导入到 `game/images/imported/`、`game/audio/imported/` 并重算路径与索引。

## 待作者/Windows 端解决

- 提供真实交付目录（或可复现的固定核心提交重建说明与哈希），否则本端无法完成真实素材验收；
- 确认 A 微笑立绘与日夜背景为第一优先，其它实验列非阻塞；
- 明确授权范围（发行平台、AI 披露），许可以人工审核结论为准。
