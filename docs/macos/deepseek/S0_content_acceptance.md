# MyGal S0-macOS 内容端（DeepSeek Harness）验收报告

2026-12-04 · 分支 `feature/s0-macos-content` · 代码基线 `0feddb9` + main 管理文档（`949b3cc`、`7bbcd0f`，仅在本分支合并，未合并 main）

## 结论

**Windows S0 素材已交付且获作者批准，已完成结构预检、导入、全量校验与 Mac/Windows 内部包构建；Mac 解压包两条路径与跨进程读档通过，Windows 包待 Windows 真机验收。S0 整体仍未通过（许可/公开发行未批准、双机未闭环）。**

- DeepSeek Harness 与 `oh-story-dsh` 已真实安装、插件在运行会话中生效；`oh_story_role` 实际调用两次（首轮缺材料、第二轮内联后成功），`oh_story_bundled_reference` 仅在工具清单可见、**未单独调用**；共享 `.agents/skills` 被 DSH 识别。headless 隔离 profile 无法承载该 Web 工作台插件（如实记录为限制）。
- 原版 `renpy-storyboard` 与 MyGal 适配版在同一输入上各产出一份分镜，schema 校验通过，负例可被拦截；未覆盖 SC001 基准稿与既有 A/B/C 对照。
- 用现有夹具完成一次真实“创作→独立审稿→修订→结构化→分镜”流程，产出 SC002 候选（686 汉字）与审稿记录；未接入游戏、未进入正式状态。
- 审阅报告列出的工程问题已修复：`check_dialogue --strict`、控制流环检测、立绘替换尺寸/锚点、`test_only` 强制保留、发行门禁、README/AGENTS 管理入口。
- 22:24 残余项已完成：`import_assets` 的 S0 `test_only` 不得降级（遗漏或 false 均强制保留）及结构预检/双批准语义、公开构建 fail-closed 入口与干净暂存、strict 段内提前 jump/return 与“合法但非源稿目标”负例、验收总述与凭据处理更正。
- 22:33 残余项已完成：`build_entry` 的 `--out` 安全限制（禁止覆盖任意既有目录/源码目录/符号链接，复用专用目录须验证项目构建标记）、S0 新 asset_id 同样强制 `test_only: true`、内部集成入口改用严格台词检查。本轮只验证 staging/门禁，未运行 SDK distribute，不宣称打包或双机实机通过。
- 全套 Python 校验、严格模式、发行门禁（按预期拦截 fixture 树）、构建入口门禁与 Ren'Py Lint/5 项原生用例 32 断言重跑通过；固定提交后另在干净工作树复跑并留证。
- 未做：真实 Windows 素材导入（无交付）、作者审美/正式批准、桌面工作台 UI 目视验收、正式剧本入库、SC002 接入游戏。

## 继承与不重复

Codex 核心工程（`0feddb9`）的工程、契约、SC001 基准稿、A/B/C 对照、核心验收报告均原样保留，本轮不重做。两份验收报告并存：核心端 [S0_macos_acceptance.md](../S0_macos_acceptance.md)，内容端即本文件。管理文档 `docs/management/`、`docs/tasks/`、`docs/reviews/` 只从 main 合入，未修改。

## 任务对照

