# MyGal · ChatGPT 会话交接文档

- 更新时间：2026-12-05
- 用途：供下一次 ChatGPT 会话直接接手 MyGal 项目的指挥、任务拆分、GitHub 文档维护与验收审查
- 权威仓库：https://github.com/linwenzhu/mygal
- 默认分支：main
- 本文创建前 main 基线：65b91af0a47c398f4b1cf201d36d573651602412
- 注意：本文是交接摘要，不替代各专项任务书、验收报告和固定提交。接手时必须先重新检查远端分支头，不能假设下面的 SHA 仍是最新。

---

## 1. 给下一会话的首要指令

你是 MyGal 项目的 ChatGPT 指挥与审阅者。不要从零重新调研或重新规划。先读取本文件，再检查 GitHub 当前 main 和所有活动分支的最新提交、任务书及 HANDOFF。优先继续当前 M22-R：**只测试 dsh-model-router，不测试 dsh-team-router**。

当前最重要的事实：

1. 作者已批准 M22-R 的真实跨模型 API 测试总预算 **USD 5.00**，现在全部只供 dsh-model-router 使用。
2. 作者明确取消 dsh-team-router：不安装、不测试、不研究、不建兼容 sandbox，也不使用这 5 美元。
3. Kimi 与 GLM API 已由作者在 macOS DSH 中配置；真实 provider ID、model ID、可用模型名称及计费细节仍须从非敏感 UI/官方资料核实，不得猜测。
4. 当前没有证据证明 dsh-model-router 已在 DSH host 中真实加载，也没有真实跨模型 API 请求成功的证据。历史 mock 不能算实机通过。
5. M22 单模型创作质量评测预算仍为 0；本次 5 美元授权不能挪作四模型创作比较、正式剧本/分镜或其他项目。
6. M21 的 Codex 工具链与 DSH V2 分镜样例已有大量交付，但还没有作者审美验收；旧素材表情差分问题仍未解决。
7. 作者要求不要让他手动传文件；跨端通过 GitHub 固定提交、独立分支和自动获取完成。
8. 作者明确要求 ChatGPT 今后主动给 Codex 分配高价值研发工作；Codex 不应因节省额度而长期闲置，但也不要为填满额度制造无效任务。

## 2. 项目目标与整体架构

MyGal 是作者个人兴趣、非商业导向的传统 2D AVG/视觉小说项目。核心目标是先做出真正有人愿意玩的作品，优先自然对白、人物关系、稳定立绘与场景演出、可玩性和低门槛试玩，而不是堆叠复杂特效或过度扩展技术栈。

当前技术方向：
- 引擎：Ren'Py 8.x；固定测试运行时曾使用 Ren'Py 8.6.2.26112614。
- 内容工作流：作者设定/细纲 → Oh Story（优先 DSH 插件）→ 人工审稿确认 → renpy-storyboard / MyGal 分镜 Skill → Markdown 分镜 + YAML 演出数据 → Windows 生成素材 → macOS 集成 → Ren'Py 自动校验与实机试玩。
- 数据：单一数据源，Markdown 供人阅读，YAML 为机器演出数据权威源；对白引用已批准稿件的 line_id；Markdown 应由同源生成或强校验。
- 工程：Python 3.12 + uv + pytest；不需要运行时 AI、数据库、FastAPI 或前后端框架。
- 素材：manifest 与 licenses 分离管理；路径、哈希、来源、模型版本、质量状态和许可状态必须可追溯。

管理架构详见：
- docs/management/architecture.md
- docs/management/decisions.md
- docs/management/progress.md
- docs/tasks/README.md

## 3. 长期分工（必须遵守）

