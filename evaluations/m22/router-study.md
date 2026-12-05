# M22 · DSH 路由器源码与兼容性

固定版本及链接见 [routers-lock.json](locks/routers-lock.json)。源码是本地 Git 检出。测试运行 Node.js 26.12.1，DSH 桌面与内置 CLI 均报告 0.2.2-rc.5。内置 headless 帮助使用隔离 DSH_HOME 核实。无模型会话被启动。

| 路线 | 固定源码观察与兼容性 | M22 决策 |
| --- | --- | --- |
| 原生选择 | headless 的启动实现取 profile 已选默认路由；未发现逐试次 --model 或硬预算开关。支持新的持久会话、--json、权限 preset。桌面端按模型界面选择，回执验证实际请求与返回。 | 当前选型入口。单模型、独立会话、先冻结再执行。 |
| 静态角色表 | 可记录角色到候选 profile 的绑定、理由、成本证据与替代人选。每阶段同样需要独立会话和预算。 | 先产生证据再选型，R3 可手动组合，沿用同样的分数与账务口径。 |
| dsh-model-router 0.4.0 | 声明兼容 DSH 0.2.2-rc.1 以上同系列版本，依赖 tools、systemPrompt、session policy、llm 和 spawn 能力。内置模型目录可覆盖，delegate 指定 provider/model，未知 ID 回退到默认；授权不通过或 provider 未挂载则拒绝。返回 route 和 fallback 字段。isConcurrencySafe 为 false，单次工具超时 30 分钟。内部没有项目级审批金额、token 预留或可归账的全链计量。 | 现阶段适合研究显式交接。评测期间保持禁用，以免回退污染组别。 |
| dsh-team-router 2.2.2 | 当前 pin 精确要求 DSH 0.2.3-alpha.3、Node 24+，多个同版 peer，宿主可用性检查也核对具体软件版本。支持被动、专家优先和协调模式、类别与静态目标绑定、provider/model/effort、候选限制、授权工具与原生 spawn。送审路由可产生额外 reviewer 请求及子会话。原生分派可能已接受但回执不明时要求先查子会话。 | 当前宿主版本不匹配，不安装。升级由单独任务评估。模型评分前不使用路由器作为实验执行器。 |

复用的是实际可验证入口。M22 的试次票据对应一个人手选的 DSH profile 与单一模型，工具链仅负责编排固定清单、保护预算、生成隔离输入与收集回执。目前插件默认不存在于测试 profile；手动入口也避免装载未固定的其他子模型路由。

## 无网源码探针

- [dsh-model-router 固定实现](https://github.com/yunxiao11xie/dsh-model-router/blob/f97a824f8ad4c5d507762a6a46874cb32a5778a8/index.js) 中的真实 apply/delegate 对接纯内存 mocked host，验证明确模型调用、未知模型 fallback、session 不授权拒绝以及非并发安全。
- [dsh-team-router 固定包与兼容声明](https://github.com/MorseWayne/dsh-team-router/blob/0c480ee05ad7c1f37b2b5ee77cc95c7d6e650c4b/package.json) 对应实际 lib 的纯函数，验证默认 passive、任意显式模型配置、错误类别意图和未授权拒绝。宿主插件加载、Web 设置和 Native Team 在本版本未验证。
- [官方 DSH CLI 参考](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/reference/README.md) 用于对照。实际本机 json-stream 投影对 step_end usage 求合。流同时可能带正文、thinking、工具参数与文件路径，M22 仅摘取白名单元数据。流本身不提供全部计费回执或应当视为真实返回模型的字段。
- [探针源码](tools/probe_routes.mjs) 与 [运行结果](evidence/router-probe.json) 可复现。上游源码、宿主覆盖与登录资料均在交付之外。
