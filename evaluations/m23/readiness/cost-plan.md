# M23 成本计划（未批准）

- 新增预算：**0 USD**；未获本轮创作评测批准。
- 计划：3 模型 × 2 题 = 6 首稿；每题一次生成，不审稿、不修订、不重抽。
- M23 固定题包 cap（需由实际 runner 强制，不能只写在 prompt）：input 32,768 / output 4,096 tokens，1 请求/样本，retry=0。
- 官方费率：DeepSeek Flash peak cache-miss input $0.30/M、output $1.20/M（off-peak 减半）；Kimi K3.1 Pro input $2/M、output $10/M、cache-write 5m $2/M。GLM-5.4 官方费率未取得，unknown。
- 粗算（仅 token；不是账单）：DeepSeek 2 题约 $0.0295；Kimi 2 题约 $0.2130；4 题小计约 $0.2425；加 25% 标题/元数据/瞬态预留约 $0.3031。GLM 2 题无法计算。
- 不能给出 6 题总预算，直到 GLM 官方费率/缓存/推理口径、账号硬限额、标题/元数据请求费用、R1 未决 /models 计费明确。
- 需要作者批准的是：**最多 6 首稿 + 标题/元数据/一次瞬态重试的最坏上界**；实际费用以 provider 账单为准，usage 估算单列。
- 单模型评测必须与 R3 Router 隔离：关闭/绕过 delegate，禁止 `@mygal-route`，每模型独立新 Session，父模型不参与改写。
