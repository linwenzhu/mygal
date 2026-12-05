# M22-R3 Desktop Model Router 验收

2026-12-05 · Codex 部分已完成。独立生产包默认禁用。使用 DSH `0.2.2-rc.5` 的实际运行时验证了安装、授权检查、Kimi/GLM 模拟委派、取消和回滚。模拟走了真实 Host 的 Agent loop、ToolRuntime、Session Query 和本地 spawn，模型响应来自内存 adapter。真实模型与 Provider 元数据请求均为 **0**，专项费用 **USD 0.00**。作者的日常 Desktop 未操作，真实账号委派验收仍待执行。

R3 新增 23 项测试、R2 18 项、R1 48 项、固定原版 23 项全部通过。另有真实宿主 11 个检查及配置 3 个检查通过。

| 项目 | 验收 |
| --- | --- |
| 安装、兼容与回滚 | 官方 macOS CLI 对一次性空白 Desktop profile 运行本地 add/remove，比较安装后文件字节。一致的启用模板已在临时 rc.5 Host 跑过，默认关闭、禁用及卸载后普通聊天的模型和工具列表保持原样。 |
| 用户明确委派 | rc.5 的 owner RPC prompt 会记录 `rpcId`。Agent Inbox 的真实 `claimed` 通知早于工具接纳。插件仅为明确标记的首步开放工具，在调用时再次核对已经提交的原消息和当前会话。普通消息、非 owner 来源、附件、重试提示、旧步骤、多个同批提示和嵌套工具调用均不授权。 |
| 路由和权限 | 精确匹配配置、Session policy、父路由及 Provider 模型目录。错误 ID 在 spawn 前拒绝，无默认替换。配置可登记 Kimi 和 GLM，用户必须逐次选定其一。未授权的选项甚至不查询 Provider 目录。真人在 GUI 中保存的设置仍须 DSH 验证。 |
| 任务与数据边界 | 复用扁平 `startActivation` 和本地全新 spawn。对子会话使用父会话已提交的当前物理目录，不接受模型传路径。子任务只转发用户正文，未继承父历史。子 scope 的工具限制使可用列表为空，并拒绝子工具调用、第二次 Host 请求和自动重试。Host 通常会为子会话提供运行上下文，例如工作目录。 |
| 异常与证据 | 一次只独占一个子任务。取消、超时、迟到 activation 和清理失败单独处置。清理未确认时冻结后续委派。结果显示请求路由、预留 ID、实际 `childId`、Host 路由和停止原因。Provider 返回身份、请求 ID 和 usage 缺权威回执时保持 `unknown`。 |

## 证据来源

- 管理任务固定于 `abc1d1e31859e4f08afb00dc6003e7abe5e90d10`。Codex 起点 `3ca76f7b7bab416fd75d125310ba7debd7640101`。DSH 最近证据 `0417c22f0322efb6f24ac7d7d912515923f06a8d` 记录了 R2 生产试装被拒和回滚。固定上游 v0.4.0 `f97a824f8ad4c5d507762a6a46874cb32a5778a8` 的 MIT 许可随包保留。R1、R2 原代码及守卫保持原样。 [版本锁](../../evaluations/m22/router-production/evidence/source-lock.json) · [DSH 固定预检](https://github.com/linwenzhu/mygal/blob/0417c22f0322efb6f24ac7d7d912515923f06a8d/docs/macos/deepseek/M22_R2_host_installation.md)
- `dsh-api-session-controller/lib/index.js` 4150–4157 行赋予 prompt 的来源字段，`dsh-typert-protocol/lib/index.js` 296 行仅为非 owner 保留 principal。标记机制依赖 rc.5 owner RPC 边界和用户明确书写的文本。持有 owner 权限的本地客户端也可以发 owner RPC，操作者的身份由 Desktop 的现有 owner 权限管理。真实 Desktop GUI 的发送路径仍待验收。 `dsh-agent-loop/lib/index.js` 106、683、686、878 行给出声明、工具接纳和提交顺序。 [打包源码哈希与行号](../../evaluations/m22/router-production/evidence/host-interface.json)
- `dsh-tools/lib/index.js` 433、460、542、650 行给出条件工具、限制和工具守卫。 `dsh-subagent/lib/index.js` 1523、1956、3018、3024 行给出子 Agent 建立和启动参数。实际模拟覆盖正在运行的子 Agent，而工具权限与路由预算的结论仅限该 Host 测试。 [真实宿主日志](../../evaluations/m22/router-production/evidence/rc5-host.log)

## 专项费用门禁

生产包不挂全局 `llm/stream` veto。普通聊天仍由用户原账户和原模型执行。用户明确委派后，Provider 目录查询、子请求以及父会话正常请求可能产生费用。子 scope 的单次 Host 请求限制无法证明 Provider/SDK 的传输次数、真实费率、账号限额或父子合计价格。R1 预检的一次 `/models` 请求费用仍未知。USD 5.00 专项继续 **blocked**，不会作为日常消费额度。真实跨模型验收等待 DSH 生产注册、作者授权、实际账单证据和管理调度。

[独立生产包](../../evaluations/m22/router-production/host-plugin/) · [DSH 安装、启用与回滚](../../evaluations/m22/router-production/M22_R3_HANDOFF.md) · [机器摘要](../../evaluations/m22/router-production/evidence/summary.json)