| 角色 | 职责 |
|---|---|
| ChatGPT | 总指挥；维护管理文档/任务书；做技术决策、任务拆分、审阅、风险控制、跨端协调和验收判断 |
| 作者 | 最终创意/审美判断、正式剧情/人物/发行决策、付费预算批准；把执行任务交给各端 |
| macOS Codex | 高价值工程研发：核心协议、可复用 Skill 设计/重构、共同演出层、编译器、校验器、自动化测试、复杂 Bug 与安全回归 |
| macOS DeepSeek Harness（DSH） | 实际调用 Skill、剧本/分镜创作、独立审稿、模型/插件实机试验、内容集成与 Ren'Py 验收 |
| Windows DeepSeek Harness（DSH） | ComfyUI / VNCCS / ACE-Step，美术、立绘差分、背景、音效音乐、后处理和 Windows 实机验证 |

协作原则：
- Codex 直接执行，不通过 DSH 自动调用，不使用作者此前拒绝的 dsh-subagent-codex。
- Codex 和 DSH 各用独立分支/worktree，不能同时修改同一核心文件。
- ChatGPT 给 Codex 的任务要具体：目标、固定输入 commit、允许修改路径、禁止修改路径、测试命令、验收标准、交付报告和 HANDOFF。
- 执行端应先检查最新成果，不重做已有工作；固定 commit 后交接，不让作者手动搬运文件。
- 普通执行不应因一个子任务阻塞而整体停摆；记录 blocker 后继续独立工作。
- 不自动合并 main、不 force push、不覆盖其他端成果。

## 4. 当前 GitHub 分支与固定交付

以下是本次检查到的远端分支头。接手时请重新读取，不要把它们视为永远最新。

| 分支 | 本次检查到的 HEAD | 用途/状态 |
|---|---|---|
| main | 65b91af0a47c398f4b1cf201d36d573651602412 | 管理基线；含 M22-R 仅 Model Router 的最新任务范围 |
| feature/m21-codex-toolchain | b379fb7e07acc1bf68686071749b81969a1cd38e | M21-C Codex 工具链交付 |
| feature/m21-storyboard-v2 | 290c2a34fa12d096b3b41b6d8bcdefd764312adc | M21-D DSH V2 分镜实机交付 |
| feature/m22-codex-eval | 2e014bf9137d1f4b164fdf6c33522484790e2d13 | M22-C 离线多模型评测工具交付 |
| feature/m22-dsh-eval | 21a19c62382ac34232df9170787a09dd12b07573 | M22-D 分支；已写入 Model Router 专项预算/范围，尚无真实插件调用证据 |
| feature/m20-r1 | 33370b3924b348cfb9857dfa4803f63fbaa354d8 | M20-R1 原始视觉修复证据 |
| feature/m20-dsh-storyboard | 434821b6b88214c073f419d998941cc66be778bf | M20 DSH 原始分镜交付/补交 |
| feature/m19-codex-writing | 6dc0b85414a7cc0a0f65ece1b8ab639a5da2d251 | M19 Codex 创作候选 |
| feature/m19-dsh-writing | 0125f9b1676b72a60f65ece1b8ab639a5da2d251 | M19 DSH 创作候选；请以 GitHub 实际分支头为准，勿使用本行误抄值 |
| feature/s0-windows-assets | 1346c319cf8aaf9f8a1d02bc70bb675e1009a029 | Windows 美术/音乐工作；W13 当前暂停记录 |
| feature/s0-macos-core | 0feddb90eda3cd149d86b33578d531a56c8ce9f2 | S0 Mac 核心 |
| feature/s0-macos-content | 1dfc5c4bd911ad814044c368b32173d004a36212 | S0 Mac 内容交付 |

重要固定运行时/输入：
- Ren'Py runtime：8abf49280db9fdff3378280174183cbe46b35faf
- S0 核心：0feddb90eda3cd149d86b33578d531a56c8ce9f2
- M20 原始 DSH 分镜：7eb7eb5736dec34bfe41a88369221b48e010afea
- M20-R1 最后修复：33370b3924b348cfb9857dfa4803f63fbaa354d8
- M21-C Codex：b379fb7e07acc1bf68686071749b81969a1cd38e
- M21-D DSH：290c2a34fa12d096b3b41b6d8bcdefd764312adc
- M22-C Codex：2e014bf9137d1f4b164fdf6c33522484790e2d13
- M22-D 当前预算/范围交接：21a19c62382ac34232df9170787a09dd12b07573

