# M22-R2 Model Router Host 插件验收

2026-12-05 · **DSH rc.5 独立插件安装、注册与回滚通过。真实付费阻断。** 18 项 R2 单元测试、48 项 R1 严格回归、23 项固定原版回归全部通过。实际 Host smoke 的 7 个验收标记全部通过。本轮实发模型请求与 Provider 元数据请求均为 0，专项 API 费用 USD 0.00。

- 管理任务固定于 `1a95959d031a1bac08006137a8789bd7eb8f5015`。Codex 基线 `4ff4bc052cd7aff143fd77cade0b46c27df5770b`，DSH 预检 `075c335607b9951bbbc865ee88a2b27d33ea5c37`。上游 `dsh-model-router` v0.4.0 固定 `f97a824f8ad4c5d507762a6a46874cb32a5778a8`，保留 MIT 许可。原版与 R1 的源码及测试继续原样保留。 [版本锁](../../evaluations/m22/router-strict/evidence/r2/source-lock.json)
- 包名 `mygal-m22-strict-router`，版本 `0.2.0`，Cordis 包入口 `lib/index.mjs`，工具名 `mygal_strict_delegate`。工具只在 `m22-router-test` 注册。检测到原版 `delegate` 时拒绝检查。R1 的独立路由和 SQLite 账本继续支持离线验证及重启对账。Host 入口没有付费派单分支。 [独立安装包](../../evaluations/m22/router-strict/host-plugin/)
- 实跑范围是打包 DSH CLI 和 Cordis loader、真实 ToolRuntime、LLM、Session/Session Query 服务，以及合成 Agent、spawn 和内存 Provider。使用一次性 DSH home 和空白 profile，未启动 Web，未操作既有测试 profile 或日常 Desktop。GUI 授权及实际账户可用性由 DSH 单独验收。 [运行证据](../../evaluations/m22/router-strict/evidence/r2/rc5-host.log)

## 固定宿主接口

| 核验点 | rc.5 打包源码 | 验收结果 |
| --- | --- | --- |
| Host-only bundle 与 CLI | `dsh/lib/bin-CwxESKe-.js` 104、116 行。 `dsh-app-boot/lib/index.js` 521–553 行按 `id` 处理 patch。 | 官方 `plugin add file:` 离线安装。安装目录的 bundle 和模块内容与源码逐字节一致。使用同一 CLI 卸载，并重启最小 Host 复验。 |
| 工具注册和冲突 | `dsh-tools/lib/index.js` 385、433、519 行。 | 真实注册表找到唯一检查工具。禁用和卸载后工具消失，模拟流恢复。R2 测试验证同名冲突及原版同时可见时拒绝。 |
| 可信 Session 授权 | `dsh-tool-subagent/lib/model-selection-settings.js` 86–100 行写入 `subagent/model-selection-policy`。 `dsh-session-query/lib/index.js` 375、525–541、1100 行提供 `observeSession()` 与 live lease。 | 使用公开查询服务，仅接受精确 live Agent、Session 与当前父路由。核对授权事件和观察游标，规避私有 projection 句柄。授权缺失、非 live、重复政策或游标过期均拒绝。GUI 设置变化作用于新 Session，旧会话需要独立核实。 |
| 扁平 spawn 与生命周期 | `dsh-tool-subagent/lib/index.js` 468–475 行展开参数；`dsh-subagent/lib/index.js` 3018–3027 行消费 `spec.parent`。类型定义在 `dsh-subagent/lib/typert.host.js` 155、791、855、871 行。 | 包内复用 R1 的扁平 spec，仅离线合同测试实际调用该入口。验证 parent、cwd、prompt、agentOptions、signal、delivery、result、dispose。真实 Host 入口保持零 spawn。 |
| Web 注册观察 | `dsh/lib/profile-boot-QhDEDXsF.js` 318–325 行提供并提交 `appReady`。 `dsh-web-app/lib/startup.js` 25 行定义启动参数。 | 实际 CLI 最小 Host 验证观察插件可无模型调用地读取真实注册表。隔离 Web 与账号 GUI 尚未实测。 |

[打包接口逐文件哈希和定位](../../evaluations/m22/router-strict/evidence/r2/host-interface.json) · [官方 CLI 参考](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/reference/README.md)

## 费用门禁与停止条件

- 插件在隔离 profile 给 `llm/stream` 注册无条件拒绝。真实 LLM 服务配合内存 adapter 实测了父首轮、父续轮、子模型和 prepared stream 路径，实际 adapter stream 次数为 0。工具本身按本地精确配对、Session、空合成目录查验后返回 `PAID_HOST_BLOCKED`，不会主动探测 Provider 目录。
- `dsh-llm/lib/index.js` 2193 行的模型发现可以进入 adapter，2335 行的 `prepareCall` 可在 2364、2508 行进入 waterfall 前触发 adapter 元数据准备。实跑观察到两次纯本地准备先于拦截。该 hook 无法约束非 waterfall 入口。真实父子循环、额外 SDK 请求以及 Provider/Gateway 硬限额仍缺覆盖证明。 [流式接口参考](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/llm-streaming.md)
- 本轮结果中的配置路由、Host child route、Provider 执行身份、request ID、usage 和账单分别保留。没有启动 child 或得到真实 Provider 回执，执行与计费字段均为 `unknown`。
- 已批准的 USD 5.00 为父子合计上限。R1 DSH 预检在早先启动时有一次 `/models` 元数据请求，真实费用未知，余额也视为未知。计费信息、真实官方费率和可执行的输入、输出、推理、缓存、调用次数硬上限未核实，保留付费阻断。冻结路径和恢复试次的离线方法用 R1 账本验证。 [固定 DSH 预检](https://github.com/linwenzhu/mygal/blob/075c335607b9951bbbc865ee88a2b27d33ea5c37/docs/macos/deepseek/M22_R1_host_preflight.md)

首次方案仅考虑 DeepSeek Flash → Kimi K3.1 Pro，一句合成提示。拟最多两次父请求（决定工具、可选一次收尾）与一次子请求，其余重试、并行与递归均为 0。该次数仍需真实请求路径可强制执行的证据。阶段 D/E 继续等待模式验证、实际账单资料和管理调度。

[复现、安装及 GUI 交接](../../evaluations/m22/router-strict/R2_HANDOFF.md) · [机器验收摘要](../../evaluations/m22/router-strict/evidence/r2/summary.json)
