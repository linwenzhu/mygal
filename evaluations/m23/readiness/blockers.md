# M23 就绪阻塞

1. Codex M23 固定题包/工具 SHA 未交付/未审阅；当前没有 W01/W02 最终冻结题包、输入锁和 runner。
2. M23 新预算为 0；6 样本总费用不能计算（GLM-5.4 官方费率与 account caps unknown）。
3. GLM 账号可用性未验证；DeepSeek Pro 未授权，不能作为第四候选。
4. 单模型评测必须与 R3 Router 隔离；关闭 R3 managed row / 禁止显式 delegate 的方案尚未在实际评测 profile 验证。
5. 标题/元数据 LLM、缓存/推理计费、R1 未决 `/models` 请求仍可能产生额外费用；未核清前不得发请求。
6. 真实评测尚未生成任何候选；匿名阅读表只能提供模板，不能伪造样本/评分。

7. 真实执行路由限制：当前 Agent Session 的模型工具仅允许 `deepseek-official`（`list_subagent_models` 无 Kimi/GLM）；Kimi/GLM 只能由作者在 DSH GUI 新 Session/手动流程选择。M23 要求每模型独立 Session，Agent 不能通过现有 subagent 路由代跑 Kimi/GLM；不得用 R3 Router 包装冒充单模型。
8. 用户“批准继续”已记录，但未给出确切预算金额；GLM-5.4 官方费率/账号 caps 仍缺，不能开始付费首稿。