| 任务 | 状态 | 实际结果与证据 |
| --- | --- | --- |
| MD01 环境 | 通过 | DSH 0.2.2-rc.5、内置 Node 24.21.0/pnpm 11.28.5、系统 Node 26.12.1、uv 0.12.7/Python 3.12.14、Ren'Py 8.6.2.26112614、FFmpeg 9.1、Git 2.55.0；SDK 在工作区 `.local/`，未改系统 Python、未装大型模型。 [M01](M01_dsh_environment.md) |
| MD02 Oh Story DSH | 通过（含限制） | `@oh-story/dsh@0.1.30`（上游 `45d3ee0`，MIT，DSH `>=0.2.2-rc.5`）隔离装 + 正式装；`application: applied`；`oh_story_role` 复审 SC002；`oh_story_bundled_reference` 未单独调用。headless 隔离 profile 因缺 `webServer` 无法激活。共享 Skill 支持、项目同名 Skill 优先、hook 只作用于 Oh Story 布局。 [M03](M03_oh_story_dsh.md) · [安装证据](evidence/oh-story-dsh-install.txt) · [headless 证据](evidence/oh-story-dsh-headless-isolated.log) |
| MD03 分镜 | 通过 | 原版与适配版各读 SKILL/模板/三个 references；同一 SC002 输入产出 7 镜原版 Markdown 与 8 镜适配 Markdown+YAML；`validate_storyboard` 通过、负例被拒、35/35 line_id 一致；未改 SC001 与 A/B/C。 [M07](M07_storyboard_dsh.md) · [校验记录](../../../evaluations/dsh/SC002/SC002-validation.md) |
| MD04 创作与审稿 | 通过（技术） | 加载 `$mygal-avg`、`$story-short-write`、`$story-review`、`$story-deslop`；主审+独立角色复审，2 处必须改+3 处建议改已处理；686 汉字，状态 reviewing/internal_test，未入库。 [M04](M04_creation_flow.md) · [审稿记录](../../../evaluations/dsh/SC002/DSH-SC002-review.md) |
| 工程问题修复 | 通过 | 见下节“审阅问题修复”；代码与负例测试在本分支。 |
| 自动化测试 | 通过 | pytest 64 passed；四个校验器 + `--strict` 通过；`release_gate` 按预期 exit 1；构建入口 internal 通过（严格台词）、public 按预期阻断，`--out` 危险路径被拒；Ren'Py lint exit 0，原生用例 5 项 32 断言通过。 [测试证据](evidence/test-results.txt) · [Ren'Py](evidence/renpy-tests-dsh.txt) |
| 双机素材 | 已交付并集成（Windows 真机待验收） | Windows `6e76047` 交付 10 项素材；Mac 最新导入器预检 10/10 通过；作者批准质量+S0 内部测试使用后导入；Mac/Windows 内部包已构建，Mac 解压包 32 断言与跨进程读档通过，Windows 包待同版本真机验收。公开发行权仍 pending。 [审核单](S0_windows_handoff_review.md) · [批准记录](S0_windows_handoff_approval.md) · [预检证据](evidence/windows-preflight.txt) · [构建证据](evidence/build-packages.txt) |
| 交付物 | 通过 | 本报告、M01/M03/M04/M07、SC002 全部产物、证据文件、代码与测试。 |

## 审阅问题修复（P0/P1 + 22:24 残余）

