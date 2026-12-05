# M22-R1 Model Router 严格适配验收

2026-12-05 · **离线验收通过，真实付费阻断。** 严格适配 48 项通过，固定原版基线 23 项通过。专项真实模型请求 0，实际 API 费用 USD 0.00。已用 macOS arm64 上 DSH `0.2.2-rc.5` 的打包源码核对接口。阶段 C 的实际插件加载、会话授权和回滚由 macOS DSH 另行留证。

- 管理任务书固定于 `83165278d0ced9f5ccf9b4ccb5e9fc804e90aa32`。本分支基线 `46b6d782bb07fa4c4b80aa327f8479baf0395368`。复用 M22-C `2e014bf9137d1f4b164fdf6c33522484790e2d13` 的独立 SQLite 账本、原子预留和整数金额做法。固定原版及适配文件哈希见版本锁。[版本锁](../../evaluations/m22/router-strict/evidence/source-lock.json)
- 上游 `dsh-model-router` v0.4.0 固定 `f97a824f8ad4c5d507762a6a46874cb32a5778a8`。独立适配保留原版的配置、会话授权、启动、结果流程，替换路由选择和启动参数并加入账本。原版源码、插件注册和既有实验交付保持原样。[固定上游源码与 MIT 许可](https://github.com/yunxiao11xie/dsh-model-router/tree/f97a824f8ad4c5d507762a6a46874cb32a5778a8)

## 宿主接口依据

| 路径 | 本机打包源码证据 | 适配或限制 |
| --- | --- | --- |
| LLM 目录 | `dsh-llm/lib/index.js` 2014、2192 行，`listProviders()` 与 `listModels(provider)` 返回精确目录。后者调用 adapter 的目录方法。 | 同时核对父子两对 ID。离线目录为合成数据。真实目录只证明目录发布，且其查询是否联网取决于 adapter。 |
| 会话授权 | `dsh-tool-subagent/lib/index.js` 125、147、346、436 行，内置工具注册 projection 后从实际 `parent.session` 读显式路由。 | 适配要求调用方提供可信 projection handle，核对 live Agent、Session 和当前父路由。打包插件没有导出该内部 handle。外部插件如何通过支持的接口取得等价当前策略，仍待 Host 证明。 |
| 子任务启动 | 内置工具 468 行把 `parent`、`cwd`、`prompt`、`agentOptions` 等展开到 `startActivation(spec)`。运行时 3018–3027 行读取 `spec.parent.id` 并检查 live Agent。 | 适配使用扁平参数和本地 `spawn`。固定上游 379–390 行传嵌套 `request`，与打包服务的直接调用形状不一致。旧 Mock 接受嵌套参数的结果不能用于判断真实挂载兼容性。 |
| 生命周期 | 打包的 `SubagentActivationSpec`、`SubagentActivation` 与结果类型提供 `signal`、`childId`、`result`、`dispose()` 和结果诊断。 | 主错误和清理错误分别留证，等待正常清理，处理逾时后收到的 activation。子 Agent 目录快照和 activation 的输出都无法证实实收模型、usage 或费用。 |
| 第一次调用及工具循环 | `dsh-agent-loop/lib/index.js` 780、890、942、974 行依次可见 agent step、流式模型请求、请求错误处理以及工具执行。LLM 包 2508 行有 `llm/stream` waterfall。 | 父模型可在 `delegate` 前调用，之后还可能续跑或重试。适配工具边界无法覆盖这些调用。已确认有中间件接口，尚未证明已在所有路径强制接入。 |

行号和 SHA-256 由脚本从 App ASAR 中指定代码文件重现。源码检查未启动 DSH。 [本机静态证据](../../evaluations/m22/router-strict/evidence/host-static.json) · [上游启动调用](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L379-L390)

## MR-01 至 MR-06 验收

| 问题 | 离线验收结果 | 真实 Host 状态 |
| --- | --- | --- |
| MR-01 未知路由回退 | 必须提供显式、区分大小写的二元组。拒绝未知、大小写错、空值、重复和别名。目录或授权失败时零 spawn。结果出现 fallback 则保留费用预留。 | 未挂载严格适配。原版错误 ID 负例禁止从真实会话触发。 |
| MR-02 配置身份冒充执行身份 | 单列 requested、selected、Host child route、fallback、child ID、stopReason、诊断、错误。模拟账单单列实收路由和 token，缺失时维持 `unknown`。 | Provider/Gateway 返回的请求 ID、身份、usage 和账单尚未验证。 |
| MR-03 会话授权 | 同时核验 live Agent、live Session、当前父路由及显式 allowlist。在目录查询结束和启动前复核。 | 严格适配所需的可信 policy handle 尚未接入。 |
| MR-04 目录检查 | 父子两对均核对唯一 Provider 及其完整 model ID。无服务、缺模型、目录重复或跨 Provider 混用均拒绝。路径限于物理试验目录，拒绝越界及符号链接。 | DSH 阶段 C 应从无模型请求的管理界面留证。真实目录可达性及提供商权限未证明。 |
| MR-05 异常及取消清理 | 合成测试验证取消信号、启动拒绝、子结果拒绝、超时、迟到 activation、清理失败和主错误保留。异常后继续预留。 | 本地超时、取消与 cleanup 不能证明 Provider 停止或未收款。 |
| MR-06 串行、去重与账本 | SQLite `BEGIN IMMEDIATE` 原子检验父子总预留，覆盖两连接竞争、重启恢复、意图/会话/请求去重、幂等回执、一次显式重试、USD 5.00 边界和超额冻结。 | 守卫覆盖离线适配与单个共享账本文件。真实父请求、子循环、工具后续、SDK/Provider 重试及旁路尚无完整证据。 |

## 真实付费放行条件

- 必须在**每次可能计费的分派之前**证明父会话首轮、父子后续工具循环、重试和所有其他入口同用一个不可绕过的账本。需核实网关或 Provider 可强制的请求数、输入、输出、推理、缓存硬上限。Agent `maxTokens` 和 `maxDepth` 只能作为启动设置，无法证明费用上限。
- 必须保存所批准模型的官方费率、适用币种及保守换算，按原父子会话和 Provider 请求 ID 对账。请求未知须继续冻结预留。目录元数据、路由配置和提示词无法作为实收凭据。
- 当前程序在入口拒绝付费模式。阶段 C 可独立核实原版加载与回滚。阶段 D/E 须待上述真实证据及管理调度齐备。

[复现、安装边界与回滚](../../evaluations/m22/router-strict/HANDOFF.md) · [机器验收契约](../../evaluations/m22/router-strict/acceptance-contract.json) · [测试与费用摘要](../../evaluations/m22/router-strict/evidence/summary.json)
