# S0-MD · macOS DeepSeek Harness
目标：验证实际文学及分镜工作流，负责常规执行，Codex 负责核心协议和游戏工程。读取 ../management/ 与 ../dependency_research.md。分支 feature/s0-macos-content。工作范围 docs/macos/deepseek/、story/、storyboard/scenes/、storyboard/asset_requests/ 和经协调的项目级适配 Skill；上游插件/安装配置先隔离测试。不得覆盖 Codex 的 game/、tools/、tests/、公共 schema、AGENTS.md。

## MD01 环境
检查实际磁盘、Node/npm/Git/uv/Python/FFmpeg、代理、DeepSeek Harness 版本及已安装 Skill。安装/验证 Ren'Py SDK 可协助核心端；协调同一 SDK 路径，避免重复下载或改系统 Python。候选 Ren'Py 8.6.2。Mac 不装大型图像音乐模型。记录真实命令与结果。

## MD02 Oh Story
调查 https://github.com/zenstory-ai/oh-story-dsh 的真实安装方式、版本和兼容性，优先 DSH 插件；https://github.com/zenstory-ai/oh-story-claudecode v0.13.1 为对照/备选。检查 hook、agent、状态文件及写入范围，在隔离目录试装。实际执行写作及独立审稿（如支持 solo）和文风诊断，保存调用证据；不能假定 Codex 版本所有功能在 DSH 等价。失败记录并继续。
AVG 适配保留人设、细纲、记忆、伏笔、审稿，弱化网文爽点/钩子/留存；对白自然、潜台词、留白、视角、画面文字分工、分路线知识隔离。保留原版用于对照。只在作者批准后更新正式状态，默认最多两轮修改。
建立人设、世界观、关系、总纲、路线、场景细纲、文风及状态模板（优先兼容上游），不擅自设定正式题材。准备两名临时角色、初遇/日常/冲突三个细纲；至少真实创作审稿一段 500–1000 字测试稿，准备 S1 三组九篇盲评结构（总分、严重错误、成本、人工时间），不必提前批量生成。

## MD03 分镜
用户已确认获得 renpy-storyboard Skill 复用授权（不扩大至完整项目；公开提交上游原文前确认授权范围）。读取 https://github.com/little-KaoKao/renpy-agent/tree/main/resources/renpy-storyboard 的 SKILL.md、模板及三个 references。实际验证 Harness 能否识别共享 .agents/skills，记录上游 commit、安装路径、调用和产物证据。无需部署完整 TS/Claude/RunningHub。
先使用原版 Skill 对同一测试稿生成 Markdown 分镜。适配规则保留演出知识库；不得改变对白、旁白、剧情或选项；只使用已注册演出，缺资源列需求；不机械每句切镜，初期无 Live2D/3D/复杂 Shader。等核心协议冻结后再生成 YAML（引用 line_id 和素材 ID）与素材需求，确保 Markdown 和 YAML 一致。不得擅自设计第二套 schema。测试稿和正式批准稿分开。
准备原版/适配版/直接实现三组演出对照，暂不要求三个游戏都完成。

## MD04 常规测试及协作
核心端交付后按已公布命令执行测试、Lint、中文/存档/快进/回滚、素材导入与打包等常规验证，记录真实结果；不得直接改核心代码，复杂错误提供最小复现交 ChatGPT 分配。实际审美/文学质量由作者决定。Windows 未交付真实素材时只做占位测试。

## 交付
docs/macos/deepseek/S0_content_acceptance.md：工具版本、安装调用证据、测试稿/分镜路径、创作模板、适配规则、权限/许可、实际测试结果、待核心契约事项、阻塞及 commit。可先完成独立部分，不因等待 Codex 耗费循环调用。提交独立分支，不合并 main。

