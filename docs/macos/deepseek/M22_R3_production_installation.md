# M22-R3-D · 生产 Desktop Model Router 安装与作者使用交接

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `0417c22` · DSH Desktop `0.2.2-rc.5` · 仅 Model Router（未安装/研究 Team Router）

## 结论

**已按作者明确授权，在作者日常 Desktop profile 安装并启用 Codex R3 生产包 `mygal-desktop-model-router` v0.3.0；普通聊天未被全局 veto，插件默认仅在用户显式写下 `@mygal-route ...` 时开放一次子任务。安装/启用阶段 0 模型请求、0 费用。**

真实跨模型派单已由作者在 2026-12-05 18:04 主动执行并确认成功（Kimi 实际返回，fallback=false）；Provider 实际账单/请求身份仍需核对，专项 USD 5 仍不等于日常消费授权。

> 管理审阅状态：R3 Codex 交付提交 `6cf18c7` 已出现在 `feature/m22-router-codex`，但 `origin/main` 尚未见 ChatGPT 的 R3 审阅完成提交。作者已明确授权生产安装，本次仅在隔离验证全部通过后安装；若管理审阅要求不同版本，可用本文回滚。

## 1. R3 固定包独立验证

- 固定检出：`6cf18c7551ac90780ff9acb9b52534e5b4fd94f2`；包 `mygal-desktop-model-router` v0.3.0，MIT，工具 `mygal_model_delegate`。
- `check.sh` 通过；**23/23** R3 单元测试、**3/3** 配置测试、**11/11** rc.5 Host smoke 全部通过（一次性空白 DSH home；真实模型/Provider 请求 0）。
- 安装后 `lib/index.mjs` 与固定包逐字节一致：`c05ad85e550c7db69cb35eaba92d72cd57b30991f4fb9d81de765f4555345039`。
- 生产安装方式：官方 `plugin_manager install_bundle`（`file:<fixed package>`），应用成功；插件条目 `include:mygal-desktop-model-router` 已 active。
- 启用配置：R3 自带 `render-patch.rb enable` 写入唯一的 managed row（parent `deepseek-official/deepseek-flash`；children `kimi-custom/kimi-k3.1-pro`、`glm-custom/glm-5.3`（R4 已修正为 `glm-5.4`）），HMR 生效，无需重启；profile diff 仅包含 R3 依赖、bundle 与 managed row，未改 Provider、默认模型、其他插件。
- 普通聊天仍使用原 DeepSeek 路由；生产包**没有**全局 `llm/stream` veto；不自动派单、不并发/递归/重试/自动 reviewer。

## 2. 作者 GUI 授权与当前状态

- 当前实际 UI 的模型选择入口是 **设置 → 子智能体设置**（`ui-settings-subagent`，英文 Settings → Subagent），不是插件页；插件启用状态可在 **Plugins** 页查看。
- 非敏感配置核对：生产 profile 已有 `subagent-model-selection-settings.allowedModels`，包含作者配置的：
  - `kimi-custom/kimi-k3.1-pro`
  - `glm-custom/glm-5.4`
  - `deepseek-official/deepseek-flash`
  - `deepseek-official/deepseek-v4-pro`
- 因此 Kimi 路由已在生产 profile 的可选目录中；**新 Session** 才会写入该 policy。作者可在实际 UI 再核对/勾选 `kimi-custom/kimi-k3.1-pro`（本轮不自动发 prompt 来验证）。
- 若模型选择页没有 Kimi：确认是否在 **日常 Desktop** 的 Settings/子智能体设置，而不是隔离 Web；生产 profile 的 provider 配置来自作者已有配置，Agent 未复制/读取 key。

## 3. 作者使用方式（明确、手动、逐次）

在需要让 Kimi 执行一个明确子任务时，在该条消息首行写：

```text
@mygal-route kimi-custom kimi-k3.1-pro
请用两句话给这个虚构海边悬疑故事提两个标题。
```

- 第一行两个值是实际 Provider ID 与 Model ID；正文是允许发给 Kimi 的全部任务文本。
- 插件只处理这一次明确委派；不会根据普通聊天自动选择模型、不会自动追加 reviewer/重试/并发。
- GLM 只有在作者需要且实际可用时，才写 `@mygal-route glm-custom glm-5.4`（R4 已把 managed row 修正为 GUI allowlist 的 5.4；账号可用性仍未验证）。
- 费用与数据提示：Kimi/GLM 请求使用作者正常账户计费，任务正文会发送给对应 Provider；不要发送正式企划、私密素材、完整会话或未批准内容。USD 5 专项预算不覆盖日常生产对话。

