# M22-R · Model Router 静态审查与兼容性验证

> 任务类型：Codex 静态审查 / 离线 Mock 测试  
> 仓库：`linwenzhu/mygal`  
> 执行分支：`feature/m22-router-codex`  
> 固定基线：`0905b472c5e77d69988ca81b061b3c7bf0bc06f2`  
> 审查对象：`yunxiao11xie/dsh-model-router` v0.4.0  
> 上游固定 commit：`f97a824f8ad4c5d507762a6a46874cb32a5778a8`

## 0. 项目约束（必须遵守）

1. 本任务只审查 **Model Router**。不安装、不测试、不研究、不调用 Team Router，也不要执行任何包含 Team Router 测试的脚本。
2. 禁止任何真实模型/API 请求。本轮所有测试必须离线、合成、Mock。
3. 不读取、打印、复制、提交或修改 API Key、Token、Cookie 等凭据。
4. 不修改用户本机 DSH 配置，不安装/启用插件，不更改 Provider，不操作用户运行中的 DSH。
5. 不修改 `main`，不合并分支，不 force-push，不覆盖其他任务分支或 M21/M20/W13 交付。
6. 不把静态审查或 Mock 测试描述成 DSH Host 实际加载或真实跨模型调用。
7. 预算约束：本任务真实 API 费用必须为 **USD 0.00**。M22-R 的 USD 5.00 预算只由 ChatGPT 在后续明确放行的 DSH 实测阶段使用，Codex 不得消耗。
8. 如果工作区不是干净状态，先检查并报告；不得丢弃用户或其他 Agent 的改动。

## 1. 开始前检查

- 检查仓库、当前分支、HEAD、工作区状态。
- 确认基线与本任务书记录一致；若分支已包含本任务书提交，记录该任务书提交作为实际起点，同时确认其祖先基线为上述固定 commit。
- 只读取本任务所需的上游固定版本源码、README、package.json、`cordis.patch.yml`，以及本仓库 M22 相关文档。
- 不要运行 `evaluations/m22/tools/probe_routes.mjs`：它含有 Team Router 测试，超出任务范围。

## 2. 任务目标

对 `dsh-model-router@0.4.0` 做可复现的静态审查与离线 Mock 验证，回答：

1. 用户是否能通过配置新增/覆盖 Provider 与 Model ID？
2. 自定义 Kimi、GLM 模型能否按 DSH 的真实 Provider/Model 标识正确注册与路由？（本任务不访问用户本机；实际标识由 DSH Agent 后续从本机模型目录核实，Codex 不得猜测。）
3. 未知模型 ID 的 fallback 是否可能造成静默误路由？
4. 插件返回的 `model`、`route`、`fallback` 是否足以证明服务端实际调用的模型？
5. Session model-selection policy、Provider mounted 检查是否可靠？
6. 子 Agent 启动、超时、取消、异常、资源清理及并发声明是否存在问题？
7. 插件本身是否有真实费用 / Token 硬限制？如果没有，外部应如何设置预算门禁？
8. package.json 中 `engines.dsh` 的 SemVer 表达式对目标 DSH 版本是否真的兼容？

## 3. 必须审查的源码位置

至少检查上游固定 commit 中：

- `package.json`
- `index.js`
- `cordis.patch.yml`
- `README.md` 与 `README.zh.md`（若存在）

重点逐段审查：

### P0-A · 模型目录与自定义 Provider

检查 `DEFAULT_MODELS`、`buildCatalog()`、配置合并规则、默认模型选择、空值/重复 ID/异常类型处理。

验证：
- 新增模型 ID。
- 覆盖内置模型 ID。
- provider 与 model ID 的精确匹配。
- 缺失/空 provider。
- 重复 ID 的先后覆盖规则。
- defaultModel 不存在时的行为。
- 配置模型与 DSH 实际注册模型的关系。

### P0-B · Fallback 与真实模型身份

检查未知 ID 的 fallback 逻辑，以及返回对象中的 `model`、`route`、`fallback`、`fallbackFrom`。

明确区分：
- 插件选定的配置路由；
- DSH 子会话记录的路由；
- Provider 实际收到的模型 ID；
- 服务端实际执行的模型身份（如果 API/Provider 有返回）。

不能把配置字段当成服务端身份的独立证明。检查子 Agent 结果中的 metadata / usage / stopReason / diagnostic 是否被保留或丢弃，并提出可验证的证据链。

### P0-C · Session Policy 与 Provider 检查

审查 `readSessionPolicy()`、`routeInPolicy()`、`policyRefusal()`：
- Session 缺失、events 缺失或格式异常；
- 最新 policy 事件的查找；
- allowedModels 结构异常；
- 没有 policy 时 parent route 的 fallback 规则；
- provider mounted 检查是否与真实 DSH 注册状态一致；
- 未授权路由是否可能启动子 Agent。

### P1-A · 生命周期、取消与并发

审查 `startActivation()`、`activation.result`、`dispose()`、`exec.signal`：
- 子 Agent 启动失败；
- 运行中超时；
- 父任务取消；
- 子 Agent 抛错；
- 结果为空或只有非文本 block；
- diagnostic 的处理；
- dispose 是否在所有路径执行；
- `isConcurrencySafe() { return false; }` 是否足以表达实际限制；
- 重复派单是否可能重复计费（本轮仅 Mock 验证，不发真实请求）。

