# M23 手动执行交接（作者在新会话完成首批）

2026-12-05 · 固定任务包 Codex M23 `e098f905263a04d9aa8f88c54e3a9babfe06f5c0` · 当前分支 `feature/m22-dsh-eval` · 首批建议只跑 DeepSeek Flash + Kimi K3.1 Pro（4 篇）；GLM 先不跑

## 0. 先决条件（已就绪）

- 本地手动工作区已生成：`.local/m23/manual/`（不提交 Git；含冻结 task、case、文风/流程和 `.agents/skills`）。
- 每个目录对应一个独立新 Session：

| 目录（绝对路径） | 题 | 选择的 Provider / Model |
| --- | --- | --- |
| `/Users/Admin1/Projects/mygal/.local/m23/manual/D-W01` | W01 | `deepseek-official` / `deepseek-flash` |
| `/Users/Admin1/Projects/mygal/.local/m23/manual/K-W01` | W01 | `kimi-custom` / `kimi-k3.1-pro` |
| `/Users/Admin1/Projects/mygal/.local/m23/manual/D-W02` | W02 | `deepseek-official` / `deepseek-flash` |
| `/Users/Admin1/Projects/mygal/.local/m23/manual/K-W02` | W02 | `kimi-custom` / `kimi-k3.1-pro` |
| `G-W01` / `G-W02` | 可选 GLM | **先不要跑**；等 GLM-5.4 官方费率/账号确认 |

- 这是**单模型评测**：不要输入 `@mygal-route`，不要使用 R3 Router/delegate；R3 生产插件虽已启用，但没有该标记时不会自动委派。
- 每个 Session 只发一次；不审稿、不修订、不重抽、不人工润色。

## 0.1 重要限制（2026-12-05 复检）

- 本批是作者账户的**旁路证据**，不是官方 M23 ledger。固定 M23 工具的 `manual-plan.json` 6 个 job 仍 blocked；`init` 可建 ledger，但 `prepare`/`reserve` 拒绝生成 ticket，`import` 无法落账。
- 因此本批稿件可用于作者预览和内部比较，但不能冒充正式 M23 样本；若以后要正式评测，需要先获批预算/费率并让 runner 生成 workspace。
- 成本按实际 token 用量 × 官方费率计算；Provider 账单仍为准，usage 估算与账单分列。

## 0.2 已完成的旁路预览（2026-12-05）

DSH 已用 4 个 `subagent` 隔离会话跑完 D-W01/K-W01/D-W02/K-W02，4 篇结构/字数合规、两个 Skill 事件齐全、零工具调用；但 prompt 末尾有 subagent harness 说明，且两篇有参考段落单字差异，prompt SHA 不等于冻结 `task.md`，outputTokens 也超过 4096 cap。因此这是预览，不是官方 ledger 样本。作者匿名包在本地 `.local/m23/preview/author/`；不要把它当作正式 M23 结果。**M23-R1 管理决定已接受四篇为探索性内部样本，不要求作者重跑**；本文件仅保留作历史/GLM 参考，原严格 ledger 仍 blocked。

## 1. 每个 Session 的操作步骤

对 D-W01 / K-W01 / D-W02 / K-W02 各做一次：

1. Desktop 里 **New Session**；
2. 工作目录设为上表对应目录（必须精确到 D-W01 等）；
3. 在模型选择器里选上表 Provider/Model（不要通过 `@mygal-route` 委派）；
4. 在终端查看该目录的 `task.md`：
   ```sh
   cat /Users/Admin1/Projects/mygal/.local/m23/manual/D-W01/task.md
   ```
   `task.md` 第一行已经是 `/mygal-avg /story-short-write` 原生 Skill 指令；其余是冻结题面、case、文风/流程参考。
5. **把 `task.md` 的全部内容原样作为一条消息发送**（不要加“请评估/请修改/请解释”，不要加模型名或 @mygal-route）；
6. 等它返回一份 JSON 首稿；不要追问、不要要求重写、不要让它写文件；
7. 完成后不要手动导出；直接进行下一个 Session。
8. 四个都完成后，回复一句：`M23-D 手动执行完成：D-W01 D-W02 K-W01 K-W02`。若某个失败，写 `失败：K-W01，原因...`，保留失败记录，不重试。

> 工作目录必须是冻结目录；否则 `.agents/skills` 不会按预期被发现。首行原生 Skill 指令若被实际注入，后续 Agent 可从 Session 日志核对两个 Skill 的 `skill-invocation` 事件；不要只以“我加载了”文字为准。

## 2. 成本与停止条件

- 这是你日常账户调用，不走 USD 5 Router 专项。
- 首批 4 篇按 M23 固定 caps（input 32,768 / output 4,096 tokens/请求）估算：
  - DeepSeek Flash 2 篇约 **$0.0295**
  - Kimi K3.1 Pro 2 篇约 **$0.2130**
  - 合计约 **$0.2425**；加 25% 标题/元数据/瞬态预留约 **$0.3031**。
- 因此本批建议硬性控制在 **≤ USD 0.35**；不跑 GLM、不追加样本、不自动重试。
- 若出现异常/拒答/格式失败：保留原样，不重跑；告诉我失败项。
- 实际 Provider 账单/usage 以控制台为准；我们会在拿到后单独核对，不用估算冒充账单。

## 3. 完成后我做什么

- 自动扫描这四个 Session 日志（不要求你复制粘贴正文），核对：
  - 实际 Provider/Model、是否新 Session；
  - `mygal-avg` / `story-short-write` 两个原生 Skill 注入事件与文件 hash；
  - 是否没有 Router/delegate/工具补写；
  - 原始输出 SHA、字数/结构检查、实际 usage token。
- 按实际 token 用量 × 官方费率给出估算成本；Provider 账单单独核对，不用估算冒充账单。
- 生成旁路匿名阅读包和 0–100 总分表；映射与会话文件保存在本地 gitignore 目录，不公开；评分锁定后才揭盲、不排名。
- 不声称已进入官方 M23 ledger；正式落账需另行批准并解除 runner 门禁。
- 不会把模型名或 Provider 写进作者阅读页。

## 4. GLM 暂不执行

- GLM-5.4 已在 R4 修正生产 managed row，但账号可用性、官方费率、硬 caps 尚未核实；
- 若你之后要加 GLM，请先提供 GLM 官方费率/余额/限额信息，或明确批准一个上限；之后用 `G-W01`/`G-W02` 同样流程，最多再 2 篇。

## 5. 边界

- 仅合成虚构题材；不发送正式企划、私密聊天、未公开素材或原 M19 候选。
- 不修改任务/题目/角色/选项/长度；首稿不润色、不二次生成。
- 不提交 key、完整配置、私密映射或真实会话内容到公共 Git。