## 4. 证据与状态

- 安装/启用：0 模型推理请求、0 Provider 元数据请求；当前生产会话继续正常运行，无全局 stream veto。
- 真实跨模型：作者已在 18:04 发起并成功返回；child `fd39e3d8…` 的请求/响应 provider/model 为 `kimi-custom/kimi-k3.1-pro`，fallback=false，responseId 已记录；Provider 账单/请求 ID 仍待核对。
- 专项 USD 5：已结算 0.00；未决 0.00；仍不视为可用消费额度；R1 一次非推理 `/models` 计费 unknown 继续挂账。
- 隔离 R2 测试 Web 已停止；隔离 profile/证据保留，不删除。

## 5. 回滚

安全窗口内退出 Desktop 后：

```sh
# 移除 R3 managed 配置行
/usr/bin/ruby <R3_PKG>/config/render-patch.rb remove "$HOME/.dsh/profiles/desktop/cordis.patch.yml" > /tmp/r3-patch.next
mv /tmp/r3-patch.next "$HOME/.dsh/profiles/desktop/cordis.patch.yml"

# 卸载包
dsh plugin --profile desktop remove mygal-desktop-model-router
```

安装前非敏感快照保留在本地 `.local/m22/prod-r3-backup/`（package.json、cordis.patch.yml、pnpm-lock.yaml）；失败时按快照恢复。插件禁用也可用 R3 `desktop-disable.yml` managed row。回滚不删除作者已有的 Provider/子智能体授权配置。

## 6. 阻塞与限制

| 项 | 状态 |
| --- | --- |
| 安装/启用/回滚 | 完成（生产 profile，审计 diff 仅 R3 行） |
| 普通聊天不受影响 | 当前会话正常；R3 smoke 已验证 mock 路径不变 |
| GUI 精确 allowlist | 生产 profile 已有 Kimi 配置；新 Session 实际 policy 仍未发送 prompt 验证 |
| 真实首次 Kimi 委派 | **已由作者主动执行成功**（18:04，child `fd39e3d8…`，fallback=false）；Provider 账单/请求 ID 未核 |
| Provider 实际身份/usage/账单 | 未验证；childId/route 需实际派单后核对 |
| 专项父子费用上界 | 未证；USD 5 付费门禁仍 blocked |

- 未上传 key/token/完整配置/私密对话；未安装 Team Router；未合并 main。

## 7. 作者实际委派检测（2026-12-05 16:47）

自动扫描本机 DSH 会话日志（只读技术字段，不读取/上传完整私密内容）发现：

### 已成功调用 Kimi 的会话

- 父 Session：`8dbe0ec0-38e9-4bab-b083-868523f8d61b`
  （workspace: `~/Documents/deepseek-harness/default-workspace`）
- 工具：`mygal_model_delegate`，参数 `{"provider":"kimi-custom","model":"kimi-k3.1-pro"}`
- 返回：`status=completed`、`hostChildRoute=kimi-custom/kimi-k3.1-pro`、`fallback=false`、`stopReason=completed`、`cleanup=disposed`
- child Session：`940d21a5-8e9f-417a-8fff-1ec8f65fe63d`
- child 请求配置：`provider=kimi-custom, model=kimi-k3.1-pro, maxTokens=2048`
- child 返回来源：`pi-ai provider=kimi-custom model=kimi-k3.1-pro responseId=chatcmpl-6b13ce796a4f9a6ca32b59c8`
- usage：input 207 / output 402 / total 1633 / cache write 1024
- 结论：**Kimi 实际被调用并返回内容**（output 为合成故事标题）；`providerReturnedIdentity`/`providerRequestId` 在工具回执里仍是 unknown，实际账单未核对。

### 未调用 Kimi 的会话

- Session：`2c9037ba-7cc4-462a-877c-9bc75a46d732`（workspace: `~/Projects/mygal`，标题“虚构海边悬疑故事标题”）
- 该 Session 的请求工具列表中**没有** `mygal_model_delegate`；模型只调用了 `list_subagent_models(kimi-custom)` 得到“不被允许”，然后自行回答。
- 这是 DSH **原生 subagent 路由授权**提示，不等于 Model Router 的 `delegate`；该 Session 也没有 R3 条件工具，因此没有委派。
- 最可能原因：该 Session 创建/工具注册快照早于 R3 插件激活，或不是启用后的全新 Session。**请在该 workspace 新建 Session**，确保父模型为 `deepseek-official/deepseek-flash`、设置 → 子智能体设置中允许 `kimi-custom/kimi-k3.1-pro`，再以 `@mygal-route` 首行发送。