| 审阅问题 | 处理 | 验证 |
| --- | --- | --- |
| P0 集成：核心树缺管理目录 | 从 `origin/main` 合入 `docs/management/`、`docs/tasks/`、`docs/reviews/`（含 `7bbcd0f`），只在本分支，冲突无 | `git log --graph` 合并提交；三目录文件齐全 |
| P0 权限门禁：测试素材可发行风险 | `tools/release_gate.py` 阻断 `test_only`、未批准剧本、fixture 集成、未入库媒体 | `release_gate` 在当前树 exit 1 并列出原因；`tests/test_release_gate.py` 3 项 |
| P0 立绘替换规格 | `import_assets` 强制替换项 `type/character_id/dimensions/anchor` 一致，新增立绘 500×760；`validate_assets` 校验 `anchor` 枚举 | 负例覆盖尺寸/锚点/新画布 |
| P1 `check_dialogue` 缺口 | `--strict`：缺失 `.rpy`、孤儿场景/标签、段末普通跳转、无 next/choice 的 return、未定义跳转全检；默认行为不变 | 真实树 `--strict` 48 项通过；临时树拒绝未集成 SC002 |
| P1 有限状态：循环路径 | `validate_story` 增加控制流环检测 | 负例 `test_rejects_control_flow_cycle` |
| P1 README/AGENTS 入口 | 管理文档入口更新到 `docs/management/`，补严格模式、构建入口与“Launcher 可绕过”说明 | 文档 diff |
| P1 DSH 兼容 | 已安装并验证；限制 headless 场景；共享 Skill/hook/状态兼容性写明 | 见 M03 |
| 22:24 P1 `test_only` 降级 | `import_assets` 替换既有 `test_only` 占位时强制保留 `true`（incoming 遗漏或 false 均不降级）；正式转正另经作者批准 | 负例 `test_import_never_downgrades_test_only`、`..._when_omitted` |
| 22:24 P1 预检文档与语义 | 默认预检改为结构预检：未批准条目列 Pending、不阻断结构校验；`--apply` 仍要求质量+许可双批准；内部测试允许 `test_only` 但不可发行；未审批只能结构预检 | 负例 `test_import_dry_run_allows_unapproved_handoff`；实际未批准包演练 |
| 22:24 P1 公开构建入口 | 新增 `tools/build_entry.py`：public fail-closed 先跑 strict/素材/分镜/release gate，失败即中止；internal 单独出包；干净暂存只复制清单索引媒体，排除旧占位/旧导入媒体，源树只读 | `tests/test_build_entry.py` 5 项；internal dry-run 通过、public dry-run 阻断 |
| 22:24 P2 strict 控制流 | 段内提前 `jump`/`return` 拒绝；跳转到合法但非源稿目标拒绝；限定 S0 生成语法，不是通用 Ren'Py AST | 负例 `..._rejects_early_jump`、`..._rejects_early_return`、`..._rejects_wrong_legal_target` |
| 22:24 P2 验收总述/凭据 | 更正 `oh_story_bundled_reference` 未单独调用；隔离凭据副本只在 gitignore 的 `.local/`、未打印未入库、用后删除 | 本报告第 1 节、M03；`git ls-files` 无 `.local/` |
| 22:33 P0 构建输出安全 | `build_entry` 不再对任意 `--out` 递归删除：输出只能是新建目录，或复用带本项目管理标记的 `.local/build/<channel>`；story/assets/handoff/game/.git 等源码目录、外部已有目录、symlink 一律拒绝 | 负例 `test_refuses_existing_project_directory`、`..._new_directory_inside_protected_tree`、`..._existing_external_directory`、`..._symlinked_output`、`..._dedicated_directory_without_marker`、`..._reuse_with_wrong_channel`；实际 `--out story` 被拒且未删除 |
| 22:33 P1 新 ID test_only | S0 导入（替换与全新 asset_id）一律写入 `test_only: true`，清单遗漏或 false 均不转正 | 负例 `test_import_new_asset_forced_test_only`、`..._when_omitted` |
| 22:33 P1 内部入口严格检查 | internal gate 改用 `check_dialogue(strict=True)`，未集成场景不能进入内部集成包 | 负例 `test_internal_gate_requires_strict_dialogue`；真实树 internal 仍通过 |
| 22:33 证据边界 | 只验证 staging 与门禁，未运行 SDK distribute，不冒充打包/ZIP/双机证据 | 本报告与 `evidence/build-entry.txt` 明确标注；真实素材到位后再做实际构建与实机 |
| P2 Markdown/YAML 漂移 | 新增候选保持同源并逐行核对；SC001 漂移留待后续扩展 | SC002 一致性 35/35 |

## 22:24 残余修复的具体行为

1. **结构预检与导入分离**
   - `python -m tools.import_assets`（dry run）输出 `Handoff: N assets structurally verified (dry run)` 与 `Pending approval (not importable yet)` 清单，exit 0；结构错误（尺寸/锚点/SHA/路径）仍直接失败。
   - `--apply` 在任何条目未双批准时失败并列出条目，exit 1；成功导入后 `test_only` 在替换既有占位时保持 `true`。
2. **公开构建入口**
   - `python -m tools.build_entry --channel public --dry-run` 收集全部门禁失败后输出 `Public build gate: blocked`，exit 1；fixture 树被 `test_only`、fixture 场景两类原因阻断。
   - `--channel internal --dry-run` 输出 `Build gate: passed (internal)`、`Copied media: 10`，exit 0。
   - 非 dry-run 时先写干净暂存目录（`BUILD_CHANNEL.txt` 记录 channel/source commit/时间），只有显式给 `--sdk` 才尝试 Ren'Py distribute；distribute 命令形式从 SDK 文档与 `launcher/game/distribute.rpy` 确认。
   - 这不是全局拦截：README/AGENTS 明确 Launcher 或手动打包可绕过，不能据此宣称已验收。
