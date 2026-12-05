# M22 R0/R1 执行计划（预算 0，未执行）

## 模型（固定顺序随机化，seed=20261205）
| slot | provider | 实际 model id | 状态 |
| --- | --- | --- | --- |
| M1 | deepseek-official | `deepseek-flash`（DeepSeek-V4.1-Flash） | 已配置，可被本会话 subagent 路由 |
| M2 | deepseek-official | `deepseek-v4-pro` | 内置 catalog 有；本会话路由未授权，blocked |
| M3 | moonshotai | unknown（Kimi K3.1 Pro 为候选名，未核实） | 未配置 key，blocked |
| M4 | zai | unknown（GLM-5.3 为候选名，未核实） | 未配置 key，blocked |

## 门禁
- `M22_BUDGET_APPROVED=1` 且作者确认币种/额度/次数/单 provider 上限前，不发起任何付费请求；当前预算=0。
- 每模型依次执行，不并发；相同 prompt/输入/skill/输出限制；独立新会话；不自动 router/不启子模型。
- 每请求记录：实际 provider/model、模型返回 id、usage/费用（未知写 unknown）、耗时、错误、raw/final hash、是否 Skill load/read。
- 不做质量重抽；仅明确瞬态网络错误允许 1 次预留重试，状态不明先核 usage。

## 任务
- R0 门禁：最小中文文本、结构输出、一次只读工具调用（如可用）；视觉任务只在模型声明 image 且任务启用时发 1 张合成图。当前无法执行（仅 flash 可用，且预算 0）。
- R1 初筛：T01 企划/大纲、T02 中文剧本（650–850 正文汉字）、T03 独立审稿（含预设错误）。每模型每题 1 次首轮；T02 完整审稿流程另计固定一轮审查+修订（可选，需预算）。
- 作者匿名 0–100 总分；不替作者评分、不排名。

## R2（后续，预算批准后）
- 各阶段前两名复验 T04 长上下文连续性；M21 V2 通过后 T05 分镜；支持视觉者 T06；T07 工具执行。样本小，不作普适排名。

## 当前状态
- 全部真实模型调用 blocked：Kimi/GLM 未配置；DeepSeek Pro 未授权；预算 0。已完成输入/prompt/expected/lock/成本门禁准备与 dry-run。
