# M22-R1-D · macOS DSH 隔离安装与零费用 Host 预检

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `21a19c62382ac34232df9170787a09dd12b07573`（保留 M22-C 祖先）· 仅执行阶段 C；D/E 真实委派未开始，专项真实模型请求 **0**

## 0. 结论（分级）

| 项 | 状态 |
| --- | --- |
| C 本机隔离安装/配置/无模型请求 | **partial** |
| 隔离 profile | **完成**（`m22-router-test`，从官方 `web` 模板创建） |
| 插件固定版本安装 | **完成**（v0.4.0，`f97a824…`，MIT；官方 CLI `dsh plugin --profile` 安装，安装后官方 `--dump-config` 可见） |
| Host 加载 | **partial**：bundle 组合与隔离 Web 启动已验证；未取得 runtime 工具注册表/GUI 证据 |
| delegate 可用 / session policy | **not verified**：当前 Preset 无浏览器/GUI 自动化能力；未创建 Session，避免触发模型请求 |
| 未知 ID 负例（真实 Host） | **not live-tested**；仅保留 Codex 离线 Mock 证据（23 项） |
| 真实跨模型请求 | **0**（`real_cross_model=false`） |
| 付费费用 | **0.00 USD**；M22-R 5.00 USD 预算未动用 |
| 回滚 | **已验证**：插件卸载、隔离配置恢复、生产 profile 哈希前后一致 |
| 生产 profile / 默认路由 | **未改动** |

## 1. Host 与隔离

- DSH `@deepseek-ai/dsh` **0.2.2-rc.5**，Desktop profile；默认 Web UI `http://127.0.0.1:54668`（本任务未使用）。
- 官方 CLI（`@deepseek-ai/dsh/lib/bin.js`）支持命名 profile 与 `--from-default-profile`；据此创建隔离 profile `m22-router-test`（来源 `web` 模板），未接触/修改 `desktop` 生产 profile。
- 隔离 Web 在 `127.0.0.1:54672` 启动成功（带 token，本地未记录明文；HTTP 401 未认证属预期）。启动仅见 Electron codesign 警告，无插件加载错误。
- 非敏感快照：桌面 profile 的 `cordis.patch.yml`/`package.json` 备份并哈希；回滚后逐字节一致（见 `rollback-check.json`）。

## 2. 插件固定安装与配置

- 上游：`yunxiao11xie/dsh-model-router` v0.4.0，commit `f97a824f8ad4c5d507762a6a46874cb32a5778a8`，MIT；本地检出后 `git rev-parse HEAD` 与要求一致。
- 安装：官方 CLI `dsh plugin --profile m22-router-test add file:<fixed checkout>`；pnpm 11.28.5（DSH 自带 runtime）成功；`package.json` 自动加入依赖与 `dsh.profile.bundles: ["dsh-model-router"]`。
- 版本/哈希：`index.js` sha256 `d48858d8dd6ce7f0b2d7cb0b4cf80d82ba21027f10d20001d70f0913ca0ec1fe`，`package.json` `65f65c1a62ef097ca8298b991ff627cb5570cd2036e70beacd09786dfbdb1c08`；与安装目录逐字节一致。
- 配置（隔离 profile，非生产）：`model-router` 显式 models 精确二元组：
  - `deepseek-flash` / `deepseek-official`（parent/default）
  - `kimi-k3.1-pro` / `kimi-custom`（首个 Kimi 目标）
  - `glm-5.3` / `glm-custom`（GLM 可选目标）
  同时加入非敏感 provider 元数据（`kimi-custom`、`glm-custom` 的 baseURL/model 列表；仅 `apiKeyEnv` 名称，不含 key）。
- `dsh --profile m22-router-test --dump-config` 显示 `model-router` 条目与上述精确配对，无重复项/语法错误；组合未出现 model-router 之外的未知插入。
- **限制**：未创建 Session，因此无法从工具注册表/会话日志确认 `delegate` 已注册、session policy 已生效。创建 Session 可能触发模型请求，按任务零请求要求停止；当前 Preset 无可用浏览器能力，无法做 GUI 勾选截图。

## 3. 模型与 Provider 映射（仅非敏感配置）

| 目标 | Provider ID | 模型 ID | 来源/状态 |
| --- | --- | --- | --- |
| 父 Agent 默认 | `deepseek-official` | `deepseek-flash` | 本会话可路由；内置 context 1,048,576，max output 384K（官方 docs）；官方价格见 §5 |
| 备选父 | `deepseek-official` | `deepseek-v4-pro` | 安装包内置 catalog；**本会话路由未授权**，账号可用性未验证 |
| Kimi 目标 | `kimi-custom` | `kimi-k3.1-pro`（以及 `kimi-k3`、`kimi-k2.6` 等） | 作者已在 Desktop profile 配置（`api.moonshot.cn/v1`）；本会话 provider 不在授权 allowlist；**实际账号可用性未验证** |
| GLM 目标 | `glm-custom` | `glm-5.3`（以及 glm-4.5/4.6/4.7/5.x 等） | 作者已配置（`open.bigmodel.cn/api/paas/v4`）；本会话未授权；**实际可用性未验证** |