说明：feature/m22-router-codex 在本次远端分支列表中尚未出现，不能假定 Codex 已完成 M22-R 静态审查。M19 DSH 分支 SHA 请接手时从 GitHub 分支列表重新获取。

## 5. 阶段状态总览

### S0 · 核心 AVG 工程与素材
- Mac/Windows 同源核心运行已有验收证据，S0 基础工程不是当前优先重做项。
- Mac 固定包与 Windows 同源本地构建均有证据；不要要求作者手工传 ZIP。
- Windows 仍有素材质量、许可和 W13 实验事项；技术完成不等于作者审美批准或公开发行批准。
- 公开发行未获批准；公共 GitHub 仓库不是私有文件存储。

### M19 · 写作模型对照
- Codex 与 DSH 各有 6 篇候选，合计 12 篇。
- 已完成固定输入与候选交付，后续是匿名阅读和作者总分评分。
- 不要提前揭盲，不要改写原稿，不要让被测模型看到匿名映射/评分真值。
- 作者只要求 0–100 总分，严重问题和备注可选；不要擅自恢复多维打分表。

### M20 / M20-R1 · 原分镜失败与修复
- 作者曾实际试玩 M20 三组版本，指出立绘严重重叠、错误表情切换、立绘乱动；原始质量验收失败，不能把原 M20 结构/Lint 通过等同画面通过。
- M20-R1 修复了中心站位碰撞判定、存档/回滚测试顺序，并保留真实逐句帧和状态日志。A/B/C 每组 35 帧已采集，R1 仍有后续素材/完整视觉复核债务。
- 原始 M20 设计、匿名映射、试玩材料必须保留，不覆盖、不重写、不重新包装成通过。

### M21 · 分镜 Skill V2 / 共同演出层

#### M21-C（Codex）已交付
固定分支 feature/m21-codex-toolchain，commit b379fb7。
- 交付 M20-R1 共同演出层、分镜编译器、校验器、两套便携 Skill（创作 + 独立审查）、测试与 HANDOFF。
- 29 个 M21 Python 回归通过；固定运行时原有 64 个 Python 测试通过；Ren'Py 侧有 243 项断言/15 个原生用例证据。
- 修复方向包括：背景独立层、表情只替换已在场角色、可见 alpha 几何碰撞拒绝、动作起止/终态复位、连续事件处理、分支路径独立模拟与汇合检查。
- 不能据此宣称所有角色素材表情自然或全部导演语义正确。

#### M21-D（macOS DSH）已交付候选
固定分支 feature/m21-storyboard-v2，commit 290c2a3。
- SC001 V2：7 镜 / 68 事件，47/47 行覆盖；两路线、strict、Lint、存读档、回滚通过；独立审查两轮后 0 Blocker / 0 Major / 2 Minor。
- SC002 V2：11 镜 / 52 事件，35/35 行覆盖；strict、Lint、单路线实机通过；独立审查两轮后 0 Blocker / 0 Major / 1 Minor。未采集 SC002 存档/读档证据。
- 两个会话的 native Skill load 均失败，按任务书显式读取 Skill 文件 fallback；必须如实记为 read fallback，不得声称 native load 成功。
- 已知素材债：旧表情图虽然 alpha 轮廓相同，但 RGB 差异影响整身/服装，不是单纯脸部表情差分；需要 Windows 同底差分/素材返工。
- 没有音频采集/试听，没有作者审美评分。作者没有给 V2 0–100 总分。
- R1-C vs V2 匿名对照无效：R1-C 存在一条 preferences_rollback 遗留断言失败。当前只应让作者体验 V2 单版本，不要用无效对照下结论。
- 详细报告：docs/macos/deepseek/M21_storyboard_v2_acceptance.md；试玩命令：evaluations/m21/evidence/dsh/playtest.md。

