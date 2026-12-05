# M22-R · DSH Model Router 单插件实测（2026-12-05）

## 0. 本轮范围与证据基线

作者已明确决定：**本轮只测试 dsh-model-router，不测试、不安装、不部署 dsh-team-router**。Team Router 不进入本轮兼容性研究、安装、mock、API 调用或费用预算。后续若要测试，必须另立任务并重新授权。

目标：在现有 macOS DeepSeek Harness 中验证 dsh-model-router 能否安全、可靠地将 DeepSeek 父 Agent 的一个明确任务委派给已配置的 Kimi（及其他确实可用的模型），并确认没有静默回退、错记模型或意外增加请求。

固定上游：
- dsh-model-router v0.4.0，commit `f97a824f8ad4c5d507762a6a46874cb32a5778a8`，MIT：https://github.com/yunxiao11xie/dsh-model-router
- 当前 macOS DSH 最后实测版本 0.2.2-rc.5（M22-D commit `2591f15725bdd59f0e1d8f1f4462f5a06eb4585b`）。测试前重新读取实际 host 版本及非敏感 provider/model metadata。禁止读取、打印、复制 API Key。

已有 M22-D 纯模块/mock 探针并不等于实机插件已加载或真实模型已被委派。历史探针的 `host_loaded=false`、`network_requests=0` 必须保留为证据状态，不得写成真实插件通过。

## 1. 兼容性与路由要求

### 1.1 dsh-model-router v0.4.0
上游 package.json 声明 `engines.dsh >=0.2.2-rc.1`，Host-only `dsh.bundle`，README 要求 DSH Web UI。当前 0.2.2-rc.5 落在声明范围内，但 Marketplace 的历史实际验证只记录到 0.2.2-rc.1，因此 rc.5 必须本机实测，不能仅凭 semver 宣称兼容。

插件通过 `delegate` 启动独立上下文子 Agent，串行执行，一次一个；它不是并行团队系统。

README 的模型选择策略要求在 Plugins → Subagent → Model selection 启用并勾选确切的 (provider, model) 路由，再新建 Session；策略对新 Session 生效。未启用正确策略或 catalog 路由不匹配时，可能回退父会话默认模型。

插件内置 provider ID（例如 moonshot / zai-coding-cn）不得直接假设适用于本机自定义 Provider。必须从 DSH 模型 UI/脱敏运行时目录读取真实 provider ID、model ID，在插件配置中按实际 ID 覆盖/新增。配置的目标 model ID 与 provider 必须逐字匹配 DSH 注册信息。

未知 catalog ID 可能回退 defaultModel 并返回 `fallback=true`。正式委派测试必须同时核对请求目标、返回的 `result.model`、route、fallback 与 DSH 可见的实际模型；fallback=true 或实际 route 不符即判失败，不得将默认模型结果计作 Kimi 结果。

## 2. 分工

### Codex：有限静态审查（不接触本机密钥、不做 API 调用）
- 独立分支 `feature/m22-router-codex`，固定审查上述 dsh-model-router commit。
- 复核 package manifest、宿主 API 接触点、配置模型目录的覆盖/扩展行为、授权检查、delegate 输入输出、fallback、失败/超时/取消、重复派单和会话隔离。
- 重点验证自定义 provider ID 的配置路径，以及 provider 不匹配、model ID 拼错、未知 model fallback、session allowlist 缺失等负例。
- 交付 `docs/macos/M22_model_router_codex_review.md` 和可复现的静态/mock 证据。不得读取用户 key，不做真实模型调用，不安装到用户生产 profile，不调用 dsh-subagent-codex；不得分析或试验 Team Router。不要抢占 M21-C 核心任务。

