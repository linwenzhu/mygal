# M22-R2-D · Host 安装、隔离注册与作者 GUI 交接

2026-12-05 · 分支 `feature/m22-dsh-eval` · 基线 `075c335` · 仅 Model Router；Team Router 未安装/未测试/未研究

## 结论

**阶段 A 完成；Codex R2 固定候选包已在隔离 profile 实际安装并完成真实 Host 工具注册观察；测试 Web 已保持运行供作者 GUI 授权。阶段 D 真实 Kimi 试次仍未执行，付费仍 blocked。**

| 阶段 | 状态 |
| --- | --- |
| A Host/隔离/费率/零费用准备 | **完成** |
| B R2 严格插件安装 | **完成（隔离 profile）**：候选固定提交 `3ca76f7`；原版未安装；生产 profile 未动 |
| C 作者 GUI 授权 | **就绪并请求作者操作**：测试 Web `127.0.0.1:54674`；只勾 Kimi 精确路由 |
| D 首次 Kimi 试次 | **未执行**：缺账号硬限额/余额/账单、父/子全链可强制 cap 与 ChatGPT 明确调度 |

> 审阅状态说明：Codex R2 交付提交 `3ca76f7b7bab416fd75d125310ba7debd7640101` 已出现在 `feature/m22-router-codex`；截至本次检查，`origin/main` 尚未发布 ChatGPT 的 R2 审阅完成提交。按“固定交付后隔离零调用安装”执行，仅限 `m22-router-test`，未请求作者授权之外的付费操作；若管理审阅要求不同版本，可立即卸载回滚，生产 Desktop 不受影响。

## 1. R2 固定包独立验证与安装

- 从固定提交检出：`3ca76f7b7bab416fd75d125310ba7debd7640101`；包 `mygal-m22-strict-router` v0.2.0，MIT，Host-only，工具名 `mygal_strict_delegate`。
- 离线测试：`build.sh --check` 通过；**18/18 R2 单元测试通过**；rc.5 Host smoke **7/7 PASS**（安装字节一致、隔离注册观察、live policy 授权、stream/prepared stream 拒绝、禁用/卸载回滚）。
- 官方 CLI 安装到隔离 profile：
  `dsh plugin --profile m22-router-test add file:<fixed checkout> --offline --ignore-scripts`
- `--dump-config` 确认 bundle 与配置：
  - parent `deepseek-official/deepseek-flash`
  - trialChild `kimi-custom/kimi-k3.1-pro`
  - GLM `glm-custom/glm-5.3` 仅保留可选配置，不进入首试
- 安装后 `lib/index.mjs` 与固定检出逐字节一致：
  `6d7d67a3555b52d45e52e993046340f2e574b45c68c16839ef5363ee9121976b`；package.json `3380c773…`。
- **真实 Host 注册证据**：隔离 Web 启动时控制台观察项输出
  `{"check":"mygal-m22-verify-registry","registered":true,"originalPresent":false}`；原版 `delegate` 不存在，严格工具注册成功。未通过发送 prompt 验证。
- 本轮 R2 安装/启动 **模型推理请求 0**；日志未出现 Provider 模型列表请求；无 child spawn、无 real cross-model。

## 2. 作者 GUI 授权交接（已就绪）

- 环境：隔离 profile **`m22-router-test`**，不是日常 Desktop；生产 profile 未改动。
- 测试 Web 已运行：`http://127.0.0.1:54674/`（本机）。
- 登录 token 完整 URL 仅存在本机权限 600 文件 `.local/m22/router-r2-host/author-url.txt`，不在 Git/本报告/聊天中发送。
- 操作：
  1. 本机打开上述 URL（可用 `open "$(cat .local/m22/router-r2-host/author-url.txt)"`）。
  2. 按实际 UI 进入 **Plugins → Subagent → Model selection**（具体层级以实际界面为准）。
  3. 只勾选精确路由 `kimi-custom` / `kimi-k3.1-pro`；若 UI 明确要求父路由同时勾选，再勾 `deepseek-official` / `deepseek-flash`。不要勾 GLM。
  4. 保存后**不要发送 prompt**；仅在能确认新 Session 不自动推理时创建新 Session 使 policy 生效。
  5. 回复“授权完成”；异常则关闭测试 Web 并告知。