## 最新追加指令（优先于前文不一致项）
核心端已完成 Codex 版 Oh Story、原版/适配 storyboard、模板、SC001、校验器和游戏，固定提交 0feddb90eda3cd149d86b33578d531a56c8ce9f2。不要重做。保留本地已有成果；内容工作树应以核心固定提交为代码基线，合入最新 origin/main 的管理文档（只在自身分支，冲突报告，不合并 main），或先独立隔离验证 DSH 后再接入。
重点：实际安装并验证 oh-story-dsh，读取既有 mygal-avg、mygal-storyboard 及固定上游知识库；验证同一测试输入的写作、solo 审稿/替代机制、状态隔离、分镜输出及 schema 校验。不得覆盖 SC001 基准稿和现有 A/B/C 对照结果；新增 DSH 候选置于 evaluations/ 或 docs/macos/deepseek/。报告是否支持共享 Skill、hook/状态兼容性。核心契约以固定提交 storyboard/schema/README.md、capabilities.yaml、handoff/README.md 为准。
随后在独立分支处理小型工程问题：更新 README/AGENTS 管理入口；为 check_dialogue 加严格集成模式（缺失/孤儿脚本及普通跳转验证），为测试素材保留 test_only、立绘替换规格校验、公开发布前强制 --release 门禁及正式剧本检查增加负例。不得以内部测试包冒充正式发布；复杂问题记录最小复现转交 Codex。Windows 素材未审时只做预检，作者批准后才导入。保留原核心测试报告并重新运行全套测试。此追加任务允许上述限定核心文件改动，不做架构重写。

## 2026-12-04 22:24 最新调度（覆盖此前未完成状态）
dd53c85 已审阅，独立任务基本通过，保留 SC001 与 SC002 候选，不重装工具、不重复创作或对照。只做以下有限任务：
- 修复 import_assets 的 S0 test_only 强制保留（遗漏或 false 均不得降级），新增负例；修正预检文档：内部测试允许 test_only，双批准仍必需，未审批只结构预检。
- 公开构建入口强制先运行 strict/分镜/素材/release gate，内部包单独；说明 Launcher 可绕过独立命令，不声称全局拦截；规划旧占位及导入旧版本媒体的干净构建隔离，保留原始交付。
- strict 补段内提前 jump/return/错误合法目标负例，限定 S0 语法，不重写解析器。更复杂控制流后续再议。
- 更正验收总述 oh_story_bundled_reference 未单独调用，保留 headless/hook/UI 限制；隔离凭据不入库、不打印。提交后在干净工作树固定 commit 复跑并记录证据。
- 完成即暂停独立开发，不循环检查 Windows；等作者通知真实交付并审核后，按预检/导入流程完成集成，重建 Mac/Windows 内部包、双路径及存档测试，记录实际 SHA256。禁止自行批准素材、正式剧本或合并 main。SC002 不必接入游戏。本轮不提前启动 S1。
详细审阅见 docs/reviews/2026-12-04-s0-macos-content.md。

## 22:33 后审阅追加（优先）
46de258 已审阅，52项测试通过证据接受。仅修以下问题后暂停：
- P0 build_entry.py 禁止 --out 覆盖任意现有目录（特别 story/assets/handoff/.git、外部目录和 symlink）；仅安全专用构建目录可复用且须验证项目构建标记，其他输出必须不存在。负例使用临时假目录，禁止测试删除真实工程。不要运行危险参数。
- S0 新 ID 也强制 test_only:true 或拒绝不合规输入；最终内部集成入口使用 strict 校验或显式前置 strict。补负例，复测。
- 真实素材到位再做实际 SDK distribute、ZIP 哈希及双机实机；本轮 staging 不冒充打包通过。无必要重复 Skill/剧本/架构工作。见 docs/reviews/2026-12-04-s0-macos-residual.md。

## 双端交付后的最新任务（优先）
9b2b68e 已接受有限修复。Windows 6e76047 已交付全部10项。获取最新 main 管理文档，保留独立分支；从固定 Windows 提交只取 handoff/windows-s0 与 docs/windows 证据，保留原始待审清单和来源 commit。用最新 import_assets dry-run 实际预检10项，核对哈希/媒体/ID，产出简短审核单（每项质量、内部使用权、公开发行权分别记录）。禁止自行批准或 apply。未批准时暂停，不重复写作/架构。
作者明确批准质量和内部测试使用权后，记录批准对象/哈希/范围，更新用于导入的双清单（test_only 永远 true），执行 --apply、全套校验、strict、pytest、Lint与5原生测试。新 build_entry 用不存在且无 symlink 的独立输出目录，拒绝覆盖任意已有目录；实际 SDK distribute mac/win，记录 ZIP SHA256、源码提交与素材清单，测试 Mac 解压后的两条路径和跨进程读档，把 Windows ZIP 交给 Windows 端同版本验收。公开构建仍应拒绝。若许可/素材不合格暂停并通知作者，不绕过门禁。不要合并 main、调用 Codex 或提前启动 S1。详见最新双端交付审阅。

