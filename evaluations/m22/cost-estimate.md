# M22 · 费用与预算门禁（未批准，预算 0）

## 当前预算状态

- 任务书默认授权 **新增付费预算 = 0**（包括消耗现有付费余额）。**未发起任何真实 API 请求**。
- 没有作者对币种、额度、请求次数与上限的明确批准前，只做 dry-run/模拟/免费本地任务。
- 费用：`unknown`（不是 0）；DSH 无账单读取接口，provider usage/账单是唯一真实来源。

## 待审批表（每模型）

| Provider/Model | 币种 | 官方费率与查询时间/链接 | 缓存/输出/推理计费 | 输入/输出上限 | 计划请求数（R0+初筛+修订/失败） | 预计费用 | 单 provider 限额 | 预算硬上限 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deepseek-official/deepseek-flash | unknown | 待补（官方 pricing 页） | unknown | unknown | 0（未批准） | unknown | 0 | 0 |
| deepseek-official/deepseek-v4-pro | unknown | 待补 | unknown | unknown | 0 | unknown | 0 | 0 |
| moonshotai/Kimi（id unknown） | unknown | 待补 | unknown | unknown | 0 | unknown | 0 | 0 |
| zai/GLM（id unknown） | unknown | 待补 | unknown | unknown | 0 | unknown | 0 | 0 |

计划请求数（获批后初始轮，仅估算）：
- R0 每模型 1 次最小中文文本 + 1 次结构输出 +（如声明视觉且任务启用）1 张合成图 = 3 次/模型。
- R1 每模型 3 题（T01/T02/T03）= 3 次首轮/模型；T02 若做完整审稿流程另计 1 次独立审查 + 1 次修订。
- 失败重试上限：仅明确瞬态错误 1 次/请求，且预留费用；不因质量重抽。
- 总计上限（获批前不执行）：每模型 ≤ 8 次请求；四模型 ≤ 32 次。实际费用按 token×官方费率估算，禁止把缓存读重复计费。

## 门禁实现

- 运行前脚本必须检查 `M22_BUDGET_APPROVED=1`、单次预留、总预算；未知费率/超上限/请求状态不明 → 拒绝执行并写 blocker。
- 只允许顺序执行（每模型依次，避免并发费用/速率）；每请求记录真实 provider usage；请求状态不明确先核对 usage，不自动重试。
- 失败/拒答/格式错误保留，不算成功；人工修稿不冒充模型输出。

## 结论

四模型实验目前 **blocked on API 配置 + 预算批准**；在批准前只完成免费准备（输入、prompt、预期答案、匿名表、dry-run 校验）。