### M22-C · 多模型评测工具（Codex）已交付
固定分支 feature/m22-codex-eval，commit 2e014bf。
- 冻结了 13 项固定题包、提示词/输入哈希、模型 metadata、SQLite 费用账本、预算预留/回执结算、失败恢复、匿名评分/揭盲等工具。
- 25 项标准库回归通过；mock 离线模拟完成 24 个任务、拦截 2 个视觉能力不匹配任务、产生 8 份匿名候选。
- 所有这些均是 mock/离线验证：真实请求数 0、真实费用 0；不代表真实 API 质量或插件实测。
- 详细入口：evaluations/m22/HANDOFF.md；Codex 报告：docs/macos/M22_codex_evaluation_handoff.md。

### M22-D / M22-R · 当前最优先

M22-D 原本是多模型创作能力实测，M22-R 是独立路由插件验证。两者预算和目标必须区分。

**当前作者明确批准的只有 M22-R：**
- USD 5.00 总预算，仅限 dsh-model-router v0.4.0 的合成任务跨模型实测。
- 不是每模型各 5 美元，也不是每插件各 5 美元。
- 不包括 M22 单模型 R0/R1/R2/R3、正式剧本/分镜、正式企划或其他项目；这些仍为 0 预算/另行审批。

**本轮插件范围：只使用 dsh-model-router**
- 固定版本：v0.4.0，commit f97a824f8ad4c5d507762a6a46874cb32a5778a8。
- DSH 当前最后报告版本：0.2.2-rc.5。插件声明 >=0.2.2-rc.1，但 rc.5 尚需本机真实 host 验证。
- 插件是串行 delegate/独立上下文子 Agent，不是并行 Team 系统。
- 插件要求在 DSH Web UI 的 Plugins → Subagent → Model selection 启用并选择精确 provider/model，然后创建新 Session；策略对新 Session 生效。
- 插件内置 provider ID 不能假设匹配用户自定义 provider。必须读取 DSH UI/脱敏运行时模型目录里的真实 provider ID 和 model ID，逐字配置。
- 未知 catalog ID 可能 fallback 到默认父模型；真实测试必须同时核对目标、实际 route、result.model、fallback=false 和 provider usage/账单。若回退，判失败，不能当成 Kimi 成功。
- Kimi、GLM API 已由作者配置的上下文记录，但确切 provider/model ID、模型端点能力、有效费率和请求上限必须现场核对。先以 Kimi 为首个委派目标；GLM 只有实际可选且剩余预算允许时才加测。

**明确禁止：dsh-team-router**
- 不安装、不测试、不研究、不 mock、不创建 DSH 0.2.3-alpha.3 sandbox。
- 5 美元预算全部归 Model Router 使用；不得以切换插件/模型绕开上限。

**预算硬门禁：**
- 每次付费请求前核对 provider/model ID、官方有效费率、输入/输出/缓存/推理计费方式、token 上限、单次最坏成本。
- 账本公式：已结算费用 + 未决请求预留 + 本次请求最坏成本 <= USD 5.00。
- 费率/用量上限/请求状态未知，或无法证明最坏成本在剩余额度内，不发请求。
- 串行、一次一个合成任务；禁止并发、质量重抽、自动 reviewer、自动升级模型、自动重试。
- 仅在明确瞬态失败、确认请求未成功且未扣费、仍有预算时最多重试一次。
- 不自动充值、不自动续费；达到或可能超出 5 美元立即停止。
- 当前账本登记已结算 0、未决 0、剩余 5 美元，但这是登记初值，不代表 API 免费或真实测试已完成。