3. **S0 strict 限定**
   - `check_dialogue --strict` 仍只针对 S0 生成器的单语句、四空格缩进语法；段内提前控制流和合法但错误的目标会被拒绝，复杂条件/跨场景控制流留给后续核心端。
4. **22:33 构建输出安全与隔离**
   - `build_entry` 先 `validate_out_dir`：拒绝源根/祖先、`game/` 内、`story/assets/handoff/.git/docs/tools/tests/evaluations` 等受保护目录（即使尚不存在）、symlink、其他已有目录。
   - 只有 `<root>/.local/build/<channel>` 可被复用，且必须含本项目管理标记 `BUILD_CHANNEL.txt` 且 channel 匹配；否则拒绝。其它输出路径必须不存在，因此不会删除用户数据。
   - 内部集成入口改用严格台词检查；S0 新素材导入同样强制 `test_only: true`。
   - 本轮未运行 `--sdk`/distribute，也没有 ZIP 哈希或双机记录；staging 成功只说明门禁与媒体隔离成立。

## 实际测试结果

固定提交 **`bc003f3`** 后，在 `/tmp/mygal-clean-regression3` 的独立 detached worktree（干净 `git status`、`uv sync --locked`）复跑；`test-results.txt`、`build-entry.txt`、`renpy-tests-dsh.txt` 均已刷新为该次干净复跑日志，过程与命令见 [evidence/clean-regression.txt](evidence/clean-regression.txt)。结果：

```text
uv run --locked python -m pytest -q                64 passed
uv run --locked python -m tools.validate_assets --probe-audio   Assets: 10 verified
uv run --locked python -m tools.validate_story                  Story scenes: 1 verified
uv run --locked python -m tools.validate_storyboard             Storyboard scenes: 1 verified
uv run --locked python -m tools.check_dialogue                  48 verified
uv run --locked python -m tools.check_dialogue --strict         48 verified (exit 0)
uv run --locked python -m tools.release_gate                    exit 1，按预期阻断 fixture 树
uv run --locked python -m tools.build_entry --channel internal --dry-run   exit 0
uv run --locked python -m tools.build_entry --channel public --dry-run     exit 1（预期阻断）
uv run --locked python -m tools.build_entry --channel internal --out story --dry-run
                                                              exit 2（拒绝受保护目录，未删除）
# clean tree safety negatives: existing external dir / symlink / protected story
#   all exit 2; sentinel file and story/ intact; see evidence/build-entry.txt
RENPY_SDK=.local/sdks/renpy-8.6.2-sdk bash tools/test_renpy.sh
  Lint exit 0；Test cases 1/1/3 passed；Assertions 11/8/13 passed
```

SC002 候选在临时工程副本中：`Story scenes: 2 verified`、`Storyboard scenes: 2 verified`、`Assets: 10 verified`、`check_dialogue` 48（非严格跳过未集成候选）；`--strict` 正确拒绝未集成候选；负例（不存在 line_id）被拒。详见 [SC002 校验记录](../../../evaluations/dsh/SC002/SC002-validation.md)。

## 双端交付集成（作者批准后执行）

### 取回与预检

- 来源：`origin/feature/s0-windows-assets` 固定提交 `6e76047`；只取 `handoff/windows-s0/`（21 MB，10 项素材 + RAW WAV + workflows + previews）与 `docs/windows/` 证据；原始 pending 清单快照在 [evidence/windows-original/](evidence/windows-original/)，未修改 Windows 原始记录。
- 最新 Mac `import_assets` 结构预检：`10 assets structurally verified (dry run)`，10 项 pending；`validate_assets(handoff, probe_audio=True)` 通过 SHA256/尺寸/透明度/音频时长/ID/替换规格校验。详见 [审核单](S0_windows_handoff_review.md) 与 [预检证据](evidence/windows-preflight.txt)。
- 视觉复核记录了客观差异：夜景与日景构图不完全一致；立绘表情为同种子 txt2img + 共用 alpha，非冻结身体局部重绘。许可：7 项 Illustrious 输出、ACE-Step BGM、2 项自制 SFX 均为 pending。

