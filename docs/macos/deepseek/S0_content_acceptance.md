# MyGal S0-macOS 内容端（DeepSeek Harness）验收报告

2026-12-04 · 分支 `feature/s0-macos-content` · 代码基线 `0feddb9` + 最新 main 管理文档（`949b3cc`，仅在本分支合并，未合并 main）

## 结论

**内容端 S0 本轮通过可独立完成的部分，双机素材集成仍阻塞于 Windows 无真实交付。**

- DeepSeek Harness 与 `oh-story-dsh` 已真实安装、插件在运行会话中生效，`oh_story_role`、`oh_story_bundled_reference` 工具与插件技能实际调用；共享 `.agents/skills` 被 DSH 识别。headless 隔离 profile 无法承载该 Web 工作台插件（如实记录为限制）。
- 原版 `renpy-storyboard` 与 MyGal 适配版在同一输入上各产出一份分镜，schema 校验通过，负例可被拦截；未覆盖 SC001 基准稿与既有 A/B/C 对照。
- 用现有夹具完成一次真实“创作→独立审稿→修订→结构化→分镜”流程，产出 SC002 候选（686 汉字）与审稿记录。
- 审阅报告列出的工程问题已修复：`check_dialogue --strict`、控制流环检测、立绘替换尺寸/锚点、`test_only` 保留、发行门禁、README/AGENTS 管理入口；自动化测试 25→41 项全部通过。
- 全套 Python 校验、严格模式、发行门禁（按预期拦截 fixture 树）、Ren'Py Lint 与 5 项原生用例 32 断言在本机重跑通过。
- 未做：真实 Windows 素材导入（无交付）、作者审美/正式批准、桌面工作台 UI 目视验收、正式剧本入库。

## 继承与不重复

Codex 核心工程（`0feddb9`）的工程、契约、SC001 基准稿、A/B/C 对照、核心验收报告均原样保留，本轮不重做。两份验收报告并存：核心端 [S0_macos_acceptance.md](../S0_macos_acceptance.md)，内容端即本文件。管理文档 `docs/management/`、`docs/tasks/`、`docs/reviews/` 只从 main 合入，未修改。

## 任务对照

| 任务 | 状态 | 实际结果与证据 |
| --- | --- | --- |
| MD01 环境 | 通过 | DSH 0.2.2-rc.5、内置 Node 24.21.0/pnpm 11.28.5、系统 Node 26.12.1、uv 0.12.7/Python 3.12.14、Ren'Py 8.6.2.26112614、FFmpeg 9.1、Git 2.55.0；SDK 在工作区 `.local/`，未改系统 Python、未装大型模型。 [M01](M01_dsh_environment.md) |
| MD02 Oh Story DSH | 通过（含限制） | `@oh-story/dsh@0.1.30`（上游 `45d3ee0`，MIT，DSH `>=0.2.2-rc.5`）隔离装 + 正式装；`application: applied`；实际调用 `oh_story_role` 复审 SC002。headless 隔离 profile 因缺 `webServer` 无法激活，已记录。共享 Skill 支持、项目同名 Skill 优先、hook 只作用于 Oh Story 布局。 [M03](M03_oh_story_dsh.md) · [安装证据](evidence/oh-story-dsh-install.txt) · [headless 证据](evidence/oh-story-dsh-headless-isolated.log) |
| MD03 分镜 | 通过 | 原版与适配版各读 SKILL/模板/三个 references；同一 SC002 输入产出 7 镜原版 Markdown 与 8 镜适配 Markdown+YAML；`validate_storyboard` 通过、负例被拒、35/35 line_id 一致；未改 SC001 与 A/B/C。 [M07](M07_storyboard_dsh.md) · [校验记录](../../../evaluations/dsh/SC002/SC002-validation.md) |
| MD04 创作与审稿 | 通过（技术） | 加载 `$mygal-avg`、`$story-short-write`、`$story-review`、`$story-deslop`；主审+独立角色复审，2 处必须改+3 处建议改已处理；686 汉字，状态 reviewing/internal_test，未入库。 [M04](M04_creation_flow.md) · [审稿记录](../../../evaluations/dsh/SC002/DSH-SC002-review.md) |
| 工程问题修复 | 通过 | 见下节“审阅问题修复”；代码与负例测试在本分支。 |
| 自动化测试 | 通过 | pytest 41 passed；四个校验器 + `--strict` 通过；`release_gate` 按预期 exit 1；Ren'Py lint exit 0，原生用例 5 项 32 断言通过。 [测试证据](evidence/test-results.txt) · [Ren'Py](evidence/renpy-tests-dsh.txt) |
| 双机素材 | 阻塞 | 远端无 `feature/s0-windows-assets`，无 `handoff/windows-s0/`，无真实素材与作者批准；已用合成包演练预检/导入/负例并写好到位后流程。 [预检准备](windows_handoff_preflight.md) · [演练证据](evidence/handoff-dry-run.txt) |
| 交付物 | 通过 | 本报告、M01/M03/M04/M07、SC002 全部产物、证据文件、代码与测试。 |

## 审阅问题修复（P0/P1）

