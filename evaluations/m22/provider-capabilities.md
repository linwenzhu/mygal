# M22 · DSH Provider 能力核实（2026-12-05，本机实测/官方安装包文档）

核实方式：本机 DSH 0.2.2-rc.5（Desktop profile）、官方安装包内文档与源码、运行中的模型路由工具。未读取任何 API Key/凭据文件内容；未发起付费请求。

## 1. DSH 支持的接入方式

| 接入方式 | 事实 | 证据 |
| --- | --- | --- |
| DeepSeek 官方 API | Settings → Models → DeepSeek 卡片填 key；key write-only，存 `$DSH_HOME/.credentials.yaml`，设置只保留凭据引用 | `docs/user/guide/providers.md` §Configure DeepSeek |
| 第三方内置 Provider | 同一页面 Add model provider → Third-party model provider，从安装目录 catalog 选 provider id；文档列出的 id 含 `anthropic`、`openai`、`moonshotai`（Kimi）、`zai`（GLM），填 key 即可，endpoint/protocol/model 列表由 catalog 提供 | `providers.md` §Add a third-party provider；本机 catalog 见 §3 |
| 自定义模型 API | Provider ID + Base URL + API 协议（`openai-completions` / `openai-responses` / `anthropic-messages` / `google-generative-ai`）+ credential + 至少一个 model；可 Fetch available models 或手填 model id | `providers.md` §Add a custom model API |
| 凭据 | `apiKeyEnv` 引用 / DSH credential store；write-only，不显示完整 key；不使用假 key/共享账户 | `providers.md`、`llm-deepseek-api-key` README |
| 推理模式 | 模型声明 reasoning levels；DeepSeek 原生 off/low/high/max；自定义 provider 可在 Model options 声明每档 API 值 | `providers.md` §Reasoning effort；本机 flash 实测 |
| 视觉输入 | 模型声明 input 含 image；DeepSeek `deepseek-flash` 默认 text+image，`deepseek-v4-pro` 默认 text-only；自定义 provider 需在 Model options 选 Image | `llm-deepseek` README；`providers.md` §Image input |
| Skill 兼容性 | Skill 是 DSH 文件系统/workflow 能力，与 provider 解耦；模型只需文本/工具调用。native load 与显式 read fallback 均可；本次 M21 已实测 `mygal-storyboard-v2` / `mygal-storyboard-review` native load | 本机 skill catalog 更新记录 |

## 2. 当前 DSH 已配置/实际可选模型

| Provider | 状态 | 实际模型 ID | 推理 | 模态 | 备注 |
| --- | --- | --- | --- | --- | --- |
| deepseek-official | **已配置**（本机唯一） | `deepseek-flash`（显示名 DeepSeek-V4.1-Flash） | off / low / high（默认）/ max | text+image | 本会话 subagent 路由允许 |
| deepseek-official | 未授权给当前会话路由 | `deepseek-v4-pro` | 同上（内置） | text-only（内置） | 安装包内置 catalog 有；`list_subagent_models` 拒绝，需作者在 GUI 选择/授权后才能实验 |
| moonshotai（Kimi） | **未配置** | unknown | unknown | unknown | catalog 只有 provider 端点/env `MOONSHOT_API_KEY`、`https://api.moonshot.ai/v1`；具体 model id 未从账号发现，禁止猜 |
| zai（GLM） | **未配置** | unknown | unknown | unknown | catalog 端点 `https://api.z.ai/api/coding/paas/v4`、env `ZAI_API_KEY`；model id 未发现 |

DeepSeek 内置额度事实（来自 `llm-deepseek` README）：flash 同时支持 text/image，pro 为 text-only；内置二者 context window 均为 1,048,576 tokens；`maxTokens` 可配置（示例 256,000）；实际以官方 model listing 为准。会话中工具未返回 context/output 限额，记为 **unknown**（未发请求验证）。

## 3. 安装目录 catalog 中的第三方 provider（仅端点事实，不等于可用）

本机 `@deepseek-ai/dsh-llm-pi-ai/src/provider-data.generated.ts` 可见：
- `moonshotai`：env `MOONSHOT_API_KEY`，base `https://api.moonshot.ai/v1`；`moonshotai-cn` base `https://api.moonshot.cn/v1`。
- `zai`：env `ZAI_API_KEY`，base `https://api.z.ai/api/coding/paas/v4`；`zai-coding-cn` base `https://open.bigmodel.cn/api/coding/paas/v4`。
- 还有 anthropic/openai 等；其 model ids 由运行时 catalog/账号发现，安装包未内嵌可核验的 Kimi/GLM 模型清单。

**结论**：不能声称 Kimi/GLM 的精确 model id、上下文、视觉、推理档或价格；必须在作者配置 key 后，用 `Fetch available models` 或一次最小请求的实际返回 ID 核实并写入本表。

## 4. 计费方式

- DSH 本身不向本机提供计费/价格接口；它只记录 usage token（输入/输出/缓存，若 provider 返回）。费用以各 provider 官方控制台账单为准。
- 本次会话按任务书默认：**新增付费预算 0**（含消耗付费余额）。未进行任何付费调用；费用写 unknown，不假设为 0。
- 计费口径需在预算审批时补：币种、缓存读/写、推理 token 是否计入输出、图片计费、失败重试是否计费、官方费率链接与查询时间。见 `cost-estimate.md`。

## 5. 未核实/限制

- Kimi/GLM 的 model id、上下文、输出上限、reasoning effort、视觉/工具能力、价格：**unknown**（未配置）。
- DeepSeek Pro 当前会话不可选：需作者在 GUI 模型选择器中启用/授权；不是模型不存在。
- 本机曾显示模型列表只有 flash；不把内置 fallback 当作账号可用证明。
- 未读取/打印任何凭据、环境变量值或完整认证文件。
