# M22-R2-C · Model Router 真实 DSH 插件封装与最小实测门禁（macOS Codex）

2026-12-05 · P0 · 本轮目标是让已有严格路由能够在 DSH 真实 Host 中被安装、识别和安全调用，不开发通用调度平台。

## 1. 固定输入、分工与边界

- 管理任务从 main 读取；执行继续 feature/m22-router-codex，基线 4ff4bc052cd7aff143fd77cade0b46c27df5770b。先 fetch、核对 HEAD 和工作区，保全其他工作。
- 阅读该基线 docs/macos/M22_R1_strict_router_acceptance.md、evaluations/m22/router-strict/HANDOFF.md、acceptance-contract.json、evidence/host-static.json；复用 R1 已有 48 项严格测试与 23 项原版回归，不重写路由/账本。
- DSH 预检固定 075c335607b9951bbbc865ee88a2b27d33ea5c37，docs/macos/deepseek/M22_R1_host_preflight.md 与 router-host-preflight/。本机 DSH 0.2.2-rc.5；原版上游 v0.4.0 固定 f97a824f8ad4c5d507762a6a46874cb32a5778a8。
- 首次实验只考虑父 deepseek-official/deepseek-flash → 子 kimi-custom/kimi-k3.1-pro；glm-custom/glm-5.3 仅保留配置能力，不扩展本轮真实实验。以上是本机已记录配置而非服务端可用性证明。
- 不研究/安装/测试 Team Router，不运行含该插件的历史探针，不调用 dsh-subagent-codex，不读 API Key，不发送真实模型请求；专项费用 USD 0.00。不得安装到作者正在使用的生产 profile，不擅自操作 GUI，不修改游戏或其他分支，不合并 main。
- Codex 负责工程封装及安全边界，DSH 负责隔离 Host 真实安装、GUI 用户交接、账号费率与实机证据。不要两端并行修改同一插件。

## 2. A：真实 Host 接口与可安装包（最高优先级）

1. 用 R1 已锁定的本机打包源码及可复现静态探针核实 Host-only 插件格式、package.json、cordis.patch.yml、tools 注册、services 依赖、Session 授权入口、spawn 生命周期。仅使用该版本真实存在的接口，记录文件、版本、行号、哈希。不要复制内部私有用户数据。
2. 将 R1 严格适配封装为一个可由官方 DSH plugin add file:<目录> 加载的独立本地插件包，保留上游 MIT 许可/来源/修改记录。包使用独立名称；与原版不得同时注册同名 delegate；如必须沿用同名工具则在隔离 profile 明确互斥。禁止假装 R1 离线模块已能安装。
3. 修复原版 startActivation 的嵌套 request 形状与 rc.5 打包服务扁平 spec 可能不一致的问题。依据真实接口检查 parent、cwd、prompt、agentOptions、signal、delivery、result、dispose。补真实形状 contract test；未知字段不能凭猜测。
4. 解决 R1 中可信 live Session policy handle 未接入的问题。核对 live Agent/Session、父路由、显式允许的精确子路由，授权变更须重新核对。优先受支持的公开服务；如只有内部 projection 且无法安全接入，则给可定位阻塞，不绕过授权、不伪造 allowlist。
5. 保留 R1 offline-only API 与测试语义，新 Host 入口独立并默认禁止真实计费。禁止简单删掉 offline() 限制。严格拒绝未知 ID、重复冲突、空配置和 fallback；默认不触发派单。安全目录限于合成实验，无真实文件/正式企划、无生产工具权限。
6. 输出可验证的真实 package/bundle、安装指令、最小脱敏配置、禁用/卸载指令、兼容性和已知限制。可在零网络/零模型的隔离 Mock 中检查组合及工具注册；只有真实 Host 证据才称 Host 加载通过。若能安全以本地无凭据 mock Host 验证可执行，记录实际运行；禁止启动可能自动推理的用户 profile。

## 3. B：最小付费试次的全链路门禁

不要将复杂通用预算系统作为本项目目的；但绝不绕过 USD 5.00 硬上限。优先复用 R1 的 SQLite 原子预留、指纹、未决与幂等对账，核实 DSH 真实 llm/stream 中间件或其他受支持拦截点。

- 明确父模型首次请求早于 delegate，父子工具循环、重试与可能的旁路都须在发送前受同一总额门禁。仅在 delegate 入口检查不能保护父模型首次费用。
- 设计最小实验路径：固定短合成任务，限定一条父→Kimi 委派、禁并发/递归/额外 reviewer/自动重抽/自动重试；父子所有请求合计上界必须可验证。使用官方真实费率、币种与保守换算、强制 input/output/reasoning/cache 和最大请求数 caps。maxTokens/maxDepth 或提示词不得当作独立硬证明。
- 尽可能利用 Provider/网关已存在且可核实的硬额度、请求限制和回执。若必须使用真实中间件，证明其覆盖全部计费入口并且不存在未登记绕过；先用合成 HTTP/Mock provider 证明，不读取凭据、不发真实请求。若真实限额或接口不可验证，明确 blocked，不扩大为多周平台建设。
- 真实费率与账号限额由 DSH 核实，Codex 只写验证契约和拒绝条件，不编造价格；未知或未授权、账单未决、请求身份不清均 fail closed。全部结算+未决+新请求保守上界 ≤ USD 5.00；已存在未知元数据请求是否收费也要保守处理，未核清不得假设剩余额度。
- 保留 configured route、实际 Host child route、Provider 返回 model、request ID、usage/账单的独立证据。若 Provider 身份/回执不提供，标 unknown，不判真正跨模型成功。

## 4. C：测试、交付与止损

- 复跑 R1 48 项与原版 23 项，新增封装注册、真实接口形状、授权缺失拒绝、错误路由零 spawn、同名冲突、默认无调用、插件禁用/回滚、预算缺证拒绝、父模型首次调用/后续循环/子调用拦截、旁路与异常、重启未决对账测试。记录实际 Mock 边界，不宣称已真实 Host 成功。
- 最少交付 evaluations/m22/router-strict/host-plugin/（或在 HANDOFF 指定合理包路径，包含 package.json、bundle、源码、模板、许可、可复现脚本）、docs/macos/M22_R2_host_plugin_acceptance.md、evaluations/m22/router-strict/R2_HANDOFF.md、evidence/r2/（机器可读摘要、日志与 hash）。
- R2_HANDOFF 必须给 DSH 可直接复制的固定检出、官方安装/配置/启动隔离 Web/验证注册/回滚命令，并说明如何在无推理情况下准备用户 GUI 授权。若只能部分实现，把最小可安装包及缺项如实交付。
- 先完成 A，B 只做一次有界的工程验证；发现真实宿主不可用接口、官方 cap 或全部调用路径无法覆盖时停止该部分并报告，不自行更换宿主/升级 DSH/引入大型平台。即使 A 成功、B blocked，仍向 DSH 交付零请求验证包。
- 完成后仅提交/推送 feature/m22-router-codex，报告固定 SHA、测试通过/失败数、安装包路径、Host 加载证明范围、付费阻塞与 DSH 接手步骤。ChatGPT 审阅前不允许任何真实付费调用。
