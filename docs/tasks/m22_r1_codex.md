# M22-R1 · Model Router 严格适配与费用证据（macOS Codex）

2026-12-05 · P0 · 本轮仅 Model Router；所有研发、测试均离线，真实 API 费用 USD 0.00。

## 固定输入与分支

- 管理任务以 main 本文件所在提交为准；实现继续在 feature/m22-router-codex，固定审查基线 46b6d782bb07fa4c4b80aa327f8479baf0395368。
- 审查报告 docs/macos/M22_model_router_codex_review.md、交接 docs/macos/M22_model_router_codex_handoff.md、23 项离线证据 evaluations/m22/evidence/model-router-only/。
- 上游 dsh-model-router v0.4.0 固定 f97a824f8ad4c5d507762a6a46874cb32a5778a8。目标 DSH 0.2.2-rc.5；实际本机版本由 DSH 确认。M22-C 账本工具固定 2e014bf9137d1f4b164fdf6c33522484790e2d13，可只读复用其设计及必要代码，不修改原分支。
- 开工先 fetch、核对 HEAD、保全未提交工作；从自己的最新分支继续，不重置/强推/合并 main。通过 git show 或独立检出读取最新管理文档。若基线后有新提交先审查差异。

## P0 研发目标

解决 MR-01/MR-02/MR-06 三项高风险，提供可复现、可回滚、能由 DSH 独立验收的最小严格适配。不得重写 Router 或凭猜测发明 DSH API。先确认真实宿主扩展接口；若某门禁不能接入宿主，在报告中标 blocked，默认拒绝真实付费执行。区分「离线守卫有效」与「真实请求路径不可绕过」。

### R1-A 严格模型路由

1. 基于固定源码设计最小、可追溯适配（优先可复用补丁/独立适配包，保留原版，注明 MIT 与修改范围）。不改变全局配置、不安装用户生产插件。
2. 只接受当前试验明确批准的真实 provider/model 精确二元组（配置用合成 ID）；拒绝未知、大小写错、空值、重复冲突、别名混淆、未授权或缺失 provider/model。未知 ID 必须在任何 spawn 前拒绝，禁止 fallback 和默认模型替代；默认配置也不能隐式启动模型。
3. 校验实际宿主可提供的模型目录与 session allowlist；若没有可核实目录接口，输出必要手工/脱敏证据与阻断路径，不声称已验证。对 cwd 使用专用隔离目录，检查越界/符号链接；不读取真实数据。
4. 将原始结构结果中请求意图、selected route、fallback、child ID、stopReason、错误与诊断可见化；不把 profile.id/route 当真实 Provider 返回身份。缺失身份或 usage 标 unknown，不凭文本自报或推断。

### R1-B 预算与去重守卫

- 单独 M22-R 账本，USD 5.00 是父模型、所有子模型、请求循环和必要重试共用总上限，不是每模型额度；不复用/污染 M22 单模型零预算账本。
- 每次可能收费请求先有审批范围、可核实官方费率及币种/换算依据、可执行 input/output/reasoning/cache 及最大请求数约束；使用保守上界与精确金额（Decimal/整数），已结算+未决预留+拟请求最坏成本 <= 5.00 USD。未验证 caps、费率、身份、调用状态即拒绝；不得把 prompt 要求短回答视为硬上限。
- 原子预留、一次一试次、稳定 trial/request 指纹、拒绝并发/重复派单；已发出或状态不明不得盲目释放预留或自动重发；按原请求/子会话 ID 对账后再结算，幂等回执。只在确认瞬态未受理/未扣费且剩余额度足够时允许显式一次重试。
- 必须说明哪些门禁由适配层真正强制、哪些只能依靠 Provider 官方硬限额/网关/Host 证据；若父 Agent 工具循环等路径绕过守卫，付费阶段判 blocked。禁止自动充值/续费、自动 reviewer、并行调用及质量重抽。

### R1-C 生命周期与交接

处理 MR-03/04/05：异常保留、取消信号、等待清理（不得吞原异常）、无服务/非法策略/缺模型失败、重复请求控制。仅在固定宿主接口确有证据时实现；未知 API 记录限制。给 DSH 一份安装/配置/校验/卸载回滚步骤及机器可读验收契约，不操作作者设备。

## 测试与验收

- Node/Python 选用现有轻量技术，依赖固定；复用原 23 项原版测试作为历史基线，新增严格适配测试；禁止执行含 Team Router 的历史探针。所有 fixture 为合成数据，运行进程无网络权限或有等价证据；不发送模型请求。
- 至少覆盖：正确自定义路由、未知 ID 零 spawn、错误 provider/model、授权失败、缺目录、非法/重复配置、身份不一致/缺失、fallback 拒绝、cwd 越界、两次并发只允许一次、重复试次拒绝、恰好 5 美元与超出 1 最小金额单位、父子成本相加、未知费率/caps/币种、异常后保留预留、幂等结算、取消/超时/清理失败。测试必须实际触发被测实现；记录通过/失败/不能覆盖的真实 Host 行为。
- 交付最小可执行适配及使用说明，置 evaluations/m22/router-strict/；报告 docs/macos/M22_R1_strict_router_acceptance.md，HANDOFF 放 evaluations/m22/router-strict/HANDOFF.md，日志、版本锁、机器摘要置该目录 evidence/。记录原版/适配版哈希、运行命令、真实请求 0、费用 0、不可绕过性未验证项。
- 不改 M21/M20、游戏核心、创作稿、其他分支、main、作者本机 DSH；不安装/测试/研究 Team Router，不调用 dsh-subagent-codex，不接触密钥。不将上游修改宣称已安装或已通过真实宿主。只提交自己分支并 push，报告固定交付 SHA。由 ChatGPT 审阅后才给 DSH 接入。