证据：`evaluations/m22/evidence/router-r3-production/author-delegation-check.json`。

## 8. 最新作者测试确认（2026-12-05 18:04）

作者“已测试”后的自动日志核对：

- 父 Session：`31f792bd-7314-41ea-aeec-5992e74b5774`（workspace `~/Projects/mygal`，标题“为海边悬疑故事起标题”）
- 创建/运行时间：18:04:23–18:04:52
- 该 Session **有** `mygal_model_delegate` 工具，且有精确 session policy。
- 调用参数：`kimi-custom / kimi-k3.1-pro`
- 结果：`status=completed`、`hostChildRoute=kimi-custom/kimi-k3.1-pro`、`fallback=false`、`stopReason=completed`、`cleanup=disposed`
- child Session：`fd39e3d8-e72e-4b52-aa73-0d73bb77e405`
- child 请求：`provider=kimi-custom, model=kimi-k3.1-pro, maxTokens=2048`，context 1,048,576
- child 响应：`pi-ai provider=kimi-custom model=kimi-k3.1-pro`，`responseId=chatcmpl-6b13e1ba05762e9281f9cfbc`，`stopReason=stop`
- usage：input 202 / output 435 / total 1661 / cache write 1024
- 结论：**新版 Session 的 Kimi 委派已实际成功**；旧 Session `2c9037ba` 只是创建于插件启用前，不含 delegate 工具。

Provider 实际请求 ID/计费仍 unknown；本次属于作者正常账户使用，USD 5 专项预算未用于此。证据：`evaluations/m22/evidence/router-r3-production/author-delegation-check.json`。

## 9. 生产实际调用审计（2026-12-05 18:10）

- 共发现 **2 次显式 Kimi 委派成功**，时间 16:42 与 18:04；两次均：
  - 父工具 `mygal_model_delegate`，参数 `kimi-custom/kimi-k3.1-pro`
  - `hostChildRoute=kimi-custom/kimi-k3.1-pro`，`fallback=false`，`status=completed`
  - child 实际请求/响应 provider/model 均为 `kimi-custom/kimi-k3.1-pro`
  - responseId 分别为 `chatcmpl-6b13ce…`、`chatcmpl-6b13e1…`
- 未发现无 `@mygal-route` 显式标记的自动 child 会话；普通会话不受影响。
- 旧失败会话 `2c9037ba` 确认为插件启用前的旧 Session，无 delegate 工具。
- 费用：两次 Kimi child usage 分别约 1,633/1,661 total tokens；按官方费率估算合计约 **USD 0.0133**，父 DeepSeek 约 **USD 0.0031**，仅估算、**不是账单**。Provider request ID/账单/币种仍 unknown；USD 5 专项额度未使用，本次为作者正常账户调用。
- 证据：`evaluations/m22/evidence/router-r3-production/post-install-audit.json`。

## 10. 费用核验状态（必须明确：未完成）

- 已完成：两次 Kimi child 的 usage（tokens/缓存写）、父 DeepSeek usage、官方费率页面读取、按费率计算的**估算**（Kimi 两公约 $0.0133，父 DeepSeek 约 $0.0031，合计约 $0.0164，仅估算）。
- **未完成**：Provider 实际账单金额、请求 ID 对账、币种、缓存/推理实际计费口径、账号余额/限额、R1 一次 `/models` 是否收费。
- 因此当前验收不能写“费用核验通过”：R3 状态应为 **production install/real delegation 技术通过，费用核验 partial/未完成**。
- 原因：Agent 无权访问作者账户的 Provider 账单/用量页面，且不能读取/打印 API Key；仅用 token×官方费率不能替代实际扣费。
- 关闭条件：作者提供 Kimi Platform（Moonshot，不是 BigModel）在 2026-12-05 16:42、18:04 两次 `kimi-k3.1-pro` 调用的用量/账单导出（或官方 usage API 结果），并提供对应 DeepSeek 父调用账单；据此核对 request ID、币种与实收金额。
- 这两次是作者正常账户调用；USD 5 专项预算未使用。

证据：`evaluations/m22/evidence/router-r3-production/install.json` 的 `cost_verification` 字段。
