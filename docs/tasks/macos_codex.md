# S0-MC · macOS Codex
目标：用有限 Codex 额度一次性完成高复用核心工程。读取 ../management/、../dependency_research.md 和当前三端任务。分支 feature/s0-macos-core。优先拥有 README.md、AGENTS.md、.gitignore、pyproject.toml、公共数据 schema、assets/、tools/、tests/、game/；不改其他端 Skill 和创作稿、不安装大型图像/音频模型、不重复纯调研。

## MC01 核心契约优先交付
检查本地已有成果，不重复实现。创建最小目录、uv Python 3.12 环境（Ren'Py SDK 自带 Python），记录实际 SDK 版本。与 DeepSeek 协调共用 SDK 路径。定义正式剧本行 ID、路线/场景 ID、素材与授权索引、分镜 YAML、缺失素材需求、演出能力注册表、测试/发布状态。遵循 architecture.md 中 Windows 交付字段与 ID 约定；不要破坏已有产物。为内容端提供清晰 schema、完整样例、版本及路径语义，明确 Markdown 由 YAML/同源结果生成或强校验。先提交此部分，报告 ChatGPT 审查冻结后再交接。
已获得上游 renpy-storyboard Skill 复用授权，不自研替代 Skill，不部署完整 renpy-agent；DeepSeek 负责 Oh Story/分镜安装和内容测试。核心仅设计适配接口。

## MC02 校验工具
轻量 Python + pytest：validate_assets.py、validate_story.py、validate_storyboard.py、check_dialogue.py（可合理组织为统一 CLI）。验证唯一 ID、文件存在及 SHA256、路径不能越界、审核和授权分别判断、未知角色/素材/演出、无效跳转和分支、逐路径台词顺序与文本一致性（含分支旁白/选项）；检查未授权不能进入发布包。支持 Windows manifest 导入，保留原始素材。为错误路径写负例；不将正常测试占位误标为正式批准。

## MC03 Ren'Py 最小游戏
先以两名临时角色和约 500–1000 字占位测试剧情构建最小工程，之后接 DeepSeek 实际剧本及分镜。1920×1080，明确授权的中文字体，使用原生 GUI。实现中文对白/旁白、背景、立绘表情与站位、BGM/SFX、淡入淡出、两条可达分支及汇合点、结束、存读档、历史、快进/自动、音量。建立可复用 ATL（左右登场、渐显渐隐、轻震、跳动、居中、特写、后退、缓推）；必要时只提供已实测能力，不复制未经验证的参考代码。无 Live2D、3D、复杂 Shader。
以实际分镜生成游戏，初期可直接写 .rpy；稳定后才实现最小转换器，避免大型 DSL。游戏运行不依赖模型 API。

## MC04 验证及交接
执行真实 pytest、Ren'Py Lint/自动测试，记录命令及退出码。验证两条路径，选项前保存、退出重启、读档走另一支；检查中文、动画、音频、快进、回滚。尝试生成 macOS/Windows 包；Mac 真机结果与 Windows 待实机严格分开。批量重复测试/文档可交 DeepSeek。Windows 真实素材到位后按契约导入，未到不阻塞。
交付 docs/macos/S0_core_acceptance.md，记录 commit、schema、代码、测试证据、阻塞、交接路径。代码与协议按模块提交独立分支；不要合并 main。遇到复杂 Bug 集中解决；普通执行交 DeepSeek，节省额度。不得伪造 Skill 调用/测试或作者批准。

## 最新状态
核心提交 0feddb90eda3cd149d86b33578d531a56c8ce9f2 已审阅，内部工程基本通过；暂时停止新增 Codex 任务。保留现有分支，不重做 Skill、模板、工程或测试。后续仅在 ChatGPT 明确升级复杂问题时介入。参见 ../reviews/2026-12-04-s0-macos-core.md。

## 最新追加：M19 创作专项（临时启用 Codex）
执行 [M19 任务书](m19_writing_model_comparison.md)，仅 C/A 组各三题，优先 C 组，不做工程、不生成分镜、不改管理文档、不合并 main。额度不足则先完成三题 C 并提交。

## 最新调度
M19 六篇已交并审阅，停止创作，等待作者盲评，不再消耗Codex额度，不读取或评价DSH候选。

## 最新授权与任务（覆盖此前暂停/仅M19条款）
作者要求今后主动给Codex安排长期高价值工作。现在执行 [M21-C](m21_codex_toolchain.md)：P0接管M20-R1共同演出层、状态、编译器/校验、测试，设计与复用两个V2 Skill；P1审查既有mygal-avg适配及通用Skill回归。独立feature/m21-codex-toolchain，保护DSH现有成果，固定commit/HANDOFF交付DSH实际使用验收，不重写九份分镜、不读M19盲评。不再默认暂停；完成后由指挥安排下一项高价值任务，仍避免无意义消耗额度。

