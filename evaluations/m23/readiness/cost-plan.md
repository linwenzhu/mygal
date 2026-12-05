# M23 成本计划（未批准）

- 新增预算：**0 USD**；未获本轮创作评测批准。
- 计划：3 模型 × 2 题 = 6 首稿；每题一次生成，不审稿、不修订、不重抽。
- M23 固定题包 cap（需由实际 runner 强制，不能只写在 prompt）：input 32,768 / output 4,096 tokens，1 请求/样本，retry=0。
- 官方费率：DeepSeek Flash peak cache-miss input $0.30/M、output $1.20/M（off-peak 减半）；Kimi K3.1 Pro input $2/M、output $10/M、cache-write 5m $2/M。GLM-5.4 官方费率未取得，unknown。
- 粗算（仅 token；不是账单）：DeepSeek 2 题约 $0.0295；Kimi 2 题约 $0.2130；4 题小计约 $0.2425；加 25% 标题/元数据/瞬态预留约 $0.3031。GLM 2 题无法计算。
- 不能给出 6 题总预算，直到 GLM 官方费率/缓存/推理口径、账号硬限额、标题/元数据请求费用、R1 未决 /models 计费明确。
- 需要作者批准的是：**最多 6 首稿 + 标题/元数据/一次瞬态重试的最坏上界**；实际费用以 provider 账单为准，usage 估算单列。
- 单模型评测必须与 R3 Router 隔离：关闭/绕过 delegate，禁止 `@mygal-route`，每模型独立新 Session，父模型不参与改写。

## 2026-12-05 旁路预览实际 usage（估算，不是账单）

| 样本 | Provider / Model | input | output | cacheRead | cacheWrite | 估算 USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| D-W01 | deepseek-official/deepseek-flash | 10,898 | 8,267 | 10,496 | 0 | 0.016339 |
| D-W02 | deepseek-official/deepseek-flash | 10,957 | 15,019 | 10,496 | 0 | 0.024459 |
| K-W01 | kimi-custom/kimi-k3.1-pro | 6 | 7,732 | 0 | 19,456 | 0.116244 |
| K-W02 | kimi-custom/kimi-k3.1-pro | 55 | 6,767 | 9,216 | 10,240 | 0.090103 |

- 合计约 **$0.247145**：DeepSeek $0.040798（cacheRead 保守按输入价 $0.30/M）；Kimi $0.206347（input $2/M、output $10/M、cache read $0.20/M、cache write $2/M）。
- 不是 Provider 账单；不含父会话编排 token、标题/元数据请求和缓存/推理差异。4 篇均为 subagent 旁路预览，不是官方 ledger。
- 2026-12-05 GLM-5.4 连通性探针 1 次（非写作样本）：input 14,740 / output 40，主请求约 CNY 0.119；可能另有 maxTokens 64 的 title 请求，保守合计约 **CNY 0.122 / USD 0.017**。实际账单 unknown。
- 2026-12-05 GLM-5.4 batch2 两篇：G-W01 input 20,853 / output 31,015 ≈ CNY 1.035；G-W02 input 20,913 / output 32,187 ≈ CNY 1.069；合计 **CNY 2.104 / USD 0.292**；加探针 CNY 2.226 / USD 0.309。单篇均 <2 元，两篇合计略超最初 2.00 批次估算；未追加第三篇；账单 unknown。
