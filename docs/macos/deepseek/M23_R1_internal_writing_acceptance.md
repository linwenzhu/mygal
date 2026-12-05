# M23-R1 · 四篇内部创作对照接收、匿名交付与 GLM/M24 准备

2026-12-05 · 任务书 [M23-R1](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m23_r1_internal_writing.md) · 执行分支 `feature/m22-dsh-eval` · 基线 `4f8f964` · 管理入口 `8b4c65d`

## 结论

**管理已接受 D-W01/K-W01/D-W02/K-W02 四篇为第一轮探索性内部创作对照，不要求作者重跑；原严格 M23 ledger 仍为 0 票据。** 四篇的 provider/model、两个 Skill 注入事件、原始首稿、结构/字数与费用已复核；真实差异（subagent harness 后缀、两份参考单字差异、output 超 4096 cap）全部保留，未改稿、未伪造票据、未放宽账本。匿名阅读包已交付；GLM-5.4 补测已完成零费用准备并提交预算申请（CNY 2.00 级别），未获新授权，未发新请求。M24 只做既有证据核对与准备清单。

## 1. 基线与范围

- 只读 `origin/main` 的 M23-R1 任务；未 reset、强推或合并 main。
- 复用 Codex 固定题包 `e098f90`、W01/W02、source/fixture 锁、`mygal-avg`/`story-short-write` 与既有匿名工具；不改旧严格 runner/ledger。
- 未重生成四篇；未调用其他模型补写；未调用 Codex 子 Agent；未安装/改造 Router；未测试 Team Router。
- 四篇来源：本地受限目录 `.local/m23/preview/{raw,summaries,vault}/`；原稿、会话日志、映射、费用保留在 gitignored `.local/`。

## 2. 四篇复核

| 样本 | 实际路由 | 两个 Skill 事件 | 工具/委派 | 汉字/行数 | outputTokens | prompt 差异 | 结论 |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| D-W01 | `deepseek-official/deepseek-flash`，reasoning high | seq 17/18 | 0 / 0 | 727 / 56 | 8,267 | 1 个参考单字 + 364 字符 harness 后缀 | 复用，低置信 |
| K-W01 | `kimi-custom/kimi-k3.1-pro` | seq 17/18 | 0 / 0 | 727 / 32 | 7,732 | 364 字符 harness 后缀 | 复用，低置信 |
| D-W02 | `deepseek-official/deepseek-flash`，reasoning high | seq 17/18 | 0 / 0 | 697 / 69 | 15,019 | 364 字符 harness 后缀 | 复用，低置信 |
| K-W02 | `kimi-custom/kimi-k3.1-pro` | seq 17/18 | 0 / 0 | 687 / 44 | 6,767 | 1 个参考单字 + 364 字符 harness 后缀 | 复用，低置信 |

- **结构/字数**：4 篇 `screen` 全部返回 `None`；segments、choices、target 与冻结 case 一致；line id 唯一；CJK 727/727/697/687，均在 650–850。
- **Skill**：`m23 skill-proof` 4/4 通过，`mygal-avg` 与 `story-short-write` 均为完整 instruction 事件；不是“模型自称加载”。
- **父模型改写**：无。子会话只有一条 assistant 消息，父 Agent 只保存/转发原始 text，未改写、删句、清洗 JSON 或二次生成。
- **其他模型/工具**：四篇均 0 次 `tool/call`；无 delegate、Router、审稿、去 AI 味或写文件；子会话路由就是目标模型。
- **prompt 差异**：task.md 正文 2,215/2,215/2,326/2,326 字符（含尾部空行）；去尾部空行后 prompt body 2,213/2,213/2,324/2,324，harness 后缀 364 字符。K-W01 与 D-W02 正文与冻结 `task.md` 一致，D-W01 为“声画→声光”，K-W02 为“读者→作者”。prompt SHA 均不等于冻结 `task.md`，因此不能进严格 ledger。
- **output 语义**：`outputTokens` 含 reasoning 与可见文本，不等于正文汉字数；四篇均超过 4,096 的计划 cap，这不是“正文超长”，而是输出 cap 未被强制。
- **置信度**：四篇同题、同 Skill、同 case、无工具/无父改写，可作内部探索；因 harness 后缀、两处单字差异和 cap 超限，不能声称严格控制对照或官方合格票据。

## 3. 作者匿名包

- 入口：`/Users/Admin1/Projects/mygal/.local/m23/preview/author/index.html`；打开命令：
  ```sh
  open /Users/Admin1/Projects/mygal/.local/m23/preview/author/index.html
  ```
- 结构：W01/W02 各两篇，匿名编号稳定随机；`index.html`、`README.md`、`scores.csv`、`W01-input.json`、`W02-input.json`；每题稿末附选项。
- 只含匿名稿、题面、总分表和简单说明；**不含**模型/Provider、真实 Session ID、费用、来源 hash、私有映射或逐篇成本。
- 正文处理：原始 JSON 原样保存在 `.local/m23/preview/raw/`；Markdown 仅按确定性规则把 speaker ID 映射为角色名并追加选项，文本不删改、不润色。
- 评分：只填每篇 0–100 总分（两位小数以内）与可选备注；当前 `author_scored_count=0`，未揭盲、未排名、未预设模型优劣。
- 泄漏检查：对 author 目录 grep `deepseek|kimi|glm|D-W0|K-W0|provider|session|usd|cost|hash` 无命中；文件名、README、index、题面均无模型标识。

