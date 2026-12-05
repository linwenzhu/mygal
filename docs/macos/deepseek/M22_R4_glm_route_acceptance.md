# M22-R4 · GLM 精确路由修正与 R3 技术结项

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `9baab10` · 仅最小配置修正

## 结论

**R3 生产插件 managed row 的 GLM 子路由已由 `glm-5.3` 修正为 `glm-custom/glm-5.4`；Kimi、父 DeepSeek、默认模型、其他插件均未改。** 本次未发送任何推理请求。GLM 的实际账户可用性、价格与真实委派仍未验证，费用继续挂账。

| 项 | 状态 |
| --- | --- |
| 生产配置修正 | 完成（单一 managed row） |
| Kimi/父路由保持 | 完成（未改） |
| 插件激活 | `include:mygal-desktop-model-router` enabled/active |
| GLM 真实委派 | 未执行 |
| 实际账单/GLM 官方费率与额度 | unknown / blocked |
| 本次专项推理请求 | 0 |

## 1. 精确 ID 核对

- 生产 GUI 子智能体 allowlist：`kimi-custom/kimi-k3.1-pro`、`glm-custom/glm-5.4`、父 `deepseek-official/deepseek-flash`、`deepseek-official/deepseek-v4-pro`。
- 本机 `glm-custom` provider 的模型目录同时包含 `glm-5.3` 与 `glm-5.4`；按任务要求以 GUI/已确认配置的 **glm-5.4** 为准，不凭名称推断账号可用性。
- 插件 managed row 已修复：
  ```yaml
  parent: { provider: deepseek-official, model: deepseek-flash }
  children:
    - { provider: kimi-custom, model: kimi-k3.1-pro }
    - { provider: glm-custom, model: glm-5.4 }
  ```
- 同时修复了 managed block 把 `permission` 行误包在 markers 内的问题；`permission` 行已移出，rollback 脚本不会误删。

## 2. 验证与限制

- 生产 profile `cordis.patch.yml` 通过 Psych YAML 解析；插件行 HMR 后 active。
- 未 dump 生产组合（桌面 app 独占）；**未通过请求验证 GLM 实际路由**，也未声称 HMR 后运行时配置已生效到新 Session。
- 未读取/打印 key；未安装其他插件；未试 Team Router。
- GLM 账号可用性/费率/硬限额未知；M22-R3 时代两次 Kimi 作者调用的实际账单仍 unknown；R1 `/models` 计费 unknown。

## 3. 作者使用示例（仅在确认账号可用后）

```text
@mygal-route glm-custom glm-5.4
请用两句话为一个虚构校园故事提出两个标题。
```

- 该调用属于作者正常账户使用，不会自动执行；不是 USD 5 Model Router 专项额度。
- 若作者使用后需要核验，请提供官方控制台的脱敏 usage/账单字段（不提供 key）。

## 4. 交付/回滚

- 证据：`evaluations/m22/evidence/router-r4/r4-change.json`。
- 回滚：使用安装前/R4 前快照恢复 managed row，或把 GLM 子路由改回任务要求的目标；不恢复旧 5.3 作为生产目标。
- 未合并 main；未提交完整配置/凭据/私聊。

## 5. 费用与 R3 账单渠道纠正

- Kimi 账单渠道是 **Moonshot/Kimi Platform**，不是 BigModel；GLM 才是 Zhipu/BigModel 渠道。R3 报告中的“Kimi/BigModel”混称在此更正。
- R3 两次 Kimi 调用实际账单仍需作者从 Kimi 控制台导出/截图；估算约 $0.0164 仅为历史估算，不代替账单。
