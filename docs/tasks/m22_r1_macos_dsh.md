# M22-R1-D · macOS DSH 隔离安装与真实 Host 零费用验证

2026-12-05 · P0 · 与 Codex R1 并行。当前只开放阶段 C（本机安装/配置/无模型请求）；阶段 D/E 真实模型委派暂不放行，须等待指挥审阅 R1 适配交付及本机费用门禁。

## 固定输入

- 工作分支 feature/m22-dsh-eval，固定既有交付 21a19c62382ac34232df9170787a09dd12b07573；保留其祖先 M22-C 工具与旧实验，不 reset/rebase/合并 main。先 fetch 并核查自身新成果；管理文档从最新 main 通过 git show/独立工作树读取。
- Codex 已接受的静态审查 46b6d782bb07fa4c4b80aa327f8479baf0395368：docs/macos/M22_model_router_codex_review.md、docs/macos/M22_model_router_codex_handoff.md。
- 仅 dsh-model-router v0.4.0，固定 f97a824f8ad4c5d507762a6a46874cb32a5778a8。禁止 Team Router 安装、测试、研究及包含其测试的旧脚本。
- 作者已配置 Kimi、GLM；不要重新索要或读取 key，旧报告的未配置状态不是当前事实。实际账号可用模型以本机安全目录为准。

## 立即执行（零模型调用）

1. 核实 DSH Host 实际版本、profile、Web UI、当前默认路由、安装能力；通过官方 UI/本机 help 核实固定版本安装方式。仅使用可隔离测试 profile（不能隔离则先报告，不动生产配置）。记录非敏感快照及回滚步骤。先核查是否已安装/已运行，避免重复工作。
2. 从 GUI/已确认的非敏感目录逐字记录实际 DeepSeek、Kimi、GLM provider/model ID；不把显示名称、上游目录 ID 或模型宣传名当实际注册 ID。Kimi 优先，GLM 可选。核实权限/可选性及真实模型端点能力，不做任何模型探测请求。脱敏记录，禁止完整配置/环境变量/secret。
3. 在隔离 profile 固定安装原版 Model Router 并核对版本/哈希。配置自定义 models[].id 与 provider，检查语法、重复项与确切二元组；在 Plugins → Subagent → Model selection 仅选择预定试验目标，创建新 Session。通过无模型请求的管理 UI、工具注册表或本地日志确认真实 Host 加载、delegate 注册、session policy；若 GUI/新 Session 会自动发模型请求，先禁止该行为或停止。不能以启动聊天 prompt 来证明零费用。
4. 用无需模型调用的宿主检查或隔离 Mock 验证错误 ID、未授权 route、缺失 provider。原版未知 ID 可能先 spawn 才返回 fallback，严禁真实发送错误 ID 负例；无可靠无网入口则标未测，不伪造。原版普通输出可能隐藏 fallback，记录原始结构化结果的可观测路径及 child ID 关联方式（此时可用合成回执）。
5. 核实官方实际费率（父 DeepSeek + 子 Kimi，GLM 可选）、输入/输出/缓存/推理计费、币种换算保守上界、token 和最大请求数的可强制设置、Provider 回执/账单。不要用历史登记余额当实时余额；读取仅必要账本与脱敏账单，不读取凭据。不发请求来获取价格或验证模型。形成逐请求最坏费用表与调用链图；没有可靠上界则明确 blocked。
6. 验证隔离 profile 回滚：禁用/卸载本次新增插件，恢复非敏感配置，新会话确认默认模型不变且 delegate 消失；如需保留测试 profile，默认禁用插件。记录是否真正可逆。遇阻先完成其他独立检查，不循环等待 Codex。

## R1 接入前置（本轮不自行开始付费）

待 ChatGPT 在 GitHub 发布经审阅的 R1 固定交付后，按其 HANDOFF 在隔离工作区检查严格适配、未知 ID pre-spawn 拒绝、授权精确匹配、费用守卫、串行去重及真实请求路径是否都受约束。若适配不能真实接入宿主或父/子/工具循环成本无法封顶，禁止付费。原版不能用于正式生产或替代严格门禁。

作者此前批准的 M22-R 合成跨模型预算仍为 USD 5.00 总额；所有父子模型/未决请求共用，不额外申请重复预算、不挪用至 M22 单模型、写作或正式剧情。当前仅执行阶段 C，下一条真实 Kimi 委派必须等 ChatGPT 明确调度。预留+结算+未决<=5 USD；无自动重试、并行、自动 reviewer、重抽、充值/续费。执行端自身的日常 Agent 对话不应被冒充为此次实验的零请求证据；专项真实模型请求必须为 0。

## 交付

- docs/macos/deepseek/M22_R1_host_preflight.md：真实 Host 版本、插件固定版本与加载证据、profile/默认路由前后对照、精确模型映射、allowlist/新 session 证据、零费用检查/阻塞、回滚、父子费率和硬上限可验证性、账本状态及建议。
- evaluations/m22/evidence/router-host-preflight/：脱敏截图/结构化日志、版本/hash、验收矩阵、费用估算（非实际账单）、机器摘要；不要提交真实 secret、完整 provider 配置、聊天/私有路径、正式企划或未经批准素材。
- 阶段 C 按实际证据标 completed/partial/blocked；host_loaded 与 delegate_available 分开，real_cross_model=false、专项真实请求 0；不可用即说明。禁止声称配置成功等于模型真实调用。
- 只 push feature/m22-dsh-eval，汇报 SHA、报告链接与下一阶段阻塞。不修改 Codex R1 核心，不调用 Codex 子 agent、不手传文件、不合并 main。
