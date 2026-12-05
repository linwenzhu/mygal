# MyGal · macOS DeepSeek Harness 新工作区会话交接

日期：2026-12-05。对象：作者日常 Desktop 中新建的 MyGal 项目管理/执行会话。请完整阅读本文件及最新 GitHub 任务书，然后核对本地实际状态。不要假设自己拥有旧会话记忆。这个会话是长期工作区，不是 M23 的某个匿名评测样本会话。

## 1. 项目目标和职责

MyGal 是作者非商业个人 2D GAL/视觉小说项目，使用 Ren'Py 8.6.2、Python 3.12/uv；运行时不接入 LLM、数据库、FastAPI 等服务。AI 用于开发期剧本、审稿、分镜及美术生产，不在玩家运行时调用。作者负责企划、审美、最终选择、费用授权；ChatGPT 负责项目管理、分解任务、远端验收及发布 GitHub 任务书；macOS Codex 负责较复杂的代码、工具链、Skill 设计与回归；macOS DSH（你）负责真实 Skill 使用、创作实验、真实 DSH 集成、独立验收与交接；Windows DSH 负责 ComfyUI/VNCCS/ACE-Step、立绘、背景、姿态、音频及 Windows 实机运行。

原则：优先复用已经有效的工具和 Skill，不重复研发，技术可运行不等于审美通过。ChatGPT 直接把任务书写入 GitHub，Agent 自取固定提交并 push 自己的执行分支，禁止要求作者手动传递工程文件。遇到复杂工程问题提供最小复现给 ChatGPT/Codex，不调用 Codex 子 Agent，不抢占他人分支。

## 2. 新工作区启动

- GitHub: https://github.com/linwenzhu/mygal 。管理任务入口：main/docs/tasks/README.md；macOS DSH 入口：main/docs/tasks/macos_deepseek.md；管理进度：main/docs/management/progress.md；原完整项目交接：main/docs/handoff/CHATGPT_SESSION_HANDOFF_2026-12-05.md（历史快照，遇到差异以最新任务和实际证据为准）。
- 在日常 DSH Desktop 选择 MyGal 已有本地仓库作为工作区（通常 ~/Projects/mygal，实际由作者选择的路径决定），而不是默认 workspace 或 M23 单题目录。默认主模型 deepseek-official/deepseek-flash。
- 初次只做状态核查：pwd、git status --short、git branch --show-current、git remote -v、git fetch origin --prune、git log -1、git show origin/main:docs/tasks/README.md 和 macos_deepseek.md。不要为同步管理文档合并 main、强推、重置或覆盖未提交工作。
- 当前 DSH 执行分支 feature/m22-dsh-eval。若本地正有其他工作树或未提交工作，先保存并确认安全切换，必要时使用独立 worktree。固定 Codex 文件用只读 git show/独立 checkout，不擅自把整个 Codex 分支合并。GitHub 最新分支与本地可能已有更新，以下 SHA 只是交接时间的远端基线。
- 先汇报当前分支/SHA、工作区是否干净、已有本地 M23 目录/候选是否存在（只查存在性与技术元数据）、当前任务及阻塞。不要自动生成新剧本、启动评测、重跑实验或修改生产配置。收到作者明确任务后继续。

## 3. 已核实远端状态（交接时）