## 最新追加：M22-C 多模型评测研发
读取 [M22任务书](m22_multimodel_evaluation.md) §2–6，当前M21 P0优先收尾，独立worktree feature/m22-codex-eval 复用已有匿名/校验工具，开发固定题包、可复现评测、脱敏、断点、预算门禁、模拟负例与匿名评分工具，P1仅静态核查 dsh-model-router（不启用生产；本轮不测试 dsh-team-router）。作者准备API期间先做不收费研发；不调用付费API、不接触密钥，不覆盖M21或正式剧本，固定commit/HANDOFF交DSH。不要猜DSH接口。


## 最新追加：M22-R Model Router 静态审查
只执行 [M22-R](m22_router_plugin_trial.md) §2 的 dsh-model-router 静态审查：固定上游 v0.4.0 commit f97a824f8ad4c5d507762a6a46874cb32a5778a8，检查自定义 provider/model 配置、delegate、allowlist、fallback、授权、失败/取消、重复派单和上下文隔离，输出 docs/macos/M22_model_router_codex_review.md 及复现证据。不要测试、安装或研究 dsh-team-router；不读取 API Key、不发 API 请求、不操作用户本机 DSH、不调用 dsh-subagent-codex。独立分支 feature/m22-router-codex，不抢占 M21-C 核心任务。


## 最新任务：M22-R1
46b6d78 静态审查已接受，不重复。执行 [M22-R1 严格适配与预算守卫](m22_r1_codex.md)，在 feature/m22-router-codex 继续，离线研发、真实费用0。交付精确拒绝fallback、证据关联、预算预留/去重及测试；不安装用户Host，不涉及Team Router。


## 最新任务：M22-R2-C
执行 [M22-R2-C](m22_r2_codex.md)，继续 feature/m22-router-codex。把 4ff4bc0 离线严格适配封装为真实可安装 Host 插件，核实 rc.5 接口与可信 Session policy，优先最小可复现安装及不可绕过的费用门禁证据，无法证明则保持 paid blocked。只离线研发，不操作用户生产 Host，不研究 Team Router，不重复 R1。


## 最新任务：M22-R3-C
按 [M22-R3 §A](m22_r3_production_router.md) 实现独立生产包，支持 Desktop 显式启用，保留精确路由/授权与兼容修复，不全局拦截普通推理，不直接移除 R2 守卫，不改用户生产端，真实请求0。固定交付给 ChatGPT 审阅。


## 最新任务：M23-C
按 [M23 §A](m23_writing_evaluation.md) 回到 feature/m22-codex-eval，复用固定M22/M19/M21工具与写作Skill，交两题/最多六样本的固定评测包、匿名总分与成本门禁离线验证。R3生产版技术通过，不再扩展Router；若R4确有配置兼容阻塞才由指挥另派最小补丁。真实API请求0。


## 最新任务：M24-C
执行 [M24-C 三模型分镜统一验收](m24_codex_storyboard.md)，继续 feature/m21-codex-toolchain；复用固定M21 V2，冻结SC001同稿同素材，轻量编译/双路线/实机/匿名体验工具；不重写平台、不调用模型、不修改正式游戏。固定交付给DSH。


## 最新任务：M25-C
执行 [M25-C 创作流水线](m25_codex_pipeline.md)，继续 feature/m21-codex-toolchain，复用436eb8d与现有写作/审稿/分镜Skill。固定共同合成稿及审稿真值，验证独立单模型/多模型链、M24共享状态泄漏的确切有限修复、真实演出与匿名入口。不重写平台，不调用真实模型，不改生产端；交固定SHA供DSH。


## 最新任务：M25-R1 §2–3、§5 Codex交付
执行 [M25-R1](m25_r1_revision_approval.md)，继续 feature/m21-codex-toolchain 从62ad2d8基线。允许主笔申请额外有依据的局部修订，独立作者批准绑定原稿/候选/精确行与改文，默认严格、拒绝越权；保留原稿和原审稿指标。兼容现有gate，零真实模型请求，固定SHA供DSH复核。


## 最新任务：M26-A/B/C 架构解耦
执行 [M26 总任务](m26_architecture_decoupling.md) 与 [Codex 工程任务](m26_codex_decouple.md)。从固定 e2cbf70/M21/M24/8abf492 等历史来源提取已验证代码，冻结内容包/能力协议，创建独立 mygal-generator 与 mygal-game（默认私有，权限冲突停在本地独立工程），清除生产 SC001/旧仓库硬编码，两个不同项目、隔离环境、真实游戏运行与安全负例。原分支/历史保留，真实模型请求0，不新建平台/Router，不提前正式创作。


## 最新任务：M26-R1 私有化与推送
执行 [M26-R1](m26_r1_private_remote.md)。作者明确授权仅将 mygal-generator 与 mygal-game 改为 Private；确认远端私有后检查并推送本地固定 beb7bb4/bb7abbd，核验远端实际 SHA，旧 repo 提交脱敏交付报告。不得公开或更改原仓库，权限不足报告阻塞，不重做 M26。


## M26-R1 分工更新
作者指定简单任务交 macOS DSH；本轮远端核查和推送由 DSH 接管，Codex 不必执行。若出现实际代码问题再单独派单。
