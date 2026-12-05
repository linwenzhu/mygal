# M22-R4 · GLM 精确路由修正与 R3 技术结项（macOS DSH）

2026-12-05 · P0 · 仅最小配置修正，不继续扩展 Router 工程。

## 固定基线及现状
- 执行 feature/m22-dsh-eval，基线 9baab103942702ad808b7d2d23edfb0c594367bc；生产插件固定 6cf18c7551ac90780ff9acb9b52534e5b4fd94f2，mygal-desktop-model-router v0.3.0。先 fetch 核对是否有更新，保留已提交/未提交工作。
- 阅读 docs/macos/deepseek/M22_R3_production_installation.md 与 evaluations/m22/evidence/router-r3-production/install.json。R3 生产安装、两次作者主动 Kimi 委派技术通过，实际账单核验 partial。旧 Session 无工具，使用新 Session；普通聊天无全局 veto。
- 当前插件配置 glm-custom/glm-5.3，而生产 GUI allowlist 为 glm-custom/glm-5.4。实际模型目录、账户可用性不能只凭名称推断。
- 不修改 R3 源码、默认父模型、Kimi 路由、凭据、其他插件、历史会话、生产项目或全局系统配置。不安装/研究/测试 Team Router。只改必要 managed row，保留备份，失败回滚。

## A · GLM 配置
1. 从已授权的本机非敏感配置/UI/本地目录核实 glm-custom 的实际 model ID、当前授权项及适用模型。若只能通过收费状态不明的 Provider 查询获得，先记录 blocked，不主动探测；不要读取/打印 API key。
2. 如果明确确认实际目标是 glm-5.4，备份生产 profile 相关非敏感文件，使用 R3 支持的官方/managed 配置入口，将 GLM 子路由修正到精确 glm-custom/glm-5.4。现有 Kimi 和父 DeepSeek 路由保持；不得随意替换模型或降低版本。若模板硬编码导致无法安全调整，交 Codex 最小补丁复现，不自行重写。
3. 核对 managed row、有效组合、真实注册、GUI 精确 allowlist、HMR/必要重启及原有普通聊天配置。通过无推理方式验证新 Session policy（不能保证零请求就标未验），避免旧 Session 工具快照。必要时请作者在实际 Settings → Subagent 勾选确认的 GLM 路由。不为验证而发送 prompt。
4. 输出明确的用户使用示例（在已确认 ID 后）：
```text
@mygal-route glm-custom glm-5.4
请用两句话为一个虚构校园故事提出两个标题。
```
保留现有显式 opt-in，不增加自动派单、重试、并发、审稿或新的工具权限。

## B · 验收与费用
- R4 本次 Agent 配置检查阶段真实推理请求 0。若作者主动以日常账户发起一次 GLM 使用，征得同意后只采集必要脱敏技术字段：请求/Host child route、是否 fallback、完成状态、响应 ID、usage、额外请求意图；不读私密正文，不假设服务端身份/实收费用。作者自行使用与专项评测区分，不自动替用户发请求。
- 若希望 Agent 执行专项真实 GLM 合成试次，必须先核实官方费率、账号硬限额、父子及可能标题/元数据/循环全部成本路径、R1 未决 /models 计费，并经 ChatGPT 明确放行。原 USD5 仅 Model Router 合成跨模型专项，结算+未决+保守上界≤5 USD；缺任一项停止。不需要额外重复批准原额度，但不得挪用至创作选型或生产。
- 补核 R3 两次 Kimi 作者调用的实际账单（2026-12-05 16:42、18:04，及对应父请求），若无账号授权请作者通过官方控制台查看/导出必要脱敏字段，不索取凭据或完整账单。费用估算约 $0.0164 只作为历史估算；额外 title-llm intent 不等于已发请求，核清实际回执。修正文档中 Kimi 账单渠道混称 BigModel 的问题，GLM 用其自身官方账户渠道。
- 结项状态分开写：生产配置、Kimi 真实委派、GLM 真实委派、实际账单、专项预算门禁。已证明的技术项可结项；未知费用继续挂账，不阻塞独立零费用 M23 准备。

## C · 交付
docs/macos/deepseek/M22_R4_glm_route_acceptance.md、evaluations/m22/evidence/router-r4/（脱敏配置差异/注册证据/回滚/机器摘要、若已有作者主动使用的实际证据）。记录旧/新精确 ID、固定包版本、专项请求数量、账单状态、作者下一步。只 push 自己分支；不合并 main。未批准的凭据、用户聊天、真实 Session/response ID 的完整值不新上传公共仓库，仅保留最小脱敏关联。