| 分支 | 固定 SHA | 状态 |
| --- | --- | --- |
| main | a388f13d5a6b9291a2a1d85542761146a0948dfb | M22-R4/M23 最新任务调度；本交接文件将在其后提交 |
| feature/m22-dsh-eval | 0583309f0713a7625f8274a453095d11b40a05e7 | R4 GLM 配置修正、M23 零费用就绪、作者手动执行交接 |
| feature/m22-codex-eval | e098f905263a04d9aa8f88c54e3a9babfe06f5c0 | M23 固定题包、原生 Skill mock、匿名评测工具 |
| feature/m22-router-codex | 6cf18c7551ac90780ff9acb9b52534e5b4fd94f2 | R3 生产 Model Router |
| feature/m21-codex-toolchain | b379fb7e07acc1bf68686071749b81969a1cd38e | 共用演出层、编译/校验、V2 Skill 研发 |
| feature/m21-storyboard-v2 | 290c2a34fa12d096b3b41b6d8bcdefd764312adc | SC001/SC002 技术验证 |
| feature/m20-r1 | 33370b3924b348cfb9857dfa4803f63fbaa354d8 | 旧分镜共同演出修复 |
| feature/m19-codex-writing | 6dc0b85414a7cc0a0f65ece1b8ab639a5da2d251 | M19 六份候选，保留匿名 |
| feature/m19-dsh-writing | 0125f9b1676b72a60f611ad7f3892ce3b032ca28 | M19 六份候选，保留匿名 |
| feature/s0-macos-core | 0feddb90eda3cd149d86b33578d531a56c8ce9f2 | S0 核心 |
| feature/s0-macos-content | 1dfc5c4bd911ad814044c368b32173d004a36212 | mygal-avg 固定 Skill 来源 |
| feature/s0-windows-assets | 14aa8323712fe05a1f85a019732906ca1831526b | W14 技术结项，实际交付 b97a92f6288f80281992277e08498f437c135e54 |

以上已见远端证据，不代表本机会话或模型已经准备就绪。禁止重做已完成工作。

## 4. 日常 DSH 生产 Model Router（已经安装）

宿主 DSH 0.2.2-rc.5；生产插件 mygal-desktop-model-router v0.3.0，工具 mygal_model_delegate。R3 在真实 Host 内存 Provider 测试及作者生产 Desktop 安装通过；112 项自动测试、11 个 Host smoke 标记。日常对话不受全局 llm/stream veto 影响。用户主动两次 DeepSeek→Kimi 实际成功（16:42、18:04），fallback=false、child route/response 记录存在；实际账单仍未知。旧会话可能没有插件工具，使用新 Session。

| 用途 | Provider ID | Model ID | 状态 |
| --- | --- | --- | --- |
| 日常父模型 | deepseek-official | deepseek-flash | 已用 |
| Kimi | kimi-custom | kimi-k3.1-pro | 实际委派成功 |
| GLM | glm-custom | glm-5.4 | R4 已修正 managed row 与 GUI allowlist 一致，实际调用未验证 |
| DeepSeek Pro | deepseek-official | deepseek-v4-pro | 目录存在，当前授权/实际使用另核实 |

GUI 授权在 Settings → Subagent（设置 → 子智能体设置），不是插件页。当前生产配置已记录 Kimi、GLM5.4 等授权；新 Session 才会写入策略。不要安装原版 delegate、R2 inspection 或 Team Router，不重建隔离 Web，不盲改生产 profile。R4 已修复 GLM5.3/5.4 不一致及 managed marker 误包 permission 行；未用请求验证运行时 HMR/GLM 账号。先核实最新状态。

R3 只有作者明确在消息首行写标记才开放一次委派，例如作者日常主动使用：
```text
@mygal-route kimi-custom kimi-k3.1-pro
请为一段虚构故事提出两个标题。
```
GLM 经账号确认后可用 glm-custom glm-5.4。该标记只是显式路由，不是完整创作 Skill 工作流；子 Agent 工具受限，只收到用户正文，不能假设自动读取工作区/完整历史/Skill。不得擅自发送其他模型请求。普通对话不加标记；单模型 M23 评测更不能加标记，须直接选择目标模型。

报告：feature/m22-dsh-eval:docs/macos/deepseek/M22_R3_production_installation.md、M22_R4_glm_route_acceptance.md。费用核验仍 partial：两次作者 Kimi+父模型估算约 $0.0164，不是账单；额外标题意图是否实际计费、R1 /models 请求、真实 Provider 账单/ID 未核实。Kimi 官方账单渠道 Moonshot/Kimi，GLM 为 Zhipu/BigModel。

## 5. 当前优先事项：M23 写作评测，不重做 Router