## 最新调度
1dfc5c4 集成与 Mac 包验收证据已接受。保留固定8abf492的 ZIP、哈希、批准记录；协助作者传输 .local/build/final/MyGal-S0-win.zip 给 Windows 执行端，确认哈希一致。W11 在 Windows 独立开展，不替换当前包，不重复打包、剧本或工程加固。等待专项和同包 Windows 报告，不自行批准/合并 main。

## 最新交付规则：禁止要求作者手工传文件（覆盖所有旧 ZIP 传输指令）
作者要求所有跨端交付自动化。MyGal 当前 GitHub 仓库为 public，S0 内部测试包尚未获公开发行批准，禁止将 ZIP 上传 public Releases、公开网盘、Git LFS 或直接入 Git。既有文件不追加公开传播。无需改变仓库可见性、创建新仓库或配置额外账号。
Windows 端直接从 GitHub 拉取已集成固定源码 commit 8abf49280db9fdff3378280174183cbe46b35faf（证据提交 1dfc5c4bd911ad814044c368b32173d004a36212），在单独 detached worktree 中重建 Windows 内部包；不得覆盖 Windows 素材分支。使用 Ren'Py 8.6.2.26112614、uv sync --locked、项目现有 build_entry --channel internal --sdk <SDK绝对路径> --packages win；默认使用该独立 worktree 中尚不存在的专用输出目录，不传入现有目录。先核对固定源码 commit、已集成10项清单 SHA256 和导入文件实际哈希，再运行 pytest、strict、Lint 和原生测试；实际构建、解压、运行 Windows ZIP，记录本地生成的 ZIP SHA256、两个分支、存读档/两路径/中文/音频/回滚/显示实机结果。若 Windows SDK CLI 参数不兼容，从本地 SDK 文档及实际 launcher 核实并使用安全等效命令，不绕过门禁。
Windows 重建包的 ZIP SHA256 可以不同于 Mac 原先构建的 Windows ZIP（时间戳、构建环境等），禁止宣称是 Mac 原 ZIP 字节级同一包；本轮验收口径变更为同一固定源码、同一资产哈希、同一 SDK 版本下各自构建并真实运行，两端记录各自包哈希。Mac 已有包验收证据不重跑，保留本地旧 ZIP，仅需确保证据和源码可获取。若必须验证同一个二进制包，以后在用户明确批准私有访问受控渠道后由执行 Agent 自动上传下载；当前无需该条件，不要求作者手动传文件。W11 继续并行、不覆盖旧集成资产。不得公开发行、调用 Codex 或擅自合并 main。

## 最新追加：M19 创作专项
执行 [M19 任务书](m19_writing_model_comparison.md)，仅 D/B 组各三题，优先 D。与 Codex 隔离会话及分支；不调用 Codex、不读取其他组稿件，不重复 S0 工程，不改正式剧情。两端提交后按指挥安排汇总匿名阅读版。

## 最新审阅调度：M19 DSH已交
0125f9b六份及18阶段遥测已收到。保留原始字数偏差，不再重跑、不新写、不读取Codex组原稿。等待Codex交付后由指挥安排匿名汇总；统一正文汉字口径，保留原运行记录，映射本地隔离、不手传文件。S0双机核心运行已通过，不重复打包。M20尚未启动。

## 最新调度：作者批准 M20
读取并执行 [M20 任务书](m20_storyboard_comparison.md)。M19已交付保持冻结，不等待Codex即可独立开展M20，不读M19盲评稿。新分支 feature/m20-dsh-storyboard，Flash High，三题×三分镜组，SC001三套实机匿名试玩；不重复S0、不调用Codex、不公开包、不改正式工程。完成后提交证据与本地匿名入口。

## 最新任务：M19匿名汇总、M20复现补交
M19两端已交：固定Codex 6dc0b85414a7cc0a0f65ece1b8ab639a5da2d251、DSH 0125f9b1676b72a60f611ad7f3892ce3b032ca28。自动检出两端final.md，每题四份共12份；保留正文原样（仅去来源/组别元数据，不改文字及选项），按场景随机匿名编号，生成可直接阅读的本地Markdown（可按题分三份或统一文件）和总分0–100/严重错误/可选备注表，映射gitignored独立保存，不公开，不让作者手动传文件；保存固定源文件哈希、核查全部12份、不提前揭盲。统一正文汉字口径，记录偏差但不重写。给出真实本地文件路径、打开命令。
M20 7eb7eb5736dec34bfe41a88369221b48e010afea 已交9份设计、3组SC001实机，保留现有匿名入口。远端未见 evaluations/m20/tools/ 转换/渲染/构建脚本（build_blind.py 404）。在现有M20分支补交原始convert_native_a/b/c.py、render_scene.py、build_group.py、build_blind.py及实际依赖/命令，检查gitignore，补缺少的负例/实际演出与匿名入口复现证据（最小验证，明确未覆盖项）。严禁将真实映射、内部包、密钥、未授权上游全文提交。不要重写九份分镜或覆盖匿名映射；不重复S0、不读写正式游戏、不调用Codex、不合并main。M19匿名汇总与M20补交互不污染。

