# 当前任务入口 · S0
ChatGPT 统一维护，执行端只读本目录。任务书为本轮有效版本，取代此前聊天中的旧版分工。启动前读取管理文档及依赖调研报告；从最新 main 创建对应分支，若已有分支或未提交成果先检查并保留。

| 执行端 | 任务 | 分支 |
|---|---|---|
| Windows DeepSeek Harness | [windows_deepseek.md](windows_deepseek.md) | feature/s0-windows-assets |
| macOS DeepSeek Harness | [macos_deepseek.md](macos_deepseek.md) | feature/s0-macos-content |
| macOS Codex | [macos_codex.md](macos_codex.md) | feature/s0-macos-core |

## 协作门禁
Windows 和核心端可立即并行。内容端可立即进行隔离 Skill 安装、测试创作和原版分镜；依赖正式 schema 的产物等核心端契约经审查后再适配。不得自行合并 main、强推、覆盖其他端、修改管理任务文档。已有旧版 macOS 单人任务如未提交，应先保存并报告文件归属，禁止重复实施或丢弃。每端输出实际报告、commit、分支、证据路径；不确定事项可记录阻塞并继续独立工作。作者转发任务，ChatGPT 审核后安排集成。

## 最新调度
核心 0feddb9 已有实际工程，暂冻 S0 契约。三个任务书末尾最新追加指令优先于旧内容。Windows 与 macOS DeepSeek 立即推进，Codex 暂停。核心分支源于旧基线，集成需保留 main 管理目录；不得自动合并 main。审阅记录见 ../reviews/2026-12-04-s0-macos-core.md。

## 22:24 调度
macOS 内容端 dd53c85 独立验收基本通过，最新追加指令仅有限修复/干净复验后暂停，等待 Windows。Windows 真实素材是主路径，优先交可审核的 SC001 素材。Codex 不新增任务。参见 ../reviews/2026-12-04-s0-macos-content.md。

## 第二轮修复调度
46de258 通过主要回归；Mac 仅修构建输出目录安全、S0 新 ID 隔离和内部严格检查后暂停。Windows 原任务不变，真实素材仍是关键路径。Codex 暂停。详见 ../reviews/2026-12-04-s0-macos-residual.md。

## 双端交付调度
Mac 9b2b68e、Windows 6e76047 已交付；进入预检、作者质量/内部许可审核、实际导入与双机包验收。优先执行两端任务书末尾双端交付任务；未审批禁止 apply，不合并 main。Codex 暂停。详见 ../reviews/2026-12-04-s0-dual-handoff.md。

## 最新调度 · 内部包与 W11
Mac 已实际打包与实机验收；Windows 待同包验收及 [W11 表情差分专项](windows_vnccs_expression.md)（S0 必做）。原生 VNCCS 尚未出图，必须实际验证或经作者确认替代路线。实验隔离、不重做旧包、Codex 暂停。见 ../reviews/2026-12-04-s0-package-vnccs.md。

## 最新交付规则：禁止要求作者手工传文件（覆盖所有旧 ZIP 传输指令）
作者要求所有跨端交付自动化。MyGal 当前 GitHub 仓库为 public，S0 内部测试包尚未获公开发行批准，禁止将 ZIP 上传 public Releases、公开网盘、Git LFS 或直接入 Git。既有文件不追加公开传播。无需改变仓库可见性、创建新仓库或配置额外账号。
Windows 端直接从 GitHub 拉取已集成固定源码 commit 8abf49280db9fdff3378280174183cbe46b35faf（证据提交 1dfc5c4bd911ad814044c368b32173d004a36212），在单独 detached worktree 中重建 Windows 内部包；不得覆盖 Windows 素材分支。使用 Ren'Py 8.6.2.26112614、uv sync --locked、项目现有 build_entry --channel internal --sdk <SDK绝对路径> --packages win；默认使用该独立 worktree 中尚不存在的专用输出目录，不传入现有目录。先核对固定源码 commit、已集成10项清单 SHA256 和导入文件实际哈希，再运行 pytest、strict、Lint 和原生测试；实际构建、解压、运行 Windows ZIP，记录本地生成的 ZIP SHA256、两个分支、存读档/两路径/中文/音频/回滚/显示实机结果。若 Windows SDK CLI 参数不兼容，从本地 SDK 文档及实际 launcher 核实并使用安全等效命令，不绕过门禁。
Windows 重建包的 ZIP SHA256 可以不同于 Mac 原先构建的 Windows ZIP（时间戳、构建环境等），禁止宣称是 Mac 原 ZIP 字节级同一包；本轮验收口径变更为同一固定源码、同一资产哈希、同一 SDK 版本下各自构建并真实运行，两端记录各自包哈希。Mac 已有包验收证据不重跑，保留本地旧 ZIP，仅需确保证据和源码可获取。若必须验证同一个二进制包，以后在用户明确批准私有访问受控渠道后由执行 Agent 自动上传下载；当前无需该条件，不要求作者手动传文件。W11 继续并行、不覆盖旧集成资产。不得公开发行、调用 Codex 或擅自合并 main。