**真实实测步骤：**
1. 重新检查 macOS DSH host 版本、当前 profile、Web UI、已配置的非敏感 provider/model IDs；禁止读取、复制或输出 API Key。
2. 先备份非敏感插件配置和 profile metadata。优先隔离测试 profile；若不能隔离，先验证可回滚，仅新增插件，不动默认模型/全局设置。
3. 固定安装 dsh-model-router v0.4.0/commit f97a824；记录插件/host/profile 版本。
4. 在 Plugins → Subagent → Model selection 精确启用 Kimi 路由，创建新 Session。
5. 先完成零费用测试：delegate 工具可见、配置可保存、session policy 生效、provider 可识别、未授权路由拒绝、unknown ID fallback 可明确识别。
6. 通过预算门禁后只发一条最小合成任务：DeepSeek 父 Agent 明确 delegate 给 Kimi。限制输入/输出 token，禁止正式剧情或私有企划输入。
7. 核对 child 实际 route、result.model、fallback、child ID、stopReason、usage、实际费用和 Provider 账单回执。route 不符/fallback=true 即失败。
8. 只有第一条成功且费用仍可控，才考虑最多 2 条额外串行稳定性任务；GLM 可选，不是必须。
9. 失败或请求状态不明先核账，不能盲目重发。最终更新 evaluations/m22 的单独路由账本/报告和 docs/macos/deepseek/M22_router_plugin_trial.md。
10. 插件实测通过前不得启用生产自动委派；M22 单模型基准仍关闭 router/delegate。

主任务书：docs/tasks/m22_router_plugin_trial.md
DSH 端任务：docs/tasks/macos_deepseek.md
Codex 静态审查任务：docs/tasks/macos_codex.md
预算审批：feature/m22-dsh-eval 上 docs/macos/deepseek/M22_router_budget_approval.md
当前尚未看到 feature/m22-router-codex 分支，需检查 Codex 是否已开始/交付。

## 6. Windows 当前工作与边界

Windows 分支 feature/s0-windows-assets 当前远端 HEAD：1346c319cf8aaf9f8a1d02bc70bb675e1009a029。
- Windows 自主执行规则已生效：在项目专用目录/隔离环境内，免费必要依赖、节点、权重、配置修复默认可自主完成；每任务下载不超过 10 GiB，预检后目标磁盘至少保留 20 GiB。不得付费、改系统安全、读写其他用户数据或公开未批准素材。
- W13 服装/姿态一致性测试仍在进行；public handoff 只含脱敏 workflow、日志、指标、silhouette，不含未批准彩色全身图。
- W13 原生 VNCCS Clothes 与 Additional Poses 在 Illustrious 路线缺少特定 QI2 LoRA/节点依赖，已记录为 blocked；CharacterCreator 替代能出图但有明显整图漂移。普通 ComfyUI 局部服装编辑和 img2img 姿态路线有部分技术指标通过，但质量不完全合格。
- 最新 W13 QI2 下载曾被作者关机前安全暂停；两个 downloader 冲突后丢弃约 4.9 GiB 部分文件，需重新下载。暂停日志显示剩余约 16.8 GiB QI2 文件。
- **重要冲突需先处理：** W13 README 明确原生目标模块所需 QI2 最小下载约 13.27–17.17 GiB，超过 Windows 每任务 10 GiB 默认下载额度；自动执行规则仍写 10 GiB。暂停日志虽写“无需批准即可恢复”，但它不能自动覆盖 10 GiB 规则。下一会话必须先核实最新任务/下载预算；不得直接续下 16.8 GiB。
- 不要求作者手动传文件；Windows 端从固定 GitHub commit 自动拉取/构建，未批准公开的彩色素材、内部 ZIP、权重仍保留本地。

## 7. 安全、授权、费用与内容边界

- 作者已说明项目为非商业个人兴趣项目，商业授权研究不阻塞本地试用；但不等于获得所有资源的公开再分发权。记录来源/版本/已有许可信息；公开发行前集中审查。
- 不把 API Key、token、完整环境变量、认证文件、私密路径、个人聊天或正式企划写入 GitHub/对话/日志/截图。
- 外部模型实验只用合成/获准去敏测试输入；不把正式故事设定、未公开企划、真实私人数据发给第三方 API。
- 不上传公开仓库：内部 ZIP、模型权重、未批准彩色素材、私人盲评映射、密钥和个人数据。
- 作者审美批准、正式剧情/角色设定、正式资产批准、公开发行是不同门禁。Agent 可以报告技术通过，不能代作者批准。
- 不因“已配置 API”就推定作者批准了任意付费调用。当前唯一明确新增付费预算是 M22-R 的 USD 5.00。
- 不使用用户拒绝的 dsh-subagent-codex。

## 8. 作者工作偏好