### 作者批准

- 作者在会话中明确选择：**批准全部 10 项（质量 + 仅 S0 内部测试使用），按现状导入并构建内部包**。
- 记录在 [S0_windows_handoff_approval.md](S0_windows_handoff_approval.md)：10 项 asset_id + SHA256、来源 commit、批准范围（内部使用；**公开发行未批准**）、已知接受项（夜景构图差异、同种子表情）。
- 未自我批准：批准记录明确写的是作者决定；`test_only` 在导入后仍为 true。

### 导入与校验

- 更新导入用的 `handoff/windows-s0/manifest.yaml`（quality approved）与 `licenses.yaml`（仅内部测试使用 approved，terms/evidence 写明范围与批准记录）；apply 导入 10 项到 `game/images/imported/`、`game/audio/imported/`，旧占位保留但不进包。
- `pytest` 64 passed（导入后适配了 3 个依赖旧占位路径的测试）；`validate_assets --probe-audio` 10 verified；`validate_story` / `validate_storyboard` 1/1；`check_dialogue` / `--strict` 48/48；`release_gate` 与 public 构建入口仍按预期阻断（test_only、fixture 剧本、旧未索引媒体）。见 [证据](evidence/integration-post-import.txt)。
- Ren'Py Lint exit 0；源工程 5 项原生用例 32 断言通过。见 [证据](evidence/renpy-source-real-assets.txt)。

### 内部包构建与 Mac 实机（解压包）

- 在固定提交 **`8abf492`** 的独立干净 worktree（`/tmp/mygal-clean-build`）用 `build_entry --channel internal --out .local/build/h5 --sdk ... --packages mac,win` 构建：门禁通过，staged 10 个索引媒体，排除 10 个旧占位/未索引媒体；实际 SDK distribute 输出 `All packages have been built`。源码提交、素材清单、包内容核对见 [build-packages.txt](evidence/build-packages.txt)。
- 产物（不提交二进制，交付区 `.local/build/final/`）：
  - `MyGal-S0-mac.zip` 48,457,681 bytes · SHA256 `56680c69157fd3343d66b9b791ff6d80c4d3f1512c5f15e2cf3bb5decd1185c7`
  - `MyGal-S0-win.zip` 37,980,231 bytes · SHA256 `ac7868ce657600feea4745532a34ba100aa1249cf12bdd4e18b561e4d0c7f472`
  - 两个包都只含 10 个导入素材、0 个旧占位，Windows 包含 `MyGal.exe`。
- 解压 Mac 包后，用 `MyGal.app/Contents/MacOS/MyGal <autorun> test ...` 在全新独立存档目录跑 3 个进程：`s0.save_and_stay` 11 断言、重启进程 `s0.reload_and_return` 8 断言（跨进程读档走另一条路线）、`rollback/preferences/ATL` 13 断言，共 32 断言全部 PASSED。证据：[mac-package-tests.txt](evidence/mac-package-tests.txt)，截图：[mac-package/](evidence/mac-package/)。
- Windows ZIP 已就绪，待转交 Windows 端用同一 Ren'Py 版本实机验收；不在 Git 中保存二进制包。

### 尚未闭环

- Windows 真机对内部 ZIP 的两路线/读档/中文/音画/快进/回滚验证：待把 `.local/build/final/MyGal-S0-win.zip`（SHA256 `ac7868ce657600feea4745532a34ba100aa1249cf12bdd4e18b561e4d0c7f472`）转交 Windows 端。
- 公开发行许可仍 pending；夜景同机位与立绘局部一致性是否需重做由作者/后续决定；S0 整体不合并 main、不启动 S1。

## 权限与许可