## 最新调度 · M19 剧本模型对照
作者要求比较 Codex 与 DSH。临时启用 Codex 仅写作实验；Mac DSH 并行写作，执行 [M19](m19_writing_model_comparison.md)。先 C/D 三题，后 A/B 三题；W11 与 Windows 同源实机不变。M20 分镜后置，不新增工程任务。

## 最新调度：W11/W12/M19
Windows W12同源实机核心通过；W11 C技术可行、B原生依赖阻塞，等作者授权或替代决定，保留实验成果。DSH M19六篇已交，等Codex A/C后匿名汇总。无需手工传文件、重复工程或启动正式内容。见 ../reviews/2026-12-04-s0-w11-w12-m19.md。

## 最新调度：M20 已获作者同意
Mac DSH立即执行 [M20分镜对照](m20_storyboard_comparison.md)；M19独立保留，Codex仍只做M19，Windows W11依赖安装仍待独立授权。先完成SC001三组设计与实机，再补SC002/003分镜；不手动传文件、不公开包。

## 最新调度：M19/M20交付复审
M19十二篇完成，Mac DSH匿名整理；M20九份及SC001三组实机完成，但远端缺转换/构建脚本，补交原脚本与最小复现证据，不重写实验；Codex暂停。W11等待作者明确依赖安装授权或接受替代方案。见 ../reviews/2026-12-05-m19-m20-w11.md。

## 最新 Windows 调度（覆盖历史等待条款）
W11 原生已技术完成 0319eb744c9f410ee5962738f8e735eef9fb4f13，不重复；W12完成。Windows 按 [自主执行规则](windows_autonomous_execution.md) 继续 [Windows任务](windows_deepseek.md) W13 最小服装/姿态验证，M20 Windows试玩在脚本可获取时自动构建，缺输入时不等待；作者审美与许可单独排队。Mac M19匿名汇总/M20补交、Codex暂停不变。

## 最新调度：M20-R1
作者实玩三个版本均严重演出异常，暂停M20盲评；Mac DSH执行 [M20-R1](m20_visual_repair.md) 共同演出层修复、素材隔离、逐句与实机视觉验收，保留原稿。M19匿名阅读独立继续，Codex暂停，Windows W13原任务继续。禁止将技术可运行视为演出通过。

## 最新调度：M21
Mac DSH优先完成R1共用演出修复并开展 [M21 分镜Skill V2](m21_storyboard_skill_v2.md)，复用Drama Skills、GalForge与既有renpy-storyboard，独立创作/审查，SC001小规模实机对照及SC002复用验证。非商业本地试验不以商业许可调研阻塞；不公开内部素材/包。M19匿名整理独立继续；Windows既有任务不变，Codex暂停。

## 最新调度：Codex重新启用，长期研发分工
作者明确要求主动给Codex安排高价值工作。[M21-C](m21_codex_toolchain.md) 由Codex负责R1共同演出层、V2创作/审查Skill、编译器、校验器及核心回归；[M21-D](m21_dsh_validation.md) 由Mac DSH负责交接、M19匿名整理、固定素材控制及真实Skill使用/内容生产/独立视觉验收。两端独立分支、不得同时修改同一工具，固定commit自动交接。Windows既有任务继续。以上覆盖所有历史暂停Codex/DSH包办M21的调度；以后按D013主动分配Codex高价值工作。

## 最新追加：M22 多模型选型
作者准备API，新增 [M22任务书](m22_multimodel_evaluation.md)。Codex负责固定评测工具与router研究，M21 P0先收尾；Mac DSH接入能力核查及实际对照，预算批准前只做无收费准备。P0 DeepSeek Flash/Pro、Kimi、GLM，实际ID以Provider为准；Windows第二阶段视觉测试，当前原任务继续。默认不启用自动路由、不上传密钥/正式企划、不手传、不合并main。

## M22-R · 多模型路由插件实机试验
作者最初提出的双插件试验方案已被后续决定收窄；当前只执行 [M22-R](m22_router_plugin_trial.md) 中的 dsh-model-router v0.4.0 实测，不测试、不安装、不研究 dsh-team-router。单模型基准关闭 router。


