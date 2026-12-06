# M26-A/B/C · 两个独立工程的迁移与内容包协议（macOS Codex）

2026-12-06 · P0 · 先完整读 [M26 总任务书](m26_architecture_decoupling.md)。本轮负责实际工程落地，不仅写设计文档。三阶段连续推进，冻结协议后再拆两端；按阶段提交、供 DSH 用固定版本独立验收。新增真实模型请求 0，不改用户生产 DSH。

## A · 依赖盘点、仓库及协议

1. 在独立工作区 fetch 旧仓库固定来源（见总任务书），检查真实 README、docs/technical_design.md、game/、tools/、story/、storyboard/、assets/、.agents/skills 与最新 M21/M24/M25/R1。main 仅管理文档，不能把 main 或任意实验分支当完整工程。制作迁移表：源 SHA/路径、目的工程/模块、复用或必要修改、当前依赖、许可证/可见性、测试、未迁移原因。优先提取经过验证的代码，不复制整个仓库/历史数据。
2. 核查实际 GitHub 权限、两个目标仓库是否已有、现有目录和命名冲突。创建两个独立私有仓库/初始工程（作者已批准拆成两个系统，禁止公开发布或增加第三方访问权限）；若无权限/名称冲突/目标已有未确认内容，不覆盖、不强推、不删除，先在独立本地目录初始化两个 Git 工程，可在旧 repo 新建 feature/m26-decouple 专用迁移分支只提交安全脚本、协议、报告及合成 fixture 作为交付桥，明确远端待建。旧各执行分支不做 merge/rebase/reset，保留旧 repo 归档，生产切换待验收。成功时报告实际 repo URL、可见性与 commit，DSH 不依赖手工工程传递。
3. 形成 content package v1 与 capability profile 的 canonical schema、语义契约、版本策略、可移植示例及正反例锁；依据总任务书、现有 M21 V2/素材 manifest/角色与剧情注册表。明确单一 schema 来源（Generator）与 Game 只读固定快照，避免重复独立维护；定义中立事件→Ren'Py mapping、源稿与分镜 ID、跨场景 graph/state、审批和测试/发行区分。冻结协议版本、schema hash、能力文件 hash，并提交设计决策/迁移表；不只写文档，最少先完成两端机器校验和 golden package。
4. 新仓库代码/依赖清单中不得包含旧绝对路径、环境凭据、私有审批/映射、真实生成稿或受限资产。复制第三方源时保留实际许可/来源；无法确认许可只记录安装/获取固定版本指令或适配接口，不擅自再分发。普通合成 fixture 可用自制/已确认合法占位素材（记录生成方式和许可）。

## B · mygal-generator（制作端）

目标推荐结构 src/mygal_generator/{projects,story,review,revision,storyboard,assets,providers,workflows,contracts,exporter}/、skills/、tests/、examples/、README/pyproject/uv.lock；实际划分可按已有 Python 代码精简，避免空壳目录和新框架。

- 提取创作工作区管理与独立项目初始化，支持至少两个不同 game_id/project_id、角色、路线、场景、状态/追踪文件隔离；复用 Oh Story 的世界观/人设/大纲/路线事实与 tracking-state 机制，不建立第二份冲突真相库。明确作者批准事实才写回、人物知识/读者已知/作者真相分层。项目数据与引擎源码分离，正式作品和缓存默认本地受限目录，生成器可复用。
- 将 mygal-avg、story-short-write、story-review solo、story-deslop、mygal-storyboard-v2、mygal-storyboard-review 及必要引用/版本锁整理为真实可供 DSH 加载/显式 read 的制作入口。保留已验收用法与版本，不重写上游。默认 Kimi 主笔/独立 reviewer/修订/分镜、DeepSeek 编排、GLM 可选；模型 provider 与工作区、任务契约解耦，现有 R3 Router 仅可选 DSH 集成（实际生产插件不改、不重新开发）。不引入新模型 SDK 或自动模型调用器，提供明确 DSH 使用说明和人工/离线导入入口。
- 提取 M25/M25-R1 审稿、修订、事实检查、精确额外申请/独立授权、hash 绑定、冻结及状态机。清理 SC001、CHR_TEST_A/B、固定行号、两路线等生产逻辑硬编码；测试 truth、INJECTIONS、合成 PROTECTED 常量与原评测分支仅在 tests/fixtures，正式作品使用项目独立显式受保护节拍/状态规则。兼容旧 fixture 的确定性迁移；保留旧硬门禁、不能将模型自批视为批准。对真实稿的语义仍需独立确认。审批和草稿私有，不导出 secret/key/审稿报告；包只包含批准内容及必要状态/审核标志。
- 分镜创作与数据预检使用静态 capability profile，资产注册/需求/授权、缺素材报告、导入 Windows 既有交付格式。Generator 不导入 Ren'Py SDK、Game 源码或运行其 compiler，不写 Game 工程目录、不生成任意 .rpy。真实素材生成继续使用 Windows 本地 ComfyUI/VNCCS/ACE-Step/已验证脚本；在 Generator 中抽出可复用素材请求与交付适配，保留 W14 已验证经验，W15 只接已有接口，未交付不伪造。生成工具可选安装（无 GPU 的 macOS 仍能使用创作、导出已有合规媒体）；不要强装权重。
- 提供最小可用 CLI/文档：初始化项目、导入作者设定/规范稿、校验/冻结、按阶段准备 Skill 工作区与接收已有输出、列出审稿/待批问题、接收资产、validate/export content package、读取 profile；命令名由实际实现决定，不能只是 TODO。输出目录与路径可配置，不能要求 sibling mygal-game、旧仓库、Git blob hash 或 evaluations/m25。验证包可由独立 Game 读懂；支持完整项目包，不设计增量热更新。
- 通过独立干净 checkout 的离线 fixture/mock：两项目可独立初始化、导入/修订/批准/分镜/素材校验/导出；无 Game 源码/SDK/进程/网络，无真实模型请求。保留现有可用实际首稿作为获准本地验证（旧 S 链如适配，不能公开）。报告 DSH 真实生成尚未新调用，不能以 fixture 说模型已通过新引擎生产。