- 未读取/打印 key、完整认证文件、环境变量值；未发起任何模型探测请求。
- 插件内置目录中的 `moonshot`/`zai-coding-cn` 默认 provider 不能假定适用；本预检按本机实际配置的 `kimi-custom`/`glm-custom` 覆盖，精确二元组已写入隔离配置。
- 模型能力（Kimi/GLM 视觉、工具、推理档、输出上限）未验证，不能从显示名推断。

## 4. 零费用检查与阻塞

已发生：
- 插件安装/卸载：pnpm 本地包操作（免费）。
- 隔离 Host 启动：DeepSeek `GET /models` 元数据列表加载 2 个模型（**非推理请求**；无 usage/生成；是否计费未知，按不假设免费记录）；无 Kimi/GLM 请求。
- 未创建 Session、未发送任何 prompt/模型调用；`real_model_requests=0`。

阻塞（阶段 C 无法完成 delegate 验证）：
1. 当前 Preset 无浏览器工具，无法在 Plugins → Subagent → Model selection 勾选 exact route、检查 policy/新 Session；创建 Session 又可能触发模型请求。
2. Kimi/GLM provider 不在当前 Session 授权 allowlist，无法确认实际挂载/账号可用性。
3. 上游插件无 token/cost 硬上限、无互斥/去重，未知 ID 可能 fallback 后才返回；Codex 静态审查 MR-01/02/06 指出付费前须有严格适配。
4. 官方 Kimi/GLM 费率未能从官方页面以机器可读方式核实（见 §5），无法形成父+子最坏成本上界。

## 5. 费率与硬上限可验证性

DeepSeek 官方费率（2026-12-05 读取 https://api-docs.deepseek.com/quick_start/pricing/，USD/1M tokens，off-peak/peak）：

| 模型 | cache hit | input cache miss | output |
| --- | --- | --- | --- |
| deepseek-flash | 0.003 / 0.006 | 0.15 / 0.30 | 0.60 / 1.20 |
| deepseek-v4-pro | 0.022 / 0.044 | 0.66 / 1.32 | 1.98 / 3.96 |

- Kimi/GLM：官方页面已尝试取阅（`platform.kimi.ai/docs/pricing/chat`、`open.bigmodel.cn/pricing`），但费率表未以可提取文本返回；**记 unknown，不采用第三方估算作为硬上界**。
- 上游插件本身**不强制** input/output/reasoning 上限、累计金额、并发/重复派单；父 Agent 工具循环可绕过插件预算。不能用“prompt 要求短回答”当硬上限。
- 因此“父 DeepSeek + 子 Kimi/GLM 的最坏成本 ≤ 5.00 USD”当前**无法证明**；阶段 D/E 付费保持 blocked，等待 Codex 严格适配（pre-spawn 精确匹配、原子预留、未知 fallback 拒绝）与可核实的 provider 硬限额/账单。

M22-R 账本初始：总额 5.00 USD；已结算 0.00；未决 0.00；可用 5.00。未创建真实请求票据。

## 6. 回滚

- 已执行 `dsh plugin --profile m22-router-test remove dsh-model-router`：依赖与 bundle 条目移除成功。
- 恢复隔离 profile `cordis.patch.yml` 到安装前快照；`--dump-config` 中 `model-router` 条目数为 0。
- 隔离 Web 进程已停止；隔离 profile 保留但无插件、无自定义 provider 配置。
- Desktop 生产 profile 的 `cordis.patch.yml` 与 `package.json` 回滚前后哈希一致；默认模型/全局配置未变。
- 回滚日志/哈希：`evaluations/m22/evidence/router-host-preflight/rollback-check.json`、`rollback-remove.log`。

## 7. 交付与建议

- 证据：`evaluations/m22/evidence/router-host-preflight/`（host-version、model-map、source-lock、install/web-boot 日志、plugin-config-composition、acceptance-matrix、cost-estimate、rollback-check、machine-summary；token 已脱敏，无凭据）。
- 建议：① 由 ChatGPT/Codex 先审阅严格适配 R1；② 在 DSH 有 GUI/浏览器能力或允许手工步骤时，补做 exact route allowlist、delegate 注册、未知 ID pre-spawn 负例；③ 取得 Kimi/GLM 官方费率、上下文/输出硬上限与 provider 额度证明后，才评估 5 USD 内是否可做一次最小 Kimi 委派；④ 在此之前不将插件用于生产/不发送真实请求。
- 下一阶段阻塞：R1 严格适配交付与审阅；阶段 D/E 未启动；不测试/安装/研究 Team Router（遵守范围）。
