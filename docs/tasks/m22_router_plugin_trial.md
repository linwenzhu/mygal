# M22-R · DSH 多模型混用插件实机试验（2026-12-05）

## 0. 目的与当前证据
作者已成功配置至少一个第三方模型 API，并明确要求测试两个插件。本专项只验证 DSH 的跨模型委派/任务路由，不等于模型质量排名，也不替代 M22 的单模型同题实验。

当前 macOS DSH 最后实测版本为 0.2.2-rc.5（M22-D 提交 2591f15725bdd59f0e1d8f1f4462f5a06eb4585b）；测试前再次只读取版本及非敏感 provider/model metadata。禁止读取、打印、复制 API Key。

固定上游：
- dsh-model-router v0.4.0，commit f97a824f8ad4c5d507762a6a46874cb32a5778a8，MIT：https://github.com/yunxiao11xie/dsh-model-router
- dsh-team-router v2.2.2，commit 0c480ee05ad7c1f37b2b5ee77cc95c7d6e650c4b，MIT：https://github.com/MorseWayne/dsh-team-router

M22-D 已对两份固定源码做过纯模块/mock 探针：delegate 显式路由、未知 ID 回退、未授权拒绝、串行非并发安全；team-router 被动默认、显式 target、未授权拒绝。证据 evaluations/m22/evidence/router-probe.json。host_loaded=false，network_requests=0；这些不是实机插件安装/模型委派通过证据。

## 1. 兼容性结论

### 1.1 dsh-model-router：先实机安装验证
上游 package.json version=0.4.0，声明 engines.dsh >=0.2.2-rc.1，Host-only dsh.bundle，README 要求 DSH Web UI。当前 0.2.2-rc.5 落在声明版本范围内，但上游 Marketplace 的 L5 实际验证只在 0.2.2-rc.1，故 rc.5 仍需本机实测。

README 模型选择策略：Plugins → Subagent → Model selection 启用并勾选确切的 (provider, model) 路由，然后新建 Session；没有策略时只能走父会话当前模型。delegate 启动新上下文子 Agent，串行执行，一次一个；不是并行团队。

默认目录的 Kimi provider=moonshot、GLM provider=zai-coding-cn，而本机自定义 provider 可能是其他 ID。不得照搬默认 provider：必须从 DSH 模型 UI/脱敏的运行时目录读取确切 provider ID 及 model ID，在插件配置 models 中按 ID 覆盖/新增；profile.id 同时用作目标 model ID，provider 必须与 DSH 注册 ID 逐字匹配。配置示意（必须替换为本机真实值）：
- id: kimi-k3.1-pro
  provider: 本机 DSH 中 Kimi 的实际 Provider ID
  strengths: [long-context, chinese-writing, creative-writing]
  cost: unknown
- id: glm-5.4
  provider: 本机 DSH 中 GLM 的实际 Provider ID
  strengths: [chinese-writing, review, reasoning]
  cost: unknown

不得因为 API 能直连就认定 subagent 路线已授权/可用。未知 catalog id 会回退 defaultModel 并返回 fallback=true；正式测试必须检查 result.model、route、fallback，fallback=true 或返回路由不符都判失败，不能把默认模型输出记到目标模型名下。

### 1.2 dsh-team-router：当前宿主禁止实机安装
上游 package.json 当前 2.2.2 将 engines.dsh 固定为 0.2.3-alpha.3，且多个 @deepseek-ai/dsh-* peerDependencies 精确固定同一 alpha.3；README 同样声明 DSH 0.2.3-alpha.3、Node >=24。当前本机 0.2.2-rc.5 不满足。

即使插件市场或聚合网页有其他兼容说法，也以固定上游 commit 的 package.json 和实际宿主为准。禁止 --force、修改 manifest/peer 版本、覆盖版本检查、把插件源码手动塞入当前 host 或升级覆盖作者现有 DSH。

Codex 另行核实能否通过官方支持的方式在完全独立目录/独立 DSH_HOME/独立版本中安装 DSH 0.2.3-alpha.3。只有确实可独立安装、启动、回滚，且不会影响现有桌面版/项目 profile 时，才给出实验方案。无法安全隔离则保留源码/纯模块测试，等待上游发布支持 0.2.2-rc.5 或用户明确批准的独立环境；不把 mock 通过说成插件实机通过。