最新任务：main/docs/tasks/m22_r4_glm_route.md 和 m23_writing_evaluation.md。R4 配置技术完成，GLM 真实调用和费用未知，不为此重复开发 Router。Codex M23 交付 e098f905263a04d9aa8f88c54e3a9babfe06f5c0；其 docs/macos/M23_codex_eval_handoff.md、evaluations/m23/HANDOFF.md、locks/source.json、locks/fixture-outputs.json 为固定依据。DSH 已完成 mock pipeline（6 个 mock job、12/12 M23 单元测试、rc5 Skill smoke 2/2）；真实候选尚未有远端验收记录，不假设作者已经生成。

M23 目的：在同一固定写作 Skill 下比较模型实际中文 GAL 首稿，不评价模型平台营销。W01《未盖章的地图》日常关系推进；W02《花房清单》情感冲突/反转；每篇 650–850 汉字，一次生成，无审稿、修订、重抽、人工润色或其他模型参与。采用匿名 0–100 单一总分，可选备注；不做五项评分，评分锁定前不揭盲。

Skill 固定：
- MyGal mygal-avg，来源 1dfc5c4bd911ad814044c368b32173d004a36212，.agents/skills/mygal-avg/SKILL.md。
- Oh Story story-short-write，固定 545d022（完整 SHA 以 M23 source lock 为准），另有 story-review/story-deslop 但首轮不使用审稿/去 AI 味修订。native 与 read fallback 必须各组统一，不混合；真实 Skill injection 需两个 skill-invocation 事件或固定 read 证据，不能凭模型自述。
- 真实 DSH 评测使用独立新 Session、直接在模型选择器选目标模型、固定题目和 workspace，不通过 Router 让父模型包装首稿。

### 已准备作者手动首批（未视为已付费授权）
最新 DSH 提交 0583309f0713a7625f8274a453095d11b40a05e7，报告 docs/macos/deepseek/M23_manual_execution_handoff.md。旧 DSH 会话已经在仓库本地 .local/m23/manual/ 准备冻结工作区；不提交 Git。以下相对于 MyGal 根目录：

| 目录 | 模型 | 题 |
| --- | --- | --- |
| .local/m23/manual/D-W01 | deepseek-official/deepseek-flash | W01 |
| .local/m23/manual/K-W01 | kimi-custom/kimi-k3.1-pro | W01 |
| .local/m23/manual/D-W02 | deepseek-official/deepseek-flash | W02 |
| .local/m23/manual/K-W02 | kimi-custom/kimi-k3.1-pro | W02 |
| .local/m23/manual/G-W01、G-W02 | glm-custom/glm-5.4 | 暂不执行 |

先只检查这些目录和 task.md、冻结 hash 是否仍存在；不得覆盖已有本地文件、原始输出、评测账本或盲评映射。如果缺失，用固定 Codex 交接指令在独立目录复现并核验，不改变题目。

**此新工作区会话是项目执行/收集会话，不是四个样本会话。** 已获明确 M23 预算/执行调度后，或作者自行决定使用其日常账户进行手动试次时，每个样本另开独立新 Session、精确选择对应工作目录和模型，原样发送该目录 task.md 全文（首行 /mygal-avg /story-short-write），每个只发一次。不要加任何解释、审稿、写文件指令或 @mygal-route。真实执行须满足固定 M23 方案的 R0/成本门禁/单模型条件；作者自行手动使用不等于 Agent 自动付费授权，不绕过 runner 账本或伪造 R0，无法证明的样本明确标限制或排除。作者完成后在管理会话告诉你哪些样本完成/失败；在获得许可的本机日志中只收集评测指定 Session 的原始首稿和必要技术证据，不扫描无关私密聊天。通过固定工具导入并匿名，不要把模型名和真实映射展示给作者。作者评分前不要分析哪个模型更优。