## 最新最高优先级：M20-R1 作者试玩失败
作者报告三个匿名版本均有重叠、错误表情、乱动。暂停M20质量盲评，立即执行 [M20-R1视觉修复](m20_visual_repair.md)。先核实并补交旧工具，再修共同演出状态与逐句审查，原始实验保留，视觉验收未通过不得发新盲评。M19匿名整理独立继续。不能以Lint/剧情测试代替画面验证，不调用Codex、不手传。

## 最新调度：M21 分镜Skill V2
执行 [M21任务书](m21_storyboard_skill_v2.md)：先复用并完成M20-R1共同演出层/控制样例与工具补交，独立开展Drama/GalForge复用，无需等待旧版作者评分。固定上游、真实调用，两个独立适配Skill，SC001 V2与R1修复C小规模对照，SC002验证复用；技术与审美验收分开。作者要求非商业本地试验不因商业许可调研停工，来源版本登记即可，公共仓库边界保持。M19匿名整理独立继续，不调用Codex、不重复九份分镜。

## 最新责任调整（覆盖M20-R1/M21旧分工）
立即执行 [M21-D](m21_dsh_validation.md)：保全并提交原工具/R1现有修改；停止开发共同演出层、编译器、校验器与V2 Skill，这些由Codex独立负责。M19匿名整理、固定输入与素材控制、原C最小语义修订、独立创作/审稿/实机视觉验收仍由DSH完成。Codex交付后自动按固定commit接入，不手传文件、不调用Codex子agent、不并行改同一工具。等待期间完成独立任务，不循环等。

## 最新追加：M22-D 多模型真实使用
读取 [M22任务书](m22_multimodel_evaluation.md)。保留M21验收及M19独立任务；先核对本机DSH/Provider/模型实际能力与固定输入、准备成本估算，API仅作者本机配置。Codex固定工具交付后用feature/m22-dsh-eval；未经作者明确批准费用范围不发付费/消耗余额请求（含R0）。先四候选三题12项，未配置不凑数；后续按筛选和预算扩展。真实DSH、独立会话、相同Skill、无自动路由，匿名总分和客观审稿指标；不自行调用Codex、不重复开发、不上传密钥/正式企划、不合并main。


## 最新追加：M22-R 仅测试 Model Router
执行 [M22-R](m22_router_plugin_trial.md)。作者决定本轮**只使用 dsh-model-router v0.4.0**（固定 commit f97a824f8ad4c5d507762a6a46874cb32a5778a8），不测试、不安装、不研究 dsh-team-router。当前 DSH 0.2.2-rc.5 声明落在其 >=0.2.2-rc.1 范围内，但必须本机实测。先隔离 profile 安装、核实真实 Kimi provider/model ID、配置 Subagent model-selection allowlist 并新建 Session；先完成零费用配置与负例 dry-run。作者已批准本插件合成跨模型实测合计 USD 5.00；每次调用前核对官方费率、token上限、单次最坏成本并预留，已结算+未决+本次最坏成本不得超过5美元。先做一条 Kimi 真实委派，再根据结果与剩余预算决定是否加测最多2条串行合成任务。GLM只有已配置且路由可用才加测。严格检查 result.model/route/fallback，不得将回退默认模型误记为目标模型。无并发、无自动重试、无自动reviewer；请求状态/费用未知即停止。M22单模型基准关闭delegate。分支 feature/m22-dsh-eval，不手传、不调用Codex、不合并main。


## 最新任务：M22-R1-D（优先于旧真实委派指令）
执行 [M22-R1-D Host零费用预检](m22_r1_macos_dsh.md)，在 feature/m22-dsh-eval 保留已有交付；可与Codex并行。当前只做阶段C，严禁发真实模型请求，直到指挥审阅严格适配及Host预算证据并另行调度。USD5预算范围不变，不重新索要key，不涉及Team Router。


