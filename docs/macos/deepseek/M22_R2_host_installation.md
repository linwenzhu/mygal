# M22-R2-D · Host 安装准备与 Kimi 首试前置

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `075c335` · 仅 Model Router；Team Router 未安装/未测试/未研究

## 结论

**阶段 A（不改插件的零费用准备）已完成；阶段 B 等待 ChatGPT 审阅发布的 R2 固定 SHA，因此尚未安装严格插件、未请求作者 GUI 授权、未执行任何真实模型请求。** 生产 Desktop profile 未改动；M22-R 的 USD 5.00 未被消费；专项模型推理请求 0。

| 阶段 | 状态 |
| --- | --- |
| A 并行准备（Host/隔离/模型映射/费率/零费用清单） | **完成** |
| B R2 严格插件安装（需固定 SHA） | **blocked：R2 交付未到** |
| C 作者 GUI 授权交接 | **未发出**（按任务顺序，插件未安装前不应请求） |
| D 首次 Kimi 试次 | **未执行**；当前仅准备请求/费用/停止方案 |
| 本轮真实模型请求 / 付费 | **0 / 0.00 USD** |

## 1. 隔离 Host 与操作面

- Host：`@deepseek-ai/dsh` **0.2.2-rc.5**；日常 profile `desktop` 未变。
- 隔离：复用 `m22-router-test`（官方 `web` 模板创建），当前仅 base + web bundles，无 router 依赖/插件；原版插件已卸载。
- 启动/停止（本机 help 已核实）：
  ```sh
  ELECTRON_RUN_AS_NODE=1 "$DSH_NODE_EXECUTABLE" "$DSH_INSTALL_DIR/lib/bin.js" \
    --profile m22-router-test --port <port> --no-open
  # 停止：结束该进程；测试 Web 当前停止
  ```
- Web UI 本地地址只在需要交接时按私有对话提供；token 只出现在本地启动输出，不写入 Git/聊天。默认生产 Web `127.0.0.1:54668` 未被使用。
- 回滚基线：安装前已保存非敏感 profile `package.json`/`cordis.patch.yml` 快照；生产 profile 哈希前后一致（R1 预检证据）。

## 2. 模型映射（非敏感配置，未发请求）

| 角色 | Provider | 模型 ID | 状态 |
| --- | --- | --- | --- |
| 父 | `deepseek-official` | `deepseek-flash` | 本会话可路由；官方 context 1,048,576 / max output 384K |
| 子（首试） | `kimi-custom` | `kimi-k3.1-pro` | 作者 Desktop profile 已配置（`api.moonshot.cn/v1`）；本会话 provider 未授权；账号可用性未验证 |
| 可选 | `glm-custom` | `glm-5.3` | 已配置；本轮不扩展；账号可用性/价格 unknown |

- 未读取/打印 key；凭据文件仅做“是否含对应 provider 引用”的非敏感检查：deepseek/kimi/glm 引用存在，shell 环境变量不存在。隔离 CLI 能否通过共享凭据服务解析 kimi/glm **未验证**（不发送请求无法确认）。
- 不把显示名称/上游内置目录名当成真实注册 ID；本机自定义 provider 是 `kimi-custom`/`glm-custom`。

## 3. 费率与成本

- DeepSeek 官方（USD/1M，off-peak/peak）：flash cache-hit 0.003/0.006、cache-miss input 0.15/0.30、output 0.60/1.20；v4-pro 0.022/0.044、0.66/1.32、1.98/3.96。来源：https://api-docs.deepseek.com/quick_start/pricing/ （2026-12-05）。
- Kimi 官方（USD/1M）：`kimi-k3.1-pro` input 2.00、output 10.00、cached input 0.20、5m cache write 2.00、1h 4.00；context 1,048,576。来源：https://platform.kimi.ai/docs/pricing/chat （2026-12-05）。
- GLM：官方页面未提供可提取费率，**unknown**；不阻塞 Kimi 首试，但 GLM 不进本轮真实实验。
- 硬上限：原版 router 不强制 token/费用/并发/重试；父首次请求可在 delegate 之外计费。Provider 账号余额、单请求硬限额与账单入口未由 Agent 安全访问，unknown。
- 结论：**父+子+循环+重试最坏成本无法证明 ≤ USD 5.00**；阶段 D 付费 blocked。计划中的 1 父 1 子、父 2k/1k、子 2k/1k tokens、无重试的保守示例约 **$0.026**（仅示例，不可作为可执行上限；须适配层强制）。
- R1 有一次非推理 DeepSeek `/models` 元数据请求，是否计费 unknown；记为未决，**不假设剩余额度仍是 5.00 全额**。当前账本：总额 5.00、已结算 0.00、未决金额 unknown、报告标注 blocked。

## 4. 零费用准备清单

已完成：
- [x] Host/隔离/启动停止/官方安装卸载命令核实，生产 profile 未变。
- [x] 原版插件未重装；隔离 profile 干净，无 router bundle。
- [x] 非敏感模型映射、DeepSeek/Kimi 官方费率、GLM unknown 记录。
- [x] 本轮 0 Session、0 prompt、0 模型推理请求。
- [x] 父子调用链图、最坏成本表、停止/回滚方案草案（evidence/cost-table.md）。
- [x] 作者 GUI 授权消息草案（evidence/gui-handoff-draft.md，尚未发送）。

等待项：
- [ ] ChatGPT 审阅的 R2 固定 SHA、R2_HANDOFF、安装/配置/启动/回滚命令。
- [ ] 严格适配真实 Host 挂载、工具注册、exact allowlist、未知 ID pre-spawn 负例。
- [ ] 作者 GUI 授权（安装完成、测试 Web 就绪后再发）。
- [ ] Provider 账号余额/硬限额/账单回执与父/子全链可强制 cap。
- [ ] ChatGPT 明确首次试次调度；任一缺失不发送真实请求。

## 5. 收到 R2 后的执行顺序（未执行）

1. 从固定 commit 检出 Codex R2 包，核对 `R2_HANDOFF`、源码/哈希/Host 版本；官方 CLI 安装到 `m22-router-test`，不装原版、不装生产 profile。
2. 以 `kimi-custom/kimi-k3.1-pro` 与父 `deepseek-official/deepseek-flash` 精确配置；核对 bundle/启动日志/真实工具注册；若无法在不触发推理的情况下证明，标 partial，不请求授权。
3. 测试 Web 就绪后向作者发私有 GUI 交接：隔离 profile、localhost URL（token 不入库）、实际菜单路径、只勾 Kimi 精确路由、保存不发 prompt；“授权完成/异常退出”说明。
4. 作者授权后检查实际 allowlist、Session policy、delegate 可见性；全部满足且父/子全链 cap、官方费率、账号余额/限额可证、结算+未决+本次最坏上界 ≤5 USD，才由 ChatGPT 调度一次最小合成委派。
5. 任一失败停止并保留隔离 profile/证据；不扩大 GLM、不并发/重试/重抽；不产生真实请求。

## 6. 交付与阻塞

- 证据：`evaluations/m22/evidence/router-r2-host/`（phase-a.json、deepseek/kimi/glm rates、cost-table、zero-fee-checklist、gui-handoff-draft）。
- 当前环境：隔离 profile 干净、测试 Web 停止、插件未装；生产 profile 未变；M22-R 预算未用。
- 主要阻塞：R2 固定交付未到；账号硬限额/余额/账单与可强制父/子 cap 未证；GUI/工具注册证据需 R2 安装后取得。**不伪造授权或真实调用。**
