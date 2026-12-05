# M22-R · Model Router 静态审查

固定任务基线 0905b472c5e77d69988ca81b061b3c7bf0bc06f2，实际起点 cc49f356c0aa100fdef27c1ef207f2334d7772b6。审查 dsh-model-router v0.4.0，MIT，源码固定 f97a824f8ad4c5d507762a6a46874cb32a5778a8。package.json、index.js、cordis.patch.yml、中英文 README 和 LICENSE 的逐文件 SHA-256 在 [源码锁](../../evaluations/m22/evidence/model-router-only/source-lock.json)。

**结论**：离线实测支持用本机实际 model ID 和自定义 provider ID 新增或覆盖目录项。默认 fallback 可能已经启动另一个允许的路由才返回标记，普通工具渲染又省略该标记。返回的路由来自插件配置，缺少 Provider 实际用量及执行身份。建议把精准预检、独立子会话证据和按请求的预算门禁作为付费验收前置条件。

## 验收状态

| 阶段 | 结果 |
| --- | --- |
| A 固定源码审查 | 完成 |
| B 受限进程离线 Mock | 23 项通过，Node.js v26.12.1，进程不获网络权限 |
| C 实际 DSH Host 安装及加载 | DSH 执行阶段 |
| D/E 真实模型委派及稳定性 | DSH 执行阶段，本轮真实 API 费用 USD 0.00 |

历史 Mock 的 host_loaded=false、network_requests=0 继续有效。本次工作有独立的 [测试日志](../../evaluations/m22/evidence/model-router-only/test.tap) 和 [机器摘要](../../evaluations/m22/evidence/model-router-only/summary.json)。

## 注册和路由流程

- package.json 声明 Host-only bundle。cordis.patch.yml 插入 model-router 节点，传 defaultModel 和 models。index.js 的 apply 注册 delegate 与系统提示区，声明依赖 tools、systemPrompt，执行时向 Host 查询 sessions、llm、subagents。见 [manifest](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/package.json) 和 [patch](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/cordis.patch.yml)。
- models 从内置目录开始，按 id 对对象做浅合并。id 和 provider trim 后使用，大小写保持。相同 id 后一条合法项覆盖，缺失或空 provider、非法 id 会被略过，已有效的旧条目仍留在目录。非法 defaultModel 回到第一条内置目录 deepseek-flash。strengths 等可选字段缺乏结构检查，错误类型可令系统提示求值抛错。测试 1–7、9。见 [目录源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L121-L151) 和 [提示区](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L231-L249)。
- 调用先解析 model、title、brief、reason、cwd，选择配置路由，再检查 Session policy，随后可选检查 provider 是否挂载，最后交给 spawn 后端。child 请求使用 brief、parent、signal、显式 agentOptions 和可选 cwd。插件自身不复制父历史。子会话的实际权限、读取范围与继承内容仍由 Host 确定。测试 2、8–16。见 [调用源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L322-L397)。

## 发现与严重等级