| 审阅问题 | 处理 | 验证 |
| --- | --- | --- |
| P0 集成：核心树缺管理目录 | 从 `origin/main` 合入 `docs/management/`、`docs/tasks/`、`docs/reviews/`，只在本分支，冲突无 | `git log --graph` 合并提交；三目录文件齐全 |
| P0 权限门禁：测试素材可发行风险 | 新增 `tools/release_gate.py`：`test_only`、未批准剧本、fixture 集成、未入库媒体全部阻断；README/AGENTS 规定公开构建前必须运行 | `release_gate` 在当前树 exit 1 并列出原因；`tests/test_release_gate.py` 3 项 |
| P0 立绘替换规格 | `import_assets` 强制替换项 `type/character_id/dimensions/anchor` 一致，新增立绘 500×760；`validate_assets` 校验 `anchor` 枚举 | 负例测试覆盖尺寸/锚点/新画布 |
| P1 `check_dialogue` 缺口 | 新增 `--strict`：缺失 `.rpy`、孤儿场景/标签、段末普通跳转、无 next/choice 的 return、未定义跳转全检；默认行为不变 | 真实树 `--strict` 48 项通过；临时树拒绝未集成 SC002 |
| P1 有限状态：循环路径 | `validate_story` 增加控制流环检测 | 负例 `test_rejects_control_flow_cycle` |
| P1 README/AGENTS 入口 | 管理文档入口更新到 `docs/management/`，补严格模式与发行门禁约定 | 文档 diff |
| P1 DSH 兼容 | 已安装并验证，限制了 headless 场景，共享 Skill/hook/状态兼容性写明 | 见 M03 |
| P2 Markdown/YAML 漂移 | 本轮新增候选保持同源并逐行核对；SC001 的漂移问题留待后续扩展 | SC002 一致性 35/35 |

## 实际测试结果

```text
uv run --locked python -m pytest -q                41 passed in 1.67s
uv run --locked python -m tools.validate_assets --probe-audio   Assets: 10 verified
uv run --locked python -m tools.validate_story                  Story scenes: 1 verified
uv run --locked python -m tools.validate_storyboard             Storyboard scenes: 1 verified
uv run --locked python -m tools.check_dialogue                  48 verified
uv run --locked python -m tools.check_dialogue --strict         48 verified (exit 0)
uv run --locked python -m tools.release_gate                    exit 1，按预期阻断 fixture 树
RENPY_SDK=.local/sdks/renpy-8.6.2-sdk bash tools/test_renpy.sh
  Lint exit 0；Test cases 1/1/3 passed；Assertions 11/8/13 passed
```

SC002 候选在临时工程副本中：`Story scenes: 2 verified`、`Storyboard scenes: 2 verified`、`Assets: 10 verified`、`check_dialogue` 48（非严格跳过未集成候选）；`--strict` 正确拒绝未集成候选；负例（不存在 line_id）被拒。详见 [SC002 校验记录](../../../evaluations/dsh/SC002/SC002-validation.md)。

## 权限与许可

- `renpy-storyboard`：作者已确认复用/适配授权，范围限 MyGal 内 Skill、模板与知识库，不扩展完整 renpy-agent（UNLICENSED）；未公开分发上游原文。
- Oh Story 0.13.1 / oh-story-dsh 0.1.30：MIT；`tools/install_skills.sh` 固定 `545d022`，插件上游 `45d3ee0`。插件安装在 DSH profile，不进入仓库。
- 项目素材仍为 `test_only` 占位，字体 OFL 随附许可，未新增真实素材与授权。
- 未提交密钥、模型、缓存或 `.local/`、`~/.dsh` 内容；隔离 profile 的凭据副本位于 `.local/`（gitignore）。

## 状态隔离与未覆盖

- `story/`、`storyboard/scenes/SC001.*`、`storyboard/comparison/*`、`game/*` 未改；SC002 候选只在 `evaluations/dsh/`。
- 未写正式剧情追踪、未归档正式稿、未更新作者记忆、未创建 Oh Story `追踪/`。
- 未做作者审美评分与正式批准；`evaluations/blind_scores.csv` 保持空表。
- 桌面工作台四页卡未目视验收；插件内置技能 DSH 桥接版被项目同名 Skill 遮蔽，切换需 `DSH_AGENTS_HOME` 并新开会话。

## 待核心契约/跨端事项

1. Windows 真实素材与作者批准到位后，按 [预检流程](windows_handoff_preflight.md) 导入并复跑全部门禁；需要核心端确认正式剧本审批字段与 `story/approved/` 目录约定。
2. 若要把 SC002 接入游戏：需作者批准后补 `game/generated/SC002.rpy` 与入口，并让 `check_dialogue --strict` 通过；本轮不擅自接入。
3. 跨场景跳转、Markdown↔YAML 自动同源、分支流细粒度核对属后续扩展，按审阅意见留给核心端。
4. DSH 桌面工作台 UI 需要作者在界面确认；如需插件内置技能版本，按 M03 的 `DSH_AGENTS_HOME` 步骤另开新会话。

## 提交与复现

- 分支：`feature/s0-macos-content`（基于 `0feddb9`，合并 `949b3cc` 管理文档；未合并 main、未强推）。
- 本轮提交：
  - `ecd2386` fix: harden dialogue, story and asset gates for S0 integration（工具、负例测试、README/AGENTS）
  - `1998ea0` content: add DSH SC002 candidate with review and storyboards（SC002 候选与分镜）
  - 本报告及 `docs/macos/deepseek/` 证据为随后一个文档提交。
- 复现：`uv sync --locked`、`bash tools/install_skills.sh`、`uv run --locked python -m pytest -q`，再按本报告“实际测试结果”逐条运行；Ren'Py 需把 `RENPY_SDK` 指到 8.6.2 SDK 后 `bash tools/test_renpy.sh`。
- 证据目录：[evidence/](evidence/)（测试结果、Ren'Py 日志、插件安装、headless、去味诊断、会话工具遥测、素材预检演练）。