## 2. 分工

### Codex（独立静态审查/隔离环境研究）
- 独立分支 feature/m22-router-codex，固定上述两个 commit，复核实际 package manifest、依赖、宿主 API 接触、授权/审批、数据传递、fallback、失败/重复派单、取消和会话隔离；不把 README 功能宣称当事实。
- 复核 dsh-model-router 对自定义 provider ID 的配置覆盖是否可用；为 Kimi/GLM exact routes 设计负例（provider 不匹配、model ID 拼错、未知 model 触发默认 fallback、session allowlist 缺失）。
- 为 team-router 评估独立安装 DSH 0.2.3-alpha.3 的官方安装途径、Node 版本、单独 DSH_HOME、配置/凭据隔离和回滚；不得在用户现有桌面 DSH 上升级或实际写配置。没有官方可靠隔离办法则明确阻塞。
- 交付 docs/macos/M22_router_codex_review.md 及复现证据。不要抢占 M21-C 已有核心任务；仅独立 worktree 并行。不执行真实模型调用、不读取本机 key、不安装生产插件、不调用 dsh-subagent-codex。

### macOS DSH（实机安装/功能试验）
- 当前 M22-D 分支 feature/m22-dsh-eval 先自动获取 main 最新任务书和 Codex 固定审查 commit，不要求作者手动传文件。再次核实 DSH 版本、当前 profile、可用 Web UI、已配置模型 provider ID/model ID、session 授权状态；只记录非敏感 metadata。若用户配置的 Kimi/GLM 实际 ID 与预期不同，以 UI 为准，未配置模型不凑数。
- 先备份/复制非敏感插件配置和现有 profile 元数据；用新建隔离测试 profile（如果宿主支持）安装 dsh-model-router，若不支持则在确认备份和可回滚步骤后，使用当前 profile 安装但只新增插件、不改现有默认路由/全局设置。优先用 DSH 官方插件 UI/实际 help 确认的命令；不猜 profile 参数。固定安装上游 commit，记录 plugin version、host version、profile、manifest 与日志。
- 打开 Plugins → Subagent → Model selection，启用并勾选确切 provider/model 路由，再新建会话（策略只对新 Session 生效）。先做零模型调用检查：工具出现、设置保存、session policy 存在、provider 挂载检查、错误路线拒绝、unknown ID fallback 可由 mock 验证。禁止以目录显示当成派单通过。
- 真实跨模型请求有费用。当前 M22 默认新增付费预算 0；作者“测试插件”的请求授权可用于安装/配置/dry-run，但在任务书给出 provider 费率、一次最小请求预计成本、请求上限、总上限，并取得作者明确预算金额前，不发任何消耗 API 余额的 delegate。获批后先每个已配置子模型一条短的合成任务（不涉及正式剧情/未公开企划），由已选 DeepSeek 父模型委派到 Kimi/GLM；单次串行、限制输入/输出，记录 parent route、child 实际 route、result.model、fallback、child ID、stopReason、usage/成本、耗时及完成结果。每条任务独立、上下文完整。只测实际配置成功的模型。不能并发运行，不做大批量写作。
- 负例：未授权 route 应拒绝且不启动 child；未配置 provider 拒绝；unknown catalog ID fallback=true 且显式记录；child 失败/超时/取消不自动重复派单；route result 与真实 provider/model 一致；主模型/会话状态不被插件改变。可用 mock 覆盖的零费用先测。
- 如 dsh-model-router 通过，保留插件但默认关闭自动生产；输出模型路由设置/角色配置建议，不更改 M22 单模型基准实验（基准试验关闭 delegate，保证单模型）。若插件不通过，卸载隔离 profile 并保留证据。
- dsh-team-router 只有在 Codex 证明可用独立 host 方案且作者确认启动该 sandbox 后才安装。按插件默认 passive 先检查设置界面；随后用测试 profile 逐项验证固定规则与专长优先/协调模式，先不配置 API 裁判、不启用 smart candidate pool、不开启严格拒单。确认原生 subagent 工具链、Team Lead 与 spawn 执行器、实时会话授权和取消；每次只派一条合成任务。配置裁判会增加额外 API 调用，未另行获批不得启用。无法独立 host 则只记录兼容阻塞。
- 所有任务保持非阻塞：某插件不兼容不影响另一插件测试及 M21/M22 其他任务。遇到宿主/API 错误记录最小复现，不改上游，不覆盖 M21 核心。