### P1-B · 预算与 Token

确认源码是否存在：
- 请求前费用上限；
- 输入/输出 Token 硬上限；
- 累计预算账本；
- 可靠 usage 读取；
- 自动重试与重复请求控制。

如果插件没有这些能力，明确列出必须由 Provider 控制台、API 网关或独立预算守卫完成的项目。不得声称已有硬预算保护。

### P1-C · DSH 版本兼容

对 `engines.dsh` 的表达式使用实际 SemVer 规则分析，不凭 README 文字判断。至少分析：
- `0.2.0-rc.1`
- `0.2.1-rc.1`
- `0.2.2-rc.5`
- 对应稳定版本（如适用）

明确区分“满足 package 声明”与“在真实 DSH Host 中加载成功”。本任务不进行真实 Host 安装或配置修改。

## 4. 离线 Mock 测试

建立独立测试目录：

`evaluations/m22/evidence/model-router-only/`

使用 Node.js 原生测试或项目已有测试工具，建立最小 Mock Host；不得引入 Team Router 依赖。测试至少覆盖：

1. 默认模型目录加载。
2. 自定义新增模型。
3. 覆盖内置模型 ID。
4. 自定义 Provider ID。
5. 重复模型 ID。
6. 未知模型触发 fallback，并准确标注 fallback。
7. defaultModel 无效时的实际行为。
8. Session policy 允许目标路由。
9. Session policy 拒绝目标路由。
10. 无 policy 时 parent route 限制。
11. Provider 未挂载时拒绝。
12. 子 Agent 启动失败。
13. 子 Agent 正常返回文本。
14. 子 Agent 返回空结果/非文本 block。
15. 子 Agent 抛错或取消时 dispose 行为。
16. 子 Agent 返回额外模型身份/usage metadata 时，插件是否保留。
17. 并发安全声明及序列执行行为。

测试应验证实际源码行为，不要为迎合预期而 mock 掉被测逻辑。若某个 host API 只能通过真实 DSH 验证，标记为“Mock 无法证明”，不要伪造通过。

## 5. 修复策略

- 先完成审查并记录可复现问题，再决定是否修复。
- 只修复证据明确、影响 M22-R 验收且能通过离线测试验证的问题。
- 优先提交最小修复；不得为了“看起来完善”重构整个插件。
- 若上游插件不适合直接修改，应给出本仓库适配层/配置层建议，不要擅自 fork 并宣称已解决上游问题。
- 每个修复必须附回归测试和前后行为说明。

## 6. 交付文件

必须提交：

1. `docs/macos/M22_model_router_codex_review.md`
   - 执行摘要；
   - 源码固定版本与文件哈希；
   - 架构和真实路由流程；
   - P0/P1 发现及严重等级；
   - 自定义 Provider/Model 配置结论；
   - fallback 与实际模型身份风险；
   - Session policy / 生命周期 / 并发问题；
   - 预算与 Token 限制；
   - DSH SemVer 兼容性；
   - 修复建议、残余风险和后续 DSH 实测前置条件。

2. `evaluations/m22/evidence/model-router-only/`
   - 独立测试脚本；
   - Mock fixtures；
   - 完整测试日志；
   - 机器可读测试摘要（JSON）；
   - 上游源码版本与 SHA256 清单。

3. `docs/macos/M22_model_router_codex_handoff.md`
   - 固定基线和实际提交；
   - 变更文件清单；
   - 运行命令；
   - 测试数量、通过/失败；
   - 未解决问题；
   - DSH Agent 下一步需要在本机核对的字段与步骤。

## 7. 验收标准

- 所有测试离线执行，API 费用为 USD 0.00。
- 测试覆盖本任务列出的关键路径；未覆盖项必须解释。
- 报告中的每项结论都能对应源码位置或测试证据。
- 明确区分以下四种状态：
  1. 静态源码审查；
  2. 离线 Mock 测试；
  3. DSH Host 实际加载；
  4. 真实跨模型 API 调用。
- 本任务最多能完成前两种，不得冒充后两种。
- 不含任何凭据、真实聊天数据或未批准素材。
- 不触碰 Team Router。

## 8. Git 交付

- 只在 `feature/m22-router-codex` 工作。
- 提交前检查 `git status`、完整 diff、秘密扫描、大文件与新增依赖。
- 提交并 push 自己的任务分支。
- 不合并 main、不 force-push、不覆盖其他分支。
- 最终向 ChatGPT 报告 commit SHA、测试命令、测试结果和交付文档链接。

## 9. Codex 完成后的下一阶段（不要自行执行）

Codex 完成后，由 ChatGPT 对照报告和源码进行审阅，再安排 macOS DSH Agent：

1. 从 DSH 本机模型目录读取真实 Provider ID / Model ID（不暴露 Key）。
2. 配置 Model Router 自定义模型目录。
3. 做零费用插件加载和路由准备检查。
4. 核对 Provider 侧预算、单次最大费用、Token 上限和账单可见性。
5. 只有 ChatGPT 明确放行后，才使用 M22-R 专用 USD 5.00 预算进行真实跨模型调用。

在收到下一阶段明确指令前，Codex 不得执行第 9 节。