- `renpy-storyboard`：作者已确认复用/适配授权，范围限 MyGal 内 Skill、模板与知识库，不扩展完整 renpy-agent（UNLICENSED）；未公开分发上游原文。
- Oh Story 0.13.1 / oh-story-dsh 0.1.30：MIT；`tools/install_skills.sh` 固定 `545d022`，插件上游 `45d3ee0`。插件安装在 DSH profile，不进入仓库。
- 项目素材仍为 `test_only` 占位，字体 OFL 随附许可，未新增真实素材与授权。
- 未提交密钥、模型、缓存或 `.local/`、`~/.dsh` 内容。隔离 headless 验证用到的凭据副本只临时放在工作区 `.local/dsh-home/`（gitignore 内），未打印明文、未入库，用后已删除。

## 状态隔离与未覆盖

- `story/`、`storyboard/scenes/SC001.*`、`storyboard/comparison/*`、`game/*` 未改；SC002 候选只在 `evaluations/dsh/`。
- 未写正式剧情追踪、未归档正式稿、未更新作者记忆、未创建 Oh Story `追踪/`。
- 未做作者审美评分与正式批准；`evaluations/blind_scores.csv` 保持空表。
- 未启动 S1，不把 SC001/SC002 不同场景当作模型对照。
- 桌面工作台四页卡未目视验收；插件内置技能 DSH 桥接版被项目同名 Skill 遮蔽，切换需 `DSH_AGENTS_HOME` 并新开会话。

## 待核心契约/跨端事项

1. Windows 真实交付（10 项 SC001 素材、作者可审预览、许可、真实工具验证）到位后，按 [预检流程](windows_handoff_preflight.md) 结构预检 → 作者双批准 → 导入，再用 `tools.build_entry` 重建内部包并复跑 Ren'Py 双路径/存档测试；记录实际 SHA256。
2. 正式剧本审批字段与 `story/approved/` 目录约定需核心端确认；SC002 不必接入游戏，本轮不启动 S1。
3. 更复杂的跨场景/条件控制流、Markdown↔YAML 自动同源、Git 门禁等属后续扩展，按审阅意见留给核心端。
4. 本轮完成后暂停独立开发，等作者通知真实交付与审核结果，不循环检查 Windows。

## 提交与复现

- 分支：`feature/s0-macos-content`（基于 `0feddb9`，合并 `949b3cc`、`7bbcd0f` 管理文档；未合并 main、未强推）。
- 本轮提交（按时间顺序）：
  - `ecd2386` fix: harden dialogue, story and asset gates for S0 integration
  - `1998ea0` content: add DSH SC002 candidate with review and storyboards
  - `dd53c85` docs: record DSH content acceptance, evidence and Windows preflight
  - `8c0687e` fix: finish S0 residual gates and add fail-closed build entry（22:24 残余修复）
  - `46de258` docs: record clean-commit regression evidence for S0 content
  - `bc003f3` fix: make build output safe and keep S0 imports isolated（22:33 残余修复：`--out` 安全、新 ID `test_only`、内部严格检查）
  - `9b2b68e` docs: refresh clean-regression evidence for build-output safety
  - `371df0e` content: bring Windows S0 handoff for pending review（只取 handoff/windows-s0 + docs/windows，原始 pending 快照保留）
  - `8abf492` content: import approved Windows S0 assets and build internal packages（作者批准记录、10 项导入、测试适配、Mac/Windows 内部包）
  - 随后一个证据提交：`8abf492` 干净 worktree 的最终构建与 Mac 解压包复测日志、包 SHA256 与本报告更新。
- 复现：`uv sync --locked`（需 `UV_CACHE_DIR` 指向可写目录）、`bash tools/install_skills.sh`、`uv run --locked python -m pytest -q`，再按本报告“实际测试结果”逐条运行；Ren'Py 需把 `RENPY_SDK` 指到 8.6.2 SDK 后 `bash tools/test_renpy.sh`。
- 证据目录：[evidence/](evidence/)（[干净复跑说明](evidence/clean-regression.txt)、[测试结果](evidence/test-results.txt)、[Ren'Py 日志](evidence/renpy-tests-dsh.txt)、[构建入口](evidence/build-entry.txt)、插件安装、headless、去味诊断、会话工具遥测、[素材预检/导入/暂存演练](evidence/handoff-dry-run.txt)）。