## 4. 费用记录

- 官方严格 ledger：**0 票据**；原 `manual-plan.json` 仍 blocked，未改账本。
- 已发生：**4 次预览子会话请求**；估算 **USD 0.247145**（usage × 官方费率，不是账单）。
- 不含父会话编排、标题/元数据、缓存/推理差异和 Provider 实收；实际账单 unknown。
- 已有费用不追溯认定为新预算；不挪用 USD5 Router 专项。

| 样本 | input | output | cacheRead | cacheWrite | 估算 USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| D-W01 | 10,898 | 8,267 | 10,496 | 0 | 0.016339 |
| D-W02 | 10,957 | 15,019 | 10,496 | 0 | 0.024459 |
| K-W01 | 6 | 7,732 | 0 | 19,456 | 0.116244 |
| K-W02 | 55 | 6,767 | 9,216 | 10,240 | 0.090103 |

## 5. GLM-5.4 补测准备（未执行）

- 本地配置：`glm-custom`，baseURL `https://open.bigmodel.cn/api/paas/v4`；模型 `glm-5.4`；GUI 子智能体 allowlist 与 R4 managed row 已含 `glm-custom/glm-5.4`。渠道为 Zhipu/BigModel，不是 Kimi。
- 官方资料（2026-12-05 读取）：
  - [API 定价](https://docs.bigmodel.cn/cn/guide/start/pricing.md)：GLM-5.4 1M context；输入 **8 CNY/M**、输出 **28 CNY/M**、缓存命中 **2 CNY/M**、缓存存储限时免费；按元/百万 Tokens 计费。
  - [GLM-5.4 模型页](https://docs.bigmodel.cn/cn/guide/models/glm-5.4)：Model Code `glm-5.4`；最大输出 128K；推荐 `temperature: 1`、`top_p: 0.95`、`reasoning_effort: max`；思考模式 enabled。
- 计划：W01/W02 各一次，最多 2 篇；同 Skill、同冻结题面、同写作要求；不审稿、不润色、不重试、不并发；独立 Session；若只能用 subagent，记录 harness 后缀、模型可见上下文、无父改写和 output 限制。
- 预算申请：按每篇 input 32,768 / output 16,384 tokens 的保守上界，2 篇 + 25% 标题/元数据/瞬态预留 ≈ **CNY 1.80**；申请硬上限 **CNY 2.00**（约 USD 0.28，按 7.2 汇率），不追加样本、不跑 GLM 其他题。
- 阻塞（未解决则不跑）：
  1. **账号可用性未知**：本地配置与 GUI allowlist 已有，但没有账户余额/额度/GLM-5.4 可用性的直接证据；不发收费状态不明的探测请求，需作者在控制台确认或明确放行一次最小请求。
  2. **output cap 不可证明可强制**：DSH 侧目前没有看到 `max_tokens` 配置证据；计划 cap 4,096 不能被当作硬限制，预算已按 16,384 输出保守计。
  3. 实际计费路径（reasoning 是否全部计入 output、缓存命中率、标题/元数据）与汇率仍需账单核对。
- 本任务**不授予新的付费额度**；不擅自用 USD5 Router 预算或赠送余额。获批后再跑；GLM 暂不可用不阻塞四篇阅读与阶段选型。

## 6. M24 分镜准备

已核对 M21 V2 固定 Skill/契约、编译器/校验器及 SC001/SC002 证据，另写 [M24_storyboard_preparation.md](M24_storyboard_preparation.md)。要点：

- 固定输入：SC001（47 行/7 镜/68 事件，两路线）与 SC002（35 行/11 镜/52 事件）；同一素材/演出规则；同一 V2 契约与 `m21.py check`；Ren'Py 8.6.2.26112614；strict/lint/两路线/存读档/回滚/逐句帧。
- M21 剩余限制：旧表情差分是整身/服装变化（A_SMILE 231,662 px；B_UNEASY 195,272；B_SMILE 195,283），未做作者审美、未实听音频、SC002 缺存读档、动作中间帧不足、R1-C 对照有 1 条 legacy 断言失败。
- 只做方案与既有证据核对，不生成新分镜、不启动额外模型、不改游戏代码、不提前开展 M25。

## 7. 交付与本地入口

- 本报告；`evaluations/m23/readiness/m23-r1-summary.json`；`docs/macos/deepseek/M24_storyboard_preparation.md`。
- 匿名入口：`.local/m23/preview/author/index.html`（本地，不提交 Git）。
- 私有证据：`.local/m23/preview/vault/{mapping,m23-r1-evidence,cost,limitations}.json/md`；Session ID、原始稿、映射和费用明细不上传。
- 本任务没有新增付费调用；`new_model_requests=0`，`official_ledger_count=0`，`existing_preview_count=4`，`author_scored_count=0`，GLM `prepared_not_run`。

## 8. 边界

- 不合并 main；不改旧严格 ledger/票据；不伪造 R0、费用或 session 事件。
- 不提交正文、凭据、完整 Provider 配置、真实 Session 标识；不把匿名映射与模型对照上传公开 Git。
- 作者只需打开匿名入口给总分，不需要重跑四篇或手传工程文件。