### macOS DSH：唯一实机执行端
1. 自动获取 main 最新任务书，不要求作者手工传文件。再次核实 DSH host 版本、当前 profile、Web UI、实际已配置 provider/model ID、session 授权；只记录非敏感 metadata。
2. 先备份非敏感插件配置和 profile 元数据。优先新建隔离测试 profile；若 host 不支持，先证明可回滚，再仅新增插件，不修改默认路由和全局设置。使用 DSH 官方插件 UI/本机 help 确认的安装方式，不猜命令参数。
3. 固定安装上游 commit `f97a824...` / v0.4.0，记录 host/plugin/profile/manifest 与日志。
4. 打开 Plugins → Subagent → Model selection，启用并勾选确切 provider/model 路由，然后新建测试 Session。先完成零费用验证：delegate 工具出现、配置可保存、session policy 生效、provider 可识别、未授权路由拒绝、未知 ID fallback 可被 mock 明确识别。插件目录显示不等于真实委派通过。
5. 检查本机 Kimi 真实 provider/model ID。GLM 或其他模型只有在本机已配置且模型目录实际可选时才加入；未配置不凑数，不假设名称等于服务能力。先以 Kimi 为首个真实委派目标。
6. 真实跨模型调用仅使用本任务批准的合成文本任务，不使用正式剧本、未公开企划或私有素材。每次串行、限制输入/输出 token，记录父模型、目标模型、child 实际 route、`result.model`、fallback、child ID、stopReason、usage、实际费用、耗时和原始结果。先做一条最小委派，再根据成功与剩余预算决定是否追加最多 2 条稳定性任务。
7. 负例：未授权 route 不应启动 child；provider 未配置应明确拒绝；unknown ID fallback 必须可见并判失败；child 失败/超时/取消不得自动重复派单；返回 route 必须与目标 provider/model 一致；插件不得改变主会话默认模型或全局配置。
8. 全部请求串行。不得并发、质量重抽、自动 reviewer、自动升级模型、自动重试（仅明确瞬态错误且确认请求未成功/未扣费、仍有预算预留时，最多一次）。状态不明先核账，不得盲目重发。
9. 插件通过后可保留在隔离 profile，但默认关闭自动生产；不更改 M22 单模型基准设置，基准试验必须关闭 delegate。若失败，卸载测试 profile 中插件并记录回滚结果。
10. 本轮不测试、不安装、不研究 dsh-team-router；不创建 0.2.3-alpha.3 sandbox。

## 3. 预算门禁（作者已批准）

作者于 2026-12-05 明确批准本轮 **USD 5.00 总上限**，现在该额度只用于 dsh-model-router 的合成任务跨模型实测。不存在 Team Router 费用，也不得将预算转用于其他插件或其他实验。

- 已结算费用 + 未决请求预留 + 本次请求最坏成本必须始终 <= USD 5.00。
- 每次付费请求前，必须核实实际 provider/model ID、官方有效费率及输入/输出/缓存/推理计费方式、token 上限和本次最坏成本；先预留，再请求。
- 费率、token 上限、usage 或请求状态未知，或者无法证明最坏成本不超过剩余额度时，不发请求。
- 顺序执行、每次一个合成任务；禁止并发、自动充值、自动续费、质量重抽和超预算请求。
- 只有明确瞬态错误且核实此前请求未成功/未扣费，最多允许重试一次。
- 到达或可能超过 USD 5.00、出现意外扣费或账单无法核实时，立即停止所有 M22-R 付费调用。
- 该审批不覆盖 M22 单模型 R0/R1/R2/R3、正式剧本/分镜生产或其他项目；那些任务的预算仍按各自审批执行。

初始登记已结算 USD 0.00、未决预留 USD 0.00；这只是账本初始值，不表示调用免费或测试已完成。

## 4. 分级验收与交付

按 A 静态审查 → B mock → C 本机安装/配置 → D 真实跨模型委派 → E 小规模串行稳定性验证分级，不可越级。报告每级 host/profile/provider/model、配置、任务、目标与实际 route、fallback、usage/费用、耗时、证据和问题。

基础实机通过必须同时满足：
- DSH 0.2.2-rc.5 上插件真实加载，delegate 工具可用；
- DeepSeek 父 Agent 明确发起委派，至少一条 Kimi 真实跨模型请求成功；
- 返回 route/provider/model 与目标一致，`fallback=false`；
- 未授权、provider 不存在、unknown fallback 等负例正确；
- 不影响主会话默认模型，不产生未授权重复调用；
- 全部费用在 USD 5.00 总上限内。

如 GLM 已配置且费率与剩余预算允许，可加测一条；否则明确标注未测。稳定性测试最多追加 2 条小型串行合成任务，不测并行。

最终报告：`docs/macos/deepseek/M22_router_plugin_trial.md`，包含安装/卸载回滚、真实版本、provider 映射（不含 secret）、截图/日志、真实请求与账单/usage 回执、费用累计、失败情况、MyGal 使用建议。分支 `feature/m22-dsh-eval`，不合并 main，不上传密钥、正式企划、未批准素材或私人配置。