## 3. 验收与报告
插件测试分层记录：
A 静态源码审查；B mock 纯模块探针；C 本机安装/设置保存；D 真实模型跨模型派单；E 多任务流程稳定性。每级不可越级。分别写版本、host、profile、provider/model、策略 allowlist、插件设置、任务、请求/返回路由、fallback、费用、证据、问题。

dsh-model-router：C 通过后才有资格做 D；D 至少 Kimi 一条成功、DeepSeek 父 Agent 明确委派、真实 route 正确、fallback=false，且未授权/provider 不存在/unknown fallback 负例正确，才算基础实机通过。若 GLM 已配置且预算覆盖则加测一条；否则列未测试。D 之后可做 2–3 个小型串行子任务验证新上下文与等待行为，不测并行。

dsh-team-router：需在兼容 host 上完成 C、D；至少固定规则一个类别、专长优先一次、Team Lead 协调一次（如环境支持），无授权不得派单、失败不重放、可取消。否则报告“静态/mock 通过，host 实机未通过/未测”。

最终报告 docs/macos/deepseek/M22_router_plugin_trial.md，包含可回滚安装/卸载、截图/日志、实际版本、provider 映射（不含 secret）、真实测试次数/费用、失败情况、适合 MyGal 的实际生产方式、是否保留/移除插件。只在作者确认后再考虑正式启用。分支 feature/m22-dsh-eval，不合并 main，不上传任何密钥、正式企划、未批准素材或私人配置。


## 4.1 · 作者预算审批（2026-12-05）

<badge>已批准</badge> 作者于 2026-12-05 在当前对话明确批准本轮 **M22-R 跨模型插件实测总预算上限 USD 5.00**。此审批只覆盖本任务规定的 dsh-model-router / dsh-team-router 插件测试所必需的真实跨模型 API 请求，两个插件、所有参与模型、R0式最小探测、基础委派、必要重试与费用合计共用一个 5 美元总上限；不是每模型/每插件各 5 美元。

- 允许在本任务预算门禁满足后进行真实跨模型调用；在 USD 5.00 总上限内不必为每次小额请求再次询问作者。
- 发出任何付费请求前，仍必须核实本次实际 provider/model ID、官方有效费率与计费口径、输入/输出/推理 token 上限、单次最坏成本及剩余预算；先预留再请求。API ID、费率、请求上限或费用状态未知时停止，不得猜测或按零成本处理。
- 全部试次串行。每次只允许一个已批准的合成测试请求；禁止并发、自动重试、因质量不满意而重抽、自动升级模型或自动追加 reviewer。只有明确瞬态错误且请求状态与费用已核实、仍有预算预留时，最多重试一次。
- 账本以 USD 记账，实际费用按 provider usage/账单核对；同时维护已结算金额、未决金额、下一请求最坏成本预留。只有满足「已结算 + 未决预留 + 本次最坏成本 <= 5.00 USD」才可发请求。达到或可能超过 5.00 USD、provider 账单/usage 不可核实、请求状态不明或发生意外扣费时，立即停止所有 M22-R 付费调用并保留状态，不可用另一模型/插件绕过。
- 不允许充值、自动续费、消费超过本上限的余额或转用其他预算。若官方平台无法限制单次/总消费，必须以保守的 token/调用上限证明最坏成本仍在剩余预算内，否则不发请求。
- 本审批不覆盖 M22 单模型评测 R0/R1/R2/R3、正式剧本/分镜生产、其他插件、正式企划数据或其他项目；这些仍遵循各自审批门禁。仅使用本任务批准的合成测试材料。

**审批状态：** USD 5.00 已批准；已用 USD 0.00（本审批登记时）；已结算费用、未决请求、剩余预算须由 DSH 根据真实 provider 回执持续更新。这里的 USD 0.00 是本任务账本初始已用额，不表示任何模型调用免费。