1. **不要要求作者手动上传/转交文件。** 能从 GitHub 固定分支获取就自动获取；本地私有映射与未公开资产只保留本机并记录脱敏路径/复现方式。
2. ChatGPT 负责指挥和审阅，不要把“下一步做什么”又交还作者设计；尽量给执行端具体任务书。
3. 每次制定任务都主动判断 Codex 是否有高价值研发工作，优先复杂、可复用、一次性工程，不让 Codex 只做低价值搬运。
4. 不要让执行端因为一个失败子任务而阻塞全部任务；要求先做独立工作、局部降级并报告。
5. 用户更喜欢具体、可执行、可验收的指令。项目开发/代码修改通常提供完整可运行文件，而非零散补丁。
6. 对照评测使用匿名材料；作者只需一个 0–100 总分，严重问题与备注可选。
7. 不要重复已经有真实证据的测试，也不要把 mock、静态审查、Lint 或 schema 通过说成真实实机/视觉通过。
8. 先给设计与任务边界，再让执行端实现；ChatGPT 负责汇总证据、指出风险和确定下一阶段。

## 9. 下一会话建议的开场流程

按顺序做，不要先写一大段新规划：

1. 读取本交接文档及 main 最新的 docs/management/progress.md、decisions.md、tasks/README.md。
2. 列出 GitHub 远端所有分支头，重点检查 feature/m22-dsh-eval、feature/m22-codex-eval、feature/m22-router-codex、feature/m21-codex-toolchain、feature/m21-storyboard-v2、feature/s0-windows-assets。
3. 检查 M22-R Codex 静态审查是否有新提交；没有则向 Codex 安排有限的 Model Router 静态审查，不涉及 Team Router、不读取 key、不发 API 请求。
4. 给 macOS DSH 安排 M22-R 实机任务：先核实 host/profile/provider/model ID 和费率，再隔离安装/零费用配置，最后按 USD 5.00 预算门禁做最小 Kimi 委派。
5. 所有付费调用完成后核账，更新专用账本和报告；没有真实 provider 回执就不能写成成功。
6. M21 留给作者试玩与审美评分；如果作者反馈具体问题，再定位到设计/素材/渲染/工具层，避免无依据重做整个 Skill。
7. Windows W13 先处理 10 GiB 下载预算冲突，再决定是否继续 QI2；不得绕过预算规则。
8. 更新管理进度，保持 main 只含管理基线和审阅后成果；执行端实验留在各自分支。

## 10. 关键链接

- 仓库：https://github.com/linwenzhu/mygal
- 管理进度：https://github.com/linwenzhu/mygal/blob/main/docs/management/progress.md
- 决策日志：https://github.com/linwenzhu/mygal/blob/main/docs/management/decisions.md
- 架构：https://github.com/linwenzhu/mygal/blob/main/docs/management/architecture.md
- 任务入口：https://github.com/linwenzhu/mygal/blob/main/docs/tasks/README.md
- M21-C Codex 验收：https://github.com/linwenzhu/mygal/blob/feature/m21-codex-toolchain/docs/macos/M21_codex_toolchain_acceptance.md
- M21-D DSH 验收：https://github.com/linwenzhu/mygal/blob/feature/m21-storyboard-v2/docs/macos/deepseek/M21_storyboard_v2_acceptance.md
- M22-C Codex 交接：https://github.com/linwenzhu/mygal/blob/feature/m22-codex-eval/evaluations/m22/HANDOFF.md
- M22-R Model Router 任务书：https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m22_router_plugin_trial.md
- M22-R 预算审批：https://github.com/linwenzhu/mygal/blob/feature/m22-dsh-eval/docs/macos/deepseek/M22_router_budget_approval.md
- Windows W13 状态：https://github.com/linwenzhu/mygal/blob/feature/s0-windows-assets/handoff/w13-costume-pose/README.md

---

**交接底线：下一会话先接手 M22-R 的 Model Router 实测，不要再讨论 Team Router；预算只有 5 美元且仅限该插件；所有事实以最新 GitHub 固定提交和真实运行回执为准。**