## C · mygal-game（运行与构建端）

目标推荐结构 game/（核心与 GUI、受管 generated、运行 assets）、src/mygal_game/{contracts,importer,compiler,validation,build}/、tests/、examples/、README/pyproject/uv.lock。Ren'Py 原生游戏运行与 Python 构建工具分层。

- 从固定运行时 8abf49280db9fdff3378280174183cbe46b35faf 提取完整核心 GUI、screens、options、transforms、角色/通道/存档等稳定实现；从 M21 compiler/staging、M24 freeze/replay 的可复用部分、M25 shared_repair 和原 tools/validate_*/build_entry/release_gate 提取 Game 端的确定性导入、编译、状态检查、实机测试、构建。保留合法最小共享状态修复的明确前提、原稿/诊断/修复 diff，不对任意场景盲重排；如需人工确认返回数据诊断给 Generator 操作员，不在线调用生成器。兼容既有 V2 只通过 schema/profile 适配。
- 剥离 M24/M25 评测脚本中对旧 runtime root、story/fixtures/scripts/SC001、Git objects、固定演员/路径、SC001_Lxxx 等依赖。生产 compiler 输入只能为本工程自含 adapter/能力/模板与通过校验的内容包数据，支持通用跨场景/分支 ID、角色/素材映射与 save namespace。保留测试专用 fixture 与固定例，不将其作为生产依赖。Game 端不含写作、审稿、LLM 请求、DSH、ComfyUI/ACE-Step、作者世界观/未来剧情私有库。
- 落实总任务书 §3 导入安全、暂存、校验失败不污染现有版本、内容包数据与核心代码边界。禁止直接运行包内 .rpy/.py、任意命令或脚本，编译只由确定性 allowlisted events 生成受管 .rpy。不要用简单解压+信任文件名。提供 manifest/授权检验、编译报告、严格文本/choice/路线/状态验证、内置 Game capability profile 静态导出、可移植失败诊断。明确 v1 完整快照更新及存档兼容策略；不同项目存档隔离，旧存档不自动迁移/删除，兼容性不明显式提示。
- 提供可复现 CLI/文档：validate/import/compile/run/build（internal/public），真实 SDK 启动；保留 fail-closed release gate（test_only、未确认许可/质量/稿件不允许正式包），不将内部测试构建误标 public。发布产物只包含运行必需文件，检查包中没有生成器/制作依赖、草稿/审批/密钥/模型数据。构建器可以有本地 Python/uv，运行产物离线自足。
- Game 干净 checkout 独立验证：无 Generator 源码、无旧 repo/Git 对象、无 DSH、无模型环境、无外网；仅固定包、SDK、自身依赖完成两个不同项目的导入编译与实际可玩。至少 SC001 兼容与另一个不同 ID/多场景跨跳转测试项目，各真实 Ren'Py 检查合法路线、存读档/跨进程读档、回滚、GUI/关键帧、音频通道。录屏/实听未获证标 unknown；既有素材债不谎称解决。若仅有一个合法测试包，用确定性合成第二包，不发模型请求，不用用户正式作品。
- 生成独立内部构建并在脱离源码和制作 Python 的目录启动，检查产物、可移植性与回滚。不生成正式发行包或上传未获准构建/媒体。运行测试覆盖安全负例与既有 M21/M24/M25/R1 关键回归；提交实际报告，不能以“目录已拆”宣称完整解耦。

## 交付及验收顺序

A 协议/迁移计划 → B/C 可分别推进 → 本机两个独立 checkout 隔离试验 → 固定双方 SHA、协议/schema/profile 哈希、可合法分享的合成包及 hash → DSH 独立验收。不要等待所有美术/音乐完成才做代码拆分。

- 目标两个仓库各自 README、安装/命令/测试/发行说明、独立锁文件和 CI/本地回归命令，API/CLI 以真实实现为准。
- 旧 repo 安全迁移报告 docs/macos/M26_architecture_migration.md、docs/macos/M26_independent_engines_handoff.md（若目标仓库需引用则用固定 commit 路径），可在 feature/m26-decouple 提交；列每个历史来源和迁移去向、实际仓库/commit、协议/能力快照、已通过/未迁移/阻塞、可复现命令、双系统验收所需唯一交付包/获取方式。不可公开私有文件/用户路径中的密钥。
- 必须注明哪些测试在仅一侧源码的环境真实跑过，哪些是 fixture/mock/未验证；实际执行的两端隔离目录、依赖检查、真实 Ren'Py 与失败负例日志。在旧分支上复制出两个子目录但仍跨 import 不验收。
- Codex 只负责代码/工程，DSH 负责新会话下真实使用与独立验证。新仓库权限或 SDK/合法素材问题未解决仍交已完成工程及准确 blockers，不反复索取 API key、不启动 M27。