| 编号 | 等级 | 现象、影响和复现 |
| --- | --- | --- |
| MR-01 | P0 · 高 | 未知 ID（包括大小写拼错）选 defaultModel。只要 fallback 路由在 allowlist 内，就可能启动 child 后返回 fallback=true/fallbackFrom。output.render() 只交付文本，文本无法证明该试次实际命中目标。只有 fallback 路由不在 allowlist 时才会在启动前拒绝。测试 5、8、9。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L298-L355) |
| MR-02 | P0 · 高 | 返回的 model 和 route 取自配置中的 profile，不读子结果的实际 provider、model、request ID 或 usage。subagentId 可供关联，stopReason 若为对象会退化成字符串 [object Object]；diagnostic 会追加进输出文本。测试 17、18 注入不一致身份与 usage，结构结果只保留配置身份。无法据此认定 Kimi 实际运行或结算费用。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L399-L415) |
| MR-03 | P1 · 中 | Session 缺失拒绝。最新 policy 事件优先，允许表异常按空表拒绝，旧事件不授权。ownEvents 方法缺失时使用请求头中的 provider/model；返回 null 会抛出类型错误，均未启动 child。无 policy 时实际读取 requestHeader().config，代码不用 Agent 的实时模型选项。Mock 能证明精确配对，不能证明请求头实时同步。测试 10–13。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L170-L228) |
| MR-04 | P1 · 中 | llm.listProviders 存在时只检查 provider ID，没验证其 model 列表；缺少该服务或方法就跳过。已挂载也无法证明有权限访问该模型或可计费。拒绝提示用了未必存在的 profile.model，诊断可出现 undefined。测试 14–15。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L358-L375) |
| MR-05 | P1 · 中 | 启动失败包装错误，获得 activation 后，result 成功或拒绝都进 finally 调用可选 dispose。dispose 未 await，若同步抛错可覆盖原异常。30 分钟为 Host 工具声明，父 signal 传给 Host 和子请求。Mock 测了 signal、拒绝与清理次数，实际超时调度、取消传到 Provider 与最终结算仍依赖 Host 和 Provider。启动部分成功后再报错也没有可用 activation 可清理。测试 16、19–21。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L318-L321) [启动与清理](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L373-L405) |
| MR-06 | P0 · 高 | isConcurrencySafe 返回 false，插件本身没有互斥、幂等键、重复派单校验、自动重试、Token 或累计金额限制。直接并发调用 Mock 工具可产生两个重叠 activation；重复串行输入也会分别启动。因此真正串行必须由 Host/执行者控制，30 分钟工具超时不能充当 Provider 成本上限。测试 20、22。[对应源码](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js#L318-L390) |

## 自定义 Provider 与模型

以模型目录实际确认的 model ID 填 models[].id，以 DSH UI 或已审查的脱敏模型元数据中的 provider ID 填 models[].provider。id 同时是 delegate 查目录的键和传给 Host 的 model，另写 models[].model 不会将显示名映射到实际模型。自定义 Kimi 与 GLM 路径以两对纯合成 ID 证明，未确认作者账号的具体 ID 或模型可用性。

配好后，新开 Session 的 model-selection policy 须包含一对逐字匹配的 provider/model。配置试验先列出审批目标，再验证三个拒绝类别：已知模型但 provider 不匹配、会话授权中的 model 拼错、provider 未挂载。固定合成实验入口只允许指定路由。若 Host 无法在调用前对 delegate 入参做可靠的目录精确校验，就暂停付费步骤。执行后的 fallback=false 是必要证据，并不能约束之前已经提交的请求。

## 模型身份和费用证据

每次按顺序核对四层：

1. 本次审批目标与 delegate 入参。
2. 插件的原始结构化 model、route、fallback、fallbackFrom、subagentId 和 stopReason。
3. 以 subagentId 关联 DSH 子会话的请求路由，并保留可见的实际请求模型与调用链。
4. 同一 Provider 请求 ID、账单、用量与可用的返回模型。服务端模型字段缺失时记录未知。

在付费前核对父模型、子模型、工具循环、缓存与推理费率和最坏请求数。用 Provider 官方上限或经验证的预算守卫限制单次输入/输出及总成本，给父子各自预留。如迟迟没有响应，先按子会话和 Provider 账单查清是否已有请求。已接受、未决或账单不详的调用保留预留。插件完全没有强制这些金额和 Token 条件。USD 5.00 的单插件额度属于后续 DSH 审批阶段。

## DSH SemVer

在 Node.js v26.12.1 上调用既有 node-semver 7.8.5，使用默认 includePrerelease=false 验证 manifest 的表达式。

| 版本 | node-semver 结果 |
| --- | --- |
| 0.2.0-rc.1、0.2.1-rc.1、0.2.2-rc.5 | 满足 |
| 0.2.0、0.2.1、0.2.2、0.2.3、1.0.0 | 满足，当前表达式对后续稳定版没有上界 |
| 0.1.99、0.2.3-alpha.3 | 不满足 |

当前任务采用 0.2.2-rc.5 作为目标 Host。满足声明只表明通过这一层版本判断，Host 真正如何解析并加载 bundle 由 DSH 独立验证。见 [测试结论](../../evaluations/m22/evidence/model-router-only/summary.json)。

## 处理建议与残余风险

本轮交付审查与 Mock 复现。后续优先在评测适配层对未知模型 fail closed，保留元数据、记录请求指纹和结算证据，约束 approved cwd，保证每次一条合成请求。若选用上游修复，将严格拒绝未知 ID、完整传递诊断与等待 dispose 分别作最小改动并复测。现阶段不建议拿上游默认 fallback 或系统提示当安全门禁。真实安装、精确模型目录、权限、超时、取消、请求去重及实际账单均待 DSH 按验收顺序核对。