### 成本边界（优先于旧交接中建议数字）
- M22-R 专项 USD5 仅限 Model Router 合成跨模型试验，实际门禁仍未证；不得挪到 M23。
- M23 新增自动评测预算仍为 0 USD，远端就绪报告称作者“批准继续”但无明确金额。旧手动交接提出四稿估算 $0.2425，加 25% 预留约 $0.3031，建议 ≤$0.35。**这是建议估算，不是已获批预算或已证明的硬上限**。输入 32768/输出4096是拟定 caps，需实证可强制；标题/工具/缓存/推理/重试等实际计费路径需列入。GLM 费率与账号能力未知，不加入首批。DeepSeek Pro 不凑数。
- 不自动发真实模型评测请求，不偷用赠送余额、不自动充值或升级。核实授权/费率/币种、实际硬上限、全部收费路径、已结算+未决+预留及账单；账单未知不能写 0。缺项保留 blocked，做独立准备。日常作者自主使用与正式评测记录分开。
- 若作者希望开始 M23，请优先把已准备工作区、具体步骤、拟定额度及尚未证明的成本门禁报告给作者/ChatGPT，按最新 GitHub 调度；不要要求重新提供已配置 API key。

## 6. 既有成果与后续项目路线

- M19：12 份旧匿名创作样本已交付，仍保留原映射和盲评，不把正文或映射作为 M23 输入，不提前揭盲。
- M20：原三版分镜画面严重问题（重叠、表情、移动），R1 共用演出层修复。旧版盲评暂停；不能因 Lint 通过宣称演出成功。
- M21：Codex 固定编译器/校验器及 V2 创作、审查 Skill 已交；DSH V2 SC001 7 shots/68 events/47 lines，两路线及存读档/回滚技术通过；SC002 11 shots/52 events/35 lines，技术验证通过但存读档证据不全。原生分镜 Skill load 当时失败，显式 read fallback。作者视觉审美、音频及旧 R1-C 对照仍有欠账；不要当正式视觉验收完全通过。报告：feature/m21-storyboard-v2:docs/macos/deepseek/M21_storyboard_v2_acceptance.md。
- Windows W14：4 张固定测试角色（neutral/smile/angry/另一姿态），500×760 RGBA；表情 mask 外 RGB 变化0%、alpha0、锚点0；姿态底部0、中心-0.5px，Ren'Py 单场景返回基准逐像素一致。完整 Pose Studio 未通过，静态参考姿态 partial；彩色素材/实机截图仅 Windows 本地；作者审美待正式开发。技术结项，不重跑、不安排新通用实验。
- S0 双平台核心技术通过，未批准公开发行。正式资产另根据实际角色和剧本确定；非商业不意味着允许把权重、受限素材或内部包公开。
- 后续计划：M23 真实写作选型 → M24 同稿同素材的分镜比较（锁定 M21 V2 和实机验证）→ M25 单模型/多模型创作审稿分镜流水线对照 → 正式剧本与资产生产。M24/M25 等独立任务和预算，不提前批量跑。

## 7. 提交与隐私规则

- 只提交自己的执行分支及本次任务最小必要改动；不合并 main，不覆盖 Codex/Windows/M19/M21。保留旧实验与失败证据。
- GitHub 为公共仓库，禁止上传密钥、token、完整环境/Provider 配置、真实私聊、正式企划/未批准作品、真实盲评映射、未批准彩图/权重/包。真实 Session/response ID 在新公开证据中只保留必要脱敏引用。
- 本机受限目录与 gitignore 保存私有原稿/账本/映射，作者阅读包只有匿名正文与总分表。提交前审查 diff 与敏感数据。每次交付给出 SHA、报告链接、实际测试/调用、费用与限制、需要作者操作的具体步骤；没有证据就写未验证。
- 不自行安装/研究/测试 Team Router，不调用 dsh-subagent-codex，不假定 DSH 有 GUI 自动化能力。需要作者操作时集中一次交接，给真实入口和步骤，不重复请示已给的权限。

## 8. 新会话首次回复的要求

先读取最新 main 任务入口和本文件，检查远端及本机状态。用中文简要报告：1）当前分支和工作区；2）R3/R4 当前实际状态；3）M23 冻结工作区是否存在、是否已有作者完成的样本（仅经授权检查）；4）当前费用/执行门禁；5）下一步可做事项。此阶段只做核查与准备，不自动开始评测或改生产设置。后续由作者/ChatGPT 指定任务后执行。
