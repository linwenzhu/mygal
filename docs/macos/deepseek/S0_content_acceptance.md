# MyGal S0-macOS 内容端（DeepSeek Harness）验收报告

2026-12-04 · 分支 `feature/s0-macos-content` · 代码基线 `0feddb9` + main 管理文档（`949b3cc`、`7bbcd0f`，仅在本分支合并，未合并 main）

## 结论

**本轮可独立完成的部分通过；按 22:24 调度完成残余小修与干净环境回归后暂停，双机素材集成仍阻塞于 Windows 无真实交付。**

- DeepSeek Harness 与 `oh-story-dsh` 已真实安装、插件在运行会话中生效；`oh_story_role` 实际调用两次（首轮缺材料、第二轮内联后成功），`oh_story_bundled_reference` 仅在工具清单可见、**未单独调用**；共享 `.agents/skills` 被 DSH 识别。headless 隔离 profile 无法承载该 Web 工作台插件（如实记录为限制）。
- 原版 `renpy-storyboard` 与 MyGal 适配版在同一输入上各产出一份分镜，schema 校验通过，负例可被拦截；未覆盖 SC001 基准稿与既有 A/B/C 对照。
- 用现有夹具完成一次真实“创作→独立审稿→修订→结构化→分镜”流程，产出 SC002 候选（686 汉字）与审稿记录；未接入游戏、未进入正式状态。
- 审阅报告列出的工程问题已修复：`check_dialogue --strict`、控制流环检测、立绘替换尺寸/锚点、`test_only` 强制保留、发行门禁、README/AGENTS 管理入口。
- 22:24 残余项已完成：`import_assets` 的 S0 `test_only` 不得降级（遗漏或 false 均强制保留）及结构预检/双批准语义、公开构建 fail-closed 入口与干净暂存、strict 段内提前 jump/return 与“合法但非源稿目标”负例、验收总述与凭据处理更正。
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
| 自动化测试 | 通过 | pytest 52 passed；四个校验器 + `--strict` 通过；`release_gate` 按预期 exit 1；构建入口 internal 通过、public 按预期阻断；Ren'Py lint exit 0，原生用例 5 项 32 断言通过。 [测试证据](evidence/test-results.txt) · [Ren'Py](evidence/renpy-tests-dsh.txt) |
| 双机素材 | 阻塞 | 远端无 `feature/s0-windows-assets`，无 `handoff/windows-s0/`，无真实素材与作者批准；已用合成/未批准包演练结构预检、双批准导入失败、干净暂存与负例，并写好到位后流程。 [预检准备](windows_handoff_preflight.md) · [演练证据](evidence/handoff-dry-run.txt) |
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

## 实际测试结果

固定提交 **`8c0687e`** 后，在 `/tmp/mygal-clean-regression` 的独立 detached worktree（干净 `git status`、`uv sync --locked`）复跑；`test-results.txt`、`build-entry.txt`、`renpy-tests-dsh.txt` 均已刷新为该次干净复跑日志，过程与命令见 [evidence/clean-regression.txt](evidence/clean-regression.txt)。结果：

```text
uv run --locked python -m pytest -q                52 passed
uv run --locked python -m tools.validate_assets --probe-audio   Assets: 10 verified
uv run --locked python -m tools.validate_story                  Story scenes: 1 verified
uv run --locked python -m tools.validate_storyboard             Storyboard scenes: 1 verified
uv run --locked python -m tools.check_dialogue                  48 verified
uv run --locked python -m tools.check_dialogue --strict         48 verified (exit 0)
uv run --locked python -m tools.release_gate                    exit 1，按预期阻断 fixture 树
uv run --locked python -m tools.build_entry --channel internal --dry-run   exit 0
uv run --locked python -m tools.build_entry --channel public --dry-run     exit 1（预期阻断）
RENPY_SDK=.local/sdks/renpy-8.6.2-sdk bash tools/test_renpy.sh
  Lint exit 0；Test cases 1/1/3 passed；Assertions 11/8/13 passed
```

SC002 候选在临时工程副本中：`Story scenes: 2 verified`、`Storyboard scenes: 2 verified`、`Assets: 10 verified`、`check_dialogue` 48（非严格跳过未集成候选）；`--strict` 正确拒绝未集成候选；负例（不存在 line_id）被拒。详见 [SC002 校验记录](../../../evaluations/dsh/SC002/SC002-validation.md)。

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
  - 随后一个证据提交：固定提交 `8c0687e` 的干净工作树复跑日志（clean-regression/test-results/build-entry/renpy-tests/handoff）与本报告更新。
- 复现：`uv sync --locked`（需 `UV_CACHE_DIR` 指向可写目录）、`bash tools/install_skills.sh`、`uv run --locked python -m pytest -q`，再按本报告“实际测试结果”逐条运行；Ren'Py 需把 `RENPY_SDK` 指到 8.6.2 SDK 后 `bash tools/test_renpy.sh`。
- 证据目录：[evidence/](evidence/)（[干净复跑说明](evidence/clean-regression.txt)、[测试结果](evidence/test-results.txt)、[Ren'Py 日志](evidence/renpy-tests-dsh.txt)、[构建入口](evidence/build-entry.txt)、插件安装、headless、去味诊断、会话工具遥测、[素材预检/导入/暂存演练](evidence/handoff-dry-run.txt)）。