**M22-R 预算：** 作者已批准本轮 dsh-model-router 单插件跨模型实测合计 USD 5.00，详见 [M22-R 任务书](m22_router_plugin_trial.md) 的预算审批段。此授权不覆盖 M22 单模型评测或正式内容生产。


**M22-R 范围更新：** 本轮仅测试 [dsh-model-router](m22_router_plugin_trial.md)，不测试、不安装、不研究 dsh-team-router。作者批准的 USD 5.00 总预算全部适用于 Model Router 合成跨模型实测，其他 M22 单模型任务预算不变。


## 2026-12-05 最新调度 · M22-R1 / W14（覆盖旧调度）
Codex 静态审查 46b6d782bb07fa4c4b80aa327f8479baf0395368 已接受：23/23 离线测试通过，Host/真实 API 尚未验证；高风险为未知 ID 先派单再 fallback、配置路由不是 Provider 身份、无硬预算/去重。Windows W13 699193895c86d8b527e1021e2753bc650147d756 已完成 QI2 下载及原生 Clothes 生成，静态姿态参考的原生 AdditionalPosesGenerator 部分通过，Pose Studio 仍 blocked，审美未验收。

| 执行端 | 最新任务 | 执行分支 |
| --- | --- | --- |
| macOS Codex | [M22-R1 严格适配与预算守卫](m22_r1_codex.md) | feature/m22-router-codex |
| macOS DSH | [M22-R1-D Host 零费用预检](m22_r1_macos_dsh.md) | feature/m22-dsh-eval |
| Windows DSH | [W14 角色一致性联合验证](w14_character_consistency.md) | feature/s0-windows-assets |

三端并行；DSH 仅阶段 C，真实付费委派须经 R1 固定交付审阅及 Host 预算门禁后由指挥再次调度。原 USD 5.00 专项额度保留，不新增预算；仅 Model Router，不安装/测试/研究 Team Router。M22 单模型仍 0 预算；M21 审美、M19 匿名评分独立保留。任务书直接由 ChatGPT 上传 GitHub，Agent 自取，不要求作者手传。


## 最新调度 · M22-R2（2026-12-05）
R1 Codex 4ff4bc052cd7aff143fd77cade0b46c27df5770b（48+23 离线测试通过）已接受离线交付；DSH 075c335607b9951bbbc865ee88a2b27d33ea5c37 原版隔离安装/启动部分通过，delegate 与 GUI Session 授权未完成且已回滚。现推进 [M22-R2-C 插件封装](m22_r2_codex.md) 与 [M22-R2-D 安装/作者授权](m22_r2_macos_dsh.md)。Codex 先交可安装严格包，DSH 并行查官方费率/准备隔离环境，固定 SHA 经审阅后安装，再通知作者手动授权；不要提前卸载就绪环境。真实推理暂不放行，5 USD 专项预算不增加，仅 Model Router。Windows 继续 W14，不重复派单；最新 4a47f613 为 W11 clothed B 六表情证据，不能直接替代 W14 全部验收。


## 最新调度 · M22-R3 生产端（2026-12-05）
作者明确希望直接在日常 Desktop 使用 Model Router。R2 3ca76f7 安装/注册证据接受，但其隔离守卫与全局 veto 不适合生产；DSH 0417c22 生产试装拒绝后已回滚。发布 [M22-R3 生产插件](m22_r3_production_router.md)，Codex 优先最小兼容生产包，DSH 先准备，审阅后备份并安装到日常 Desktop，必要时请作者 GUI 授权。旧隔离授权调度取消，R2 检查包保留。专项 USD5 范围不扩大，Agent 不擅自付费试验；仅 Model Router。W14 技术结项，不重派。


## 最新调度 · M22-R4 / M23（2026-12-05）
R3 Codex 6cf18c7 及 DSH 9baab10 已审阅：112项自动化测试、11项真实Host检查；生产安装和作者两次Kimi委派技术通过，实际费用未核、专项5 USD仍未放行。GLM插件配置5.3与GUI5.4不一致。发布 [M22-R4](m22_r4_glm_route.md)（DSH最小配置修正）及 [M23创作评测](m23_writing_evaluation.md)（Codex复用评测工具、DSH并行准备）。M23新增付费预算0，等作者批准成本方案；M24分镜/M25流水线仅后续计划。Router工程停止扩张，仅Model Router。W14结项，不重派。


