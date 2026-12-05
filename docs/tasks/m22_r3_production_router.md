# M22-R3 · Model Router 生产端可用版本（Codex / macOS DSH）

2026-12-05 · P0 · 作者明确要求直接在日常 DSH Desktop 使用 Model Router，而非继续以隔离 Web 为最终使用环境。本任务替代 R2 隔离环境 GUI 授权调度。优先最小可用插件，不继续扩张通用评测平台。

## 固定基线与约束

- Codex: feature/m22-router-codex，基线 3ca76f7b7bab416fd75d125310ba7debd7640101。
- macOS DSH: feature/m22-dsh-eval，基线 0417c22f0322efb6f24ac7d7d912515923f06a8d。最新报告 docs/macos/deepseek/M22_R2_host_installation.md §7 记录生产安装被 R2 自身拒绝，已回滚。
- R2 审查接受安装、注册和离线检查证据，不代表真实委派已通过。固定上游 dsh-model-router v0.4.0 f97a824f8ad4c5d507762a6a46874cb32a5778a8，实际 DSH 0.2.2-rc.5；先核实当前版本。
- 仅 Model Router，不安装/研究/测试 Team Router。不改游戏、其他执行分支，不合并 main，不提交 key/token、完整用户配置或内部剧情。先 fetch 核对工作区，保护既有改动。
- 作者同意生产端作为目标；并非授权无限付费或无人值守生成。已有 5 USD 专项额度只用于原范围内合成跨模型实测，不扩大到日常创作、自动模型调用或其他 M22 实验。Codex 本轮真实模型请求 0；DSH 安装检查阶段也不主动发模型请求。用户自己发起的正常生产对话及显式委派按原账户计费；不把专项评测额度误作日常消费授权。

## A · Codex（立即执行）

1. 审查固定上游与 R2 host-plugin 实现。优先最小兼容修补、复用 R2 已验证的官方 Host 接口、可信 Session policy 和扁平 spawn spec；不要重写整个 Router。保留 R2 inspection 包与 R1 账本/回归，不修改其历史语义。新建独立生产插件包，例如 evaluations/m22/router-production/host-plugin，清楚区分名字/版本及工具。若复用上游源码保留 MIT 和固定来源。
2. 正式生产包支持 Desktop profile 的显式启用，不沿用 R2 强制隔离 profile 拒绝或全局 llm/stream veto。**严禁直接删除 R2 守卫后拿 inspection 包安装生产端**。生产包不得拦截、改写或替换普通父模型的推理请求，不改默认模型、已有 Provider、普通聊天、其他工具或系统设置。
3. 保留精确 provider/model 二元组、明确授权校验、未知/不允许路由在 spawn 前拒绝（不 silent fallback）。复用 Session Query/实际 live policy；若真实公开接口未能验证，保持拒绝。使用本地 spawn 的正确参数，检查结果、取消、超时和 dispose；保留可观察 child ID、请求路由和可得的实际 Host/Provider 身份，未知不冒充已验证。
4. 首次默认仅手动/显式委派，用户未请求其他模型协作则不要注入主动分流诱导。核对 Host 是否能可靠识别用户本轮明确委派意图/显式开关，不能强制时如实说明并使用默认禁用或逐会话显式启用的最小安全机制；不能只依赖提示词承诺不自动调用。无自动并发、递归、重试、自动 reviewer 或质量重抽；只做一次子任务。保持父对话功能正常。子任务只获得必要的任务内容，cwd/工具权限遵守用户已有授权，不隐式扩大权限或传整个历史。
5. 提供真实配置模板：deepseek-official/deepseek-flash，kimi-custom/kimi-k3.1-pro，glm-custom/glm-5.3（这些是已记录本机配置，不代表账户可用性）。不重新配置 API 或覆盖已存在凭据。别名与真实 model ID 区分，明确模型选择 UI 的授权步骤。
6. 实际收费试验仍与生产包分开：保留 R1/R2 守卫证据；若专项试验的官方费率/账户额度/父子完整费用边界仍不能证明，标 blocked；不要为普通生产聊天安装全局付费 veto。用户日常主动使用不由 Agent 自动执行；在 README 提示第三方模型请求的费用和数据传输。
7. 真实 rc.5 本地零请求 smoke（一次性空白 profile、内存 provider/合成 Agent）验证生产包可加载、工具唯一注册、Desktop 配置模式可用、无全局 stream veto、普通 mock 推理路径不变、显式 Kimi/GLM mock 选择、正确扁平 spawn、拒绝错误 ID、未授权/默认禁用、取消和卸载恢复。复跑 R2 18、R1 48、原版 23 项及新增测试，真实模型请求 0。禁止触发真实 provider。
8. 交付 docs/macos/M22_R3_production_router_acceptance.md、生产插件包、固定 hash/测试日志/summary、M22_R3_HANDOFF.md（路径在报告明确列出）。HANDOFF 必须有可直接执行的官方安装、配置、验证、GUI 授权、禁用、卸载和恢复命令，说明哪些证据是 mock/真实 Host/实际账号。只 push 自己分支。Codex 不操作用户生产 profile。ChatGPT 审阅完整 SHA 后交给 DSH。

## B · macOS DSH（先准备，收到审阅后的固定 R3 SHA 再安装）

1. 记录当前生产 Desktop 版本、现有插件、默认模型和非敏感配置校验值；检查 R2 试装已回滚。先停止任何不再需要的隔离 R2 测试 Web（确认进程归属及无未决任务），保留证据/账本。无需作者先在隔离环境勾选授权。
2. 固定检出经审阅的 R3 包，核对 hash、安装说明与 Host 版本；复跑零模型验证。备份生产 profile 的 package.json、cordis.patch.yml、pnpm-lock.yaml 及必要非敏感配置，使用官方入口安装；备份留本地，禁止提交完整配置或凭据。不重新安装 R2 inspection 包，不同时注册上游或重名工具。
3. 仅在作者生产端安装意图范围内修改必要插件配置，不替换 Provider、默认模型、会话或其他插件。若需重启生产 Desktop/打断正在进行的任务，先确认安全窗口；安装失败立即按快照恢复。不得为使安装成功而移除 R2 守卫、修改系统安全设置或跳过授权。
4. 核对真实 Host 插件注册、普通聊天路由配置保持、无全局 stream veto、没有自动收费请求。GUI 若需作者操作：在日常 Desktop 的实际菜单 Plugins → Subagent → Model selection（以实际版本 UI 为准）提供精确引导，先选 Kimi，GLM 由作者需要时再选；不要求用户重装插件。保存后不为验收自动发 prompt。新 Session 是否需创建/是否自动推理以实际行为为准。
5. 交付 docs/macos/deepseek/M22_R3_production_installation.md、脱敏 evidence/router-r3-production/、版本与安装回滚证明、需要作者操作的准确入口。不得声称安装/授权等于真实委派成功。实际模型调用首次验收单独调度；未核实专项预算边界不得自行测试，日常生产对话由作者主动发起。作者若自行使用，记录反馈但不读取/上传私密聊天。
6. 只 push feature/m22-dsh-eval。Codex 未交付或尚未审阅时只准备，不安装未审版本，不循环等待。Windows W14 技术结项，不重派任务。

## 最终验收

可安装、可禁用/回滚、普通对话不受影响、用户明确启用后可选择授权模型、真实派单接口有证据。仍需真实委派证明才能判生产跨模型功能验收通过；遇到不可确认的权限/付费/接口限制则如实标 partial/blocked，不扩展研发范围。以用户实际创作需求为导向，优先 DeepSeek→Kimi 一次成功，之后才按需验证 GLM。
