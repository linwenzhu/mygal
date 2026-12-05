# M22-R2-D · macOS DSH 实际插件安装、GUI 授权交接和首次 Kimi 试次准备

2026-12-05 · P0 · 先安装并准备好隔离环境，再让作者手动授权；现在不要求作者自行安装插件。

## 1. 输入与约束

- 执行分支 feature/m22-dsh-eval，基线 075c335607b9951bbbc865ee88a2b27d33ea5c37；先 fetch 检查新提交，不 reset/rebase/覆盖既有实验。最新管理任务从 main 自取，不合并 main。
- R1 预检报告 docs/macos/deepseek/M22_R1_host_preflight.md。已有 m22-router-test 隔离 profile，但原版插件已卸载、测试 Web 已停止；生产 Desktop profile 未变。
- Codex R1 基线 4ff4bc052cd7aff143fd77cade0b46c27df5770b：48 项严格测试、23 项原版回归，严格模块尚未挂载真实 Host。R2 固定插件交付由 ChatGPT 审阅并下发 SHA 后接入；不得直接使用 R1 离线模块或原版替代。
- 仅 Model Router；不安装/测试/研究 Team Router，不调用 Codex 子 agent，不索取/读出/记录 API Key，不上传完整配置或私人数据。当前专项模型推理请求上限 0，已批准 USD 5.00 仅适用于后续明确放行的合成跨模型实验；不是本轮随意消费权限。

## 2. A：立即并行准备（不必等待 Codex）

1. 核查隔离 profile、Host 版本、测试 Web 启动/停止方式、官方插件安装命令、可安全访问 GUI 的本地地址、登录方式、非敏感快照与回滚步骤。复用 m22-router-test；禁止将原版插件重新装到生产环境。
2. 从作者本机现有非敏感目录确认 deepseek-official/deepseek-flash、kimi-custom/kimi-k3.1-pro，glm-custom/glm-5.3 只作可选登记。R1 已有配置记录，不重复探测模型 API，不将显示名称当真实模型 ID。确认隔离 profile 能按正常安全方式使用已配置账户，不复制 key；如隔离无法使用凭据，说明阻塞。
3. 获取父 DeepSeek 与子 Kimi 官方当前费率、币种、缓存/推理计费、真实硬限额、最大请求数及账单/回执位置。通过官方网页/账号已有安全界面核实，不发模型请求或凭估算充数；GLM 不阻塞 Kimi 首试。R1 有一次非推理 /models 请求，是否计费未知，先查证并计入未决，不能以历史账本 0 当实收余额。无需用户重新批准原 5 美元；若缺信息而必须用户确认，集中列出准确入口和字段，不索要 key。
4. 形成零费用准备清单、父子调用链最坏成本表，未知处明确 blocked。等待 R2 期间完成此部分并提交，不反复启动/卸载旧插件。

## 3. B：收到 ChatGPT 审阅后的 R2 固定 SHA 才安装

- 从 GitHub 固定检出 Codex R2 交付，阅读 R2_HANDOFF，核验源码包/哈希/版本与适用 Host。使用官方 CLI 在 m22-router-test 安装严格适配；不要同时安装原版与严格插件。保留生产 profile 快照，不升级全局环境。
- 根据真实 Provider/model 配置精确路由，核对 bundle、启动日志、真实工具注册表或管理 UI、可信 Session 授权入口及回滚。若启动可能自动触发推理，先关闭该行为；不能保证零模型调用则停在安全位置。不得通过发送聊天 prompt 验证注册。
- 若 R2 仅可安装但安全门禁仍 blocked，允许零模型验证，不得真实委派。错误模型 ID 负例只用 Mock 或真正可证明 pre-spawn 的无推理入口，不试原版 fallback。
- 验证实际加载、delegate 注册、安装配置是否正确，不能以 dump-config/网页启动成功直接当工具注册成功。真实 runtime 证据拿不到则标 partial。

## 4. C：作者 GUI 授权交接（关键）

在已实际安装插件、测试 Web 就绪、确认作者操作不会自动推理之后，再请求作者手动授权。不要现在让作者猜路径、自己装插件或去生产 Desktop 改设置。

给作者一条简洁交接消息，包含：
1. 已就绪的本地测试 Web URL（仅向作者当前私有对话提供，GitHub 只写 localhost/端口或脱敏说明）；若需要登录，使用官方安全入口，不在聊天/GitHub 发送 token。
2. 明确正在使用 m22-router-test，不是日常 Desktop profile。
3. 实际版本 UI 确认的菜单路径，预期 Plugins → Subagent → Model selection（具体 Settings 层级以真实 UI 为准）；若菜单不同，提供实际截图/文字指引。
4. 只勾选首次实验需要的 Kimi 精确路由，若 UI 机制要求父 DeepSeek 同时勾选才操作；GLM 不必先开。保存，不发送 prompt，不触发模型调用；仅在能证明不会自动推理时创建新 Session。
5. 告诉作者如何回复“授权完成”及出现异常如何退出。若无法安全保持测试 Web 就绪，提供可由 DSH 重启的明确步骤，不宣称网页仍在运行。

**在作者操作前，暂时保留已经准备好的隔离测试环境，不要像 R1 那样提前卸载导致作者无法操作。** 禁止保持任何未获批准的自动推理；若安全原因需停止 Web，记录并在作者准备时恢复。作者授权后检查实际 allowlist、Session policy 和 delegate 可见性；不能检查则记录缺证。授权只代表可选模型，不等于真实调用或费用批准。作者操作后如不进入后续试验，按 HANDOFF 回滚隔离环境并核对生产 profile。

## 5. D：首次真实试次仅准备，不自行执行

首试目标固定 DeepSeek Flash → Kimi K3.1 Pro，单条短合成委派，不用正式剧本、不并发、不自动重试、不自动 reviewer、不质量重抽。准备明确的请求步骤、父/子/循环/重试最大次数、全部计费路径硬上限、Provider 请求身份与账单关联方案、停止/回滚方案。

须同时满足：R2 固定包真实 Host 挂载、用户精确授权、严格路由 pre-spawn 门禁、父子全链费用可强制限制、官方费率及实际账号余额/限额可证、结算+未决+本次最坏上界 ≤ USD 5.00、ChatGPT 发布明确试次调度。任一缺项停止；不扩大为 GLM 或额外实验。当前任务不发任何真实推理请求。

## 6. 交付

- docs/macos/deepseek/M22_R2_host_installation.md，evaluations/m22/evidence/router-r2-host/：真实安装版本/哈希、启动/工具注册/授权/回滚证据、脱敏费率与最坏成本表、验收矩阵、机器摘要。未核实计费单列未知；记录专项模型请求 0。
- 在作者需要操作时提交阶段性报告并直接给作者具体私有 GUI 交接；不能提前回滚就绪环境。作者完成后再补提交。无 GUI 或权限仍 blocked 时明确下一步，不伪造授权。
- 只 push feature/m22-dsh-eval，汇报固定 SHA、报告链接、当前环境状态、是否需要作者手动操作与具体入口、是否仍阻塞付费。保持生产配置不变；未批准私有素材/配置/密钥不得进入公共 GitHub。