## 最新调度 · M23-R1 内部创作对照（2026-12-05）
DSH 4f8f964 已生成4篇实际旁路预览（DeepSeek Flash/Kimi 各两篇），原严格 ledger 仍0、prompt差异及 output cap 超限如实保留，估算约 USD0.247145（非账单）。接受四篇为探索性内部样本，**不重跑**。执行 [M23-R1](m23_r1_internal_writing.md)：DSH 先交匿名阅读与单一总分表，再准备 GLM5.4 两篇补测、M24 零费用准备；新增付费预算未批准，不挪用 USD5 Router 专项。原严格 ledger 不修改、不伪造票据；Codex 暂不追加工程，Windows W14 结项。


## 最新调度 · M24 三模型分镜实机对照（2026-12-05）
M23-R1 DSH ad02d21 已完成3模型×2题共6篇，作者临时排序 Kimi > GLM > DeepSeek（无数字分，跨批次、小样本），内部写作选型结项；已知估算约USD0.5564含GLM探针，不是账单。发布 [M24-C](m24_codex_storyboard.md)（Codex复用M21统一题包与实机验收）和 [M24-D](m24_macos_dsh_storyboard.md)（DSH三模型同SC001分镜、匿名可玩演出）。首轮最多3份，SC002不提前生成；先零费用准备，M24真实费用须新明确审批，旧Router USD5不可挪用。W14结项，M25待另派。


## 最新调度 · W15 音乐专项（2026-12-05）
Windows 已有 ACE-Step 1.5 Turbo 日常45秒BGM、循环Opus与两种合成音效技术证据，人工试听和多情绪配乐未完成。作者要求下发 [W15 音乐生成与实机试听](w15_music_generation.md)，复用现有Windows模型，一次初始化串行生成六类纯器乐，统一音频/循环/响度，独立Ren'Py试听场景，作者单一总分。无新模型下载/外部付费API/生产改动；与M24并行，不改变SC001冻结素材。W14保留结项。


## 最新调度 · M25 最小正式创作流水线（2026-12-05）
M24-C 436eb8d 工具交付，40测试通过；DSH f50fae1 首轮2/3可玩、Kimi原稿branch state blocked；作者要求确定性修复后3/3可玩，暂定偏好Kimi修复版>GLM>DeepSeek，单场景、非严格首稿排名。M24费用估算非高峰$0.919/峰价$1.180，实际账单未知。发布 [M25-C](m25_codex_pipeline.md) 和 [M25-D](m25_macos_dsh_pipeline.md)：复用共同合成初稿，独立Kimi审稿 vs GLM审稿，等机会Kimi修订/分镜，确定性有限修复与匿名实机。最多6个逻辑生成任务，真实M25预算须明确审批；先零费用准备。W15继续，不重复M23/M24，不扩建Router。


## 最新调度 · M25-R1 修订门禁收尾（2026-12-06）
M25-C 62ad2d8（60测试），DSH 228d119（S Kimi链可玩、M GLM审稿漏F02后Kimi改L013被拒；无M终稿/分镜，作者未评分，估算$0.9706–$1.1076，实账未知）。发布 [M25-R1](m25_r1_revision_approval.md)：Codex 最小申请/独立审批/精确绑定及回归，DSH 复用历史失败稿生成待批申请并在作者明确批准后重新验收同一候选；不重跑模型，不修改历史审稿分，不补M分镜。新增模型请求0，W15继续，M26另派。


## 最新调度 · M26 生成引擎与游戏引擎解耦（2026-12-06）
作者确认长期目标是复用一套生成引擎与游戏核心制作多部 GAL。M26 改为架构专项，正式企划顺延 M27。发布 [M26 总任务](m26_architecture_decoupling.md)、[M26-A/B/C Codex 工程](m26_codex_decouple.md)、[M26-D/E DSH 验收](m26_dsh_independent_acceptance.md)。目标 mygal-generator 与 mygal-game 两个独立仓库，唯一内容交付接口为版本化 Content Package v1，能力描述只作静态数据；旧仓库保留管理与历史。两端干净独立环境、两个不同项目（含跨场景）、真实 Ren'Py/构建、安全负例。新增模型预算0，不重跑旧评测、不加前后端。Windows 优先 W15，交付后复验 Game。


## M26-R1 私有仓库远端交付（2026-12-06）
作者明确批准两个新仓库改为 Private。执行 [M26-R1](m26_r1_private_remote.md)，Codex 核验身份权限、仅修改两目标可见性、确认 PRIVATE 后安全推送已有独立固定代码，验证远端 SHA；原 mygal 不变。无需重做迁移或模型测试；Windows W15 优先。


M26-R1 更新：作者指定 macOS DSH 接管远端核查、推送及交付报告；Codex 不必参与简单推送工作。任务见 [M26-R1](m26_r1_private_remote.md)。