- 授权只表示路由可选，不等于费用批准；首次真实试次仍需单独调度与费用/上限证明。
- 若测试 Web 停止，可运行本机 `.local/m22/router-r2-host/start-web.sh` 恢复（脚本不含 token）。

## 3. 费率与付费门禁

- DeepSeek 官方（USD/1M，off-peak/peak）：flash cache-hit 0.003/0.006、cache-miss input 0.15/0.30、output 0.60/1.20；v4-pro 0.022/0.044、0.66/1.32、1.98/3.96。来源：https://api-docs.deepseek.com/quick_start/pricing/ 。
- Kimi 官方（USD/1M）：`kimi-k3.1-pro` input 2.00、output 10.00、cached input 0.20、5m write 2.00、1h write 4.00；context 1,048,576。来源：https://platform.kimi.ai/docs/pricing/chat 。
- GLM：官方费率未取到，unknown；本轮不扩展。
- 仍缺：账号实际余额/硬限额、官方账单与 request ID 关联、父首次请求/父工具循环/子请求/重试的可强制 cap。上游/严格包自身不能把所有收费路径封顶，因此**不能证明父子全链最坏成本 ≤ USD 5.00**；阶段 D 保持 blocked。
- 预算：总额 5.00 USD；本轮已结算 0.00；未决预留 0.00；R1 有一次非推理 `/models` 请求计费 unknown，需在付费前核清，不能以“历史 0”当实时余额。
- 拟首试（仅计划，不执行）：父 flash 最多 2 次请求、子 Kimi 1 次、重试/并发/递归/自动 reviewer 0；固定合成短提示；所有费用路径冻结后才申请调度。

## 4. 回滚

- 测试 Web 可停止；保留包时可用 `--patch config/disable.yml` 禁用（注册观察应转 false）。
- 卸载：`dsh plugin --profile m22-router-test remove mygal-m22-strict-router`；重启后观察严格工具消失、原版 `delegate` 不出现。
- 恢复隔离 profile 非敏感快照；生产 Desktop profile 哈希未变；不删除/覆盖既有 R1 证据。
- 若管理审阅要求不同版本，按上述卸载并重新安装审阅版。

## 5. 交付与阻塞

- 证据：`evaluations/m22/evidence/router-r2-host/`（phase-a/phase-b、包哈希、安装/dump/注册日志、R2 测试/ smoke 摘要、费率、成本表、作者交接、零费用清单）。
- 当前环境：隔离 profile 已装严格包并运行测试 Web；生产 profile 干净；专项模型请求 **0**；M22-R USD 5 未消费。
- 阻塞：账号硬限额/余额/账单与全链可强制 cap；作者 GUI 授权完成；ChatGPT 明确首次试次调度。任一缺失不发送真实请求。
- 未调用 Codex 子 Agent；未安装/研究 Team Router；未合并 main；未提交 token/key/完整配置/私有 URL。

## 7. 生产 Desktop profile 尝试（作者明确授权后）与结果

- 作者明确授权“备份后修改生产 Desktop profile”，已先备份 `package.json`、`cordis.patch.yml`、`pnpm-lock.yaml` 并记录 SHA256。
- 使用官方 `plugin_manager install_bundle` 指向固定 R2 包；包依赖安装成功，但 Host 激活**失败**，包自身诊断：
  `mygal-m22-strict-router: Error: Install only in the isolated M22 Router profile.`
- 说明：严格 R2 包内置隔离 profile 守卫，**即使作者授权也不会在生产 Desktop 激活**；这不是安装命令错误。
- 已恢复 Desktop profile 三个非敏感文件到安装前 SHA256，回退新增依赖后 `node_modules` 无该包、`--dump-config` 中 `mygal-m22-strict-router` 条目为 0；运行中 plugin 列表无该工具；0 模型请求。
- 结论：GUI 授权只能在隔离 `m22-router-test` 完成。证据：`evidence/router-r2-host/production-attempt.json`。