## 最新任务：M22-R2-D（覆盖此前原版安装/实测调度）
执行 [M22-R2-D](m22_r2_macos_dsh.md)，继续 feature/m22-dsh-eval。先并行准备隔离 profile、官方费率、硬限额；收到经审阅的 R2 固定 SHA 后安装严格插件，再给作者真实测试 Web 与 GUI 手动授权步骤。就绪后不要提前卸载，授权后核验 allowlist；本任务不发真实推理请求，USD5 预算仍仅限后续单插件专项。禁止 Team Router、生产改动、索要密钥。


## 最新任务：M22-R3-D（覆盖隔离 GUI 调度）
按 [M22-R3 §B](m22_r3_production_router.md) 先准备生产端，收到审阅固定 SHA 后备份并用官方入口安装新生产包，必要时引导作者在日常 Desktop 授权。不得重装 R2 检查包、擅自发真实模型请求或影响普通聊天；失败回滚。旧隔离 GUI 不要求作者操作。


## 最新任务：M22-R4 与 M23-D
优先 [M22-R4](m22_r4_glm_route.md) 最小修正GLM实际精确ID，保留Kimi/默认模型与显式opt-in，费用未核继续挂账。并行执行 [M23 §B](m23_writing_evaluation.md) 写作Skill接入准备及成本方案；收到固定Codex交付后dry-run。M23新增预算0，不自动发模型评测请求，不挪用5 USD专项，不涉及Team Router。作者日常主动调用单列，不等于Agent付费授权。


## 最新任务：M23-R1（覆盖要求作者重跑四篇的旧手动交接）
执行 [M23-R1 内部写作对照](m23_r1_internal_writing.md)。复用 4f8f964 已有四篇旁路原稿，保留实际 prompt/token/费用差异，以内部探索性样本交匿名阅读和0–100总分；不要重生成、不要强行import原ledger。先准备 GLM两篇补测及M24证据清单，新增付费须明确审批，未审批只做零费用工作。仅 push 自己分支。


## 最新任务：M24-D
执行 [M24-D 三模型分镜实测](m24_macos_dsh_storyboard.md)，继续 feature/m22-dsh-eval。M23六篇内部选型结项，保留作者暂定排序，不重跑。先准备同Skill/模型/费用和Codex固定交付接入，明确M24预算后才生成3份SC001分镜。必须提供匿名Ren'Py可玩演出与两路线验收，作者只给总分/备注；不提前SC002/M25，不挪用Router专项，不研究Team Router。


## 最新任务：M25-D
执行 [M25-D 创作流水线实测](m25_macos_dsh_pipeline.md)，继续 feature/m22-dsh-eval。M24阶段性结项，保留Kimi修复版偏好及原稿失败。先准备同Skill/共同合成初稿/两链费用及Codex固定包接入；明确M25预算后才执行Kimi独立审稿vs GLM审稿、各一次Kimi修订及分镜，确定性检查与匿名实际游玩。最多6个逻辑任务，禁止无限修复/重试，不改Router、不提前正式生产。


## 最新任务：M25-R1 §4–5 DSH验收
执行 [M25-R1](m25_r1_revision_approval.md)，继续 feature/m22-dsh-eval 从228d119基线。并行找回既有M链失败修订原件，接入Codex固定交付，核对L013及全部diff，给作者最小事实/改文确认页。明确批准后用原字节重新验收；未批准pending。不重跑审稿/修订、不补分镜、不修改旧失败或召回率、新模型请求0。S既有可玩结果保留，M26另派。


## 最新任务：M26-D 独立验收
执行 [M26-D/E](m26_dsh_independent_acceptance.md) macOS 部分，先读 [总任务](m26_architecture_decoupling.md)。并行盘点已有合法稿件/Skill/素材及SDK，收到Codex两仓库固定SHA后分别独立checkout，验证Generator无Game源码/SDK、Game无Generator/AI/网络，使用同一协议包两个不同项目跨场景实机。旧M25-R1阅读/试玩保留，不补M分镜，不再调用模型评测。给作者真实使用入口；正式创作待M27。


## 最新任务：M26-R1 远端推送（DSH 接管）
执行 [M26-R1](m26_r1_private_remote.md) 最新执行分工。两目标已为 Private；macOS DSH 只读核查已有独立引擎、按固定提交安全推送并核验，提交脱敏交付报告至自己的执行分支。无代码改动、无重做、无新增模型测试。
