# 配置与回执契约

## 模型清单

从 [provider-template.json](../fixtures/provider-template.json) 复制本地清单。一个 model profile 对应一次冻结设置，属性变化时新增 profile ID。id 是本地实验别名；provider 与 request_model 使用官方界面或模型列表确认的标识。accepted_return_models 只列经核对的返回别名。其余字段包括：

- status 为 pending、verified 或 mock。pending 可预览但不为真实运行发出票据。配置只能包含非敏感证据，已验证项填写能力来源 HTTPS 链接及 DSH 版本。
- context_tokens、output_tokens、max_requests 是实际可约束的上限。efforts 为实际可选值，effort 为本 profile 的已选值；temperature 若显示可固定则填十进制字符串。未知值用 null。tools、vision 分别使用 true、false 或 null。
- pricing 使用 currency、as_of、source、input、output、rates。币种单计划单一。费率为每百万 token 的十进制字符串，分别填 uncached、cache_read、cache_write、output、reasoning。零值必须有明确计价依据。input 取 includes_cache 或 excludes_cache；output 取 includes_reasoning 或 excludes_reasoning。无法证实完整费率时 pricing 为 null。
- 同设备别名可能隐藏精确模型版本。returned_model 应录供应商或官方 DSH 记录的真实标识，无字段用 null。未知返回身份不进入成功对比，避免把回退或别名猜测当成验证。

## 预算授权数据

批准后把一份仅含非敏感证据的 JSON 放入本地私有目录，再交给 init 的 --approval。字段固定为 plan_sha256、currency、total、providers、approval_ref、limits。total 与各 provider 金额使用十进制字符串。limits 为 provider 到官方控制台额度、输出限制及请求数证明的短描述。approval_ref 为可追溯到作者确认的本地记录编号。批准总额和 provider 上限必须为正，有实际账单或官方用量核对能力。M22 保存此记录的计划指纹，审批本身由执行者向作者核实。

人工启动前，通过 provider 官方限制控制该模型每请求的最大输入、输出（含单独计费推理）和同一题的最坏请求数。命令行票据中的“预留”只覆盖该评测账本；实际服务或其他会话仍可能消耗额度。无法证明上限的配置保持挂起。多币种用不同计划计算，汇率未经记录时无需折算。

## 试次回执

- backend 取 dsh 或 mock，必须与账本一致。provider、requested_model、returned_model、harness_version、effort、temperature 是实际请求/响应信息。session_id 是独立会话 ID，context 为 prepare 返回的冻结目录哈希。fresh_session 和 delegated 显式填布尔值。同模型的审稿和写作也必须使用不同会话。
- status 取 ok、refusal、permanent、transient、unknown、timeout 或 no_request。可选 failure_class 用简短枚举区分 network_before_dispatch、acceptance_unverified、format 等。正文、栈、provider 原始错误与环境信息留在本机原始事件；只送结构回执。
- request_ids 填本试次所有可归属、已核对的请求 ID。若用 provider 账单记录收费但请求 ID 不可关联，应保持 unknown。billing_currency 是账单币种。actual_cost 为 Provider 账单核实的试次总额字符串，billing_evidence 取 provider_statement 或模拟专用 mock。确知没有发出请求或已对账无计费时，用空 request_ids、actual_cost 字符串 "0"、billing_evidence 为 not_submitted。仅本地传输被拒且确认从未到达时重试。
- usage 是 input、output、cache_read、cache_write、reasoning 的整数 token 或 null。usage_format 为 provider（按清单口径）或 dsh_disjoint（此 DSH 版本的 uncached input 与总输出口径）。估算和真实费用并列；只有估算时实际费用为 unknown。一项缺失不会被当作零使用。
- tools 是逐次归一化的调用名，允许 read、list、search、write、edit、skill，实际成功数可附 tool_success_count。skill_loads 逐项用 Skill 名称加 :native 或 :read；空数组表示本次无 Skill。image_inputs 为实际入模 PNG 的 SHA-256 列表；文本题为空或省略。
- duration_ms、human_minutes 可缺省或填可见整数。output_sha256 是原样落盘产物的 SHA-256。文本题从 result.json、T05 从 scene.yaml 取；工具题另核对 output.txt 及所有文件副作用。
- 已结算回执的精确重放为幂等。增加或更正已未知的回执时，必须给出包含此前记录的全套请求 ID 和**累计**实际金额。发生重复请求 ID、过额、身份漂移或未知结算时，相应阶段必须核对账务后再继续。

## 输出与客观分数

每题的 JSON Schema 随题包发给执行端。程序同时检查跨字段和冻结事实，包括选项原文、路线、角色 ID、汉字长度与对照范围。审稿与视觉按位置和类别配对，重复命中仅计一次 TP，其余进入 FP；有效新增问题仍可人工复核。分母为零留空。T05 用固定 M21 校验器得结构结论，视觉状态为 not_run。T06 的合成帧只验证实际画面输入和基础观察。

评分 CSV 的字段延用 M19。作者为每份稿提供 0–100、严重问题有/无、可选备注。导入完整分数与揭盲是分开的命令；公开导出只包含指定聚合状态。
