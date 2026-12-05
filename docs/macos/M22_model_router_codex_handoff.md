# M22-R · Codex 交接

- 管理基线 0905b472c5e77d69988ca81b061b3c7bf0bc06f2。
- 实际起点 cc49f356c0aa100fdef27c1ef207f2334d7772b6，在 feature/m22-router-codex 上承接专门的任务书。
- 固定插件 v0.4.0、f97a824f8ad4c5d507762a6a46874cb32a5778a8。接手时使用交付消息中的完整审查提交 SHA，交付提交可通过下方的提交定位命令获取。
- 交付包括 [审查报告](M22_model_router_codex_review.md)、[离线测试脚本与合成 fixtures](../../evaluations/m22/evidence/model-router-only/)、逐文件 SHA、完整 TAP 和 JSON 摘要。未引入新项目依赖。

## 复现

在 Git checkout 中运行。源码准备可从 GitHub 取一次指定公开版本，也可使用已有检出。Mock 运行本身没有网络权限。需要 Node.js 26 的权限模式和本机已有 node-semver，本轮使用 npm 随附的 node-semver 7.8.5。

~~~sh
git log -1 --format=%H -- docs/macos/M22_model_router_codex_review.md
mkdir -p "$scratch/model-router"
git -C "$scratch/model-router" init
git -C "$scratch/model-router" fetch --depth=1 \
  https://github.com/yunxiao11xie/dsh-model-router.git f97a824f8ad4c5d507762a6a46874cb32a5778a8
git -C "$scratch/model-router" checkout --detach FETCH_HEAD
sh evaluations/m22/evidence/model-router-only/run.sh "$scratch/model-router" \
  "$(npm root -g)/npm/node_modules/semver"
~~~

如果 npm 使用不同安装布局，把第二个参数改成现成的 node-semver 包目录。脚本先核对 Git HEAD 及跟踪文件状态，再在只读 Node 进程验证文件哈希并运行。退出 0 为全部通过。本机共 23 项通过、0 失败，真实请求 0，真实 API 费用 USD 0.00。

## DSH 后续阶段

1. 按任务书确认 rc.5 Host、当前 Web UI、隔离 profile，留存非敏感配置快照。使用 Host 本机官方安装入口固定 f97a824。单插件专项不改变默认模型和生产 profile。
2. 抄录已确认的非敏感 provider ID 与 model ID，按这对值设置目录。检查授权菜单勾选确切路由，再用新会话验证 allowlist 与 delegate 出现。未授权与缺 provider 在启动前应失败。未知 ID 的行为用 Mock 保留证据，实际付费前做精确阻断。
3. 证明 provider/网关的输入、输出、推理、缓存费率及请求上限。对父子和可能产生的工具循环逐次保守预留。费用、用量、请求状态不清时挂账，按原 child ID 与 Provider 请求 ID 查证。待指挥明确批准再启动一次最小合成委派。
4. 记录配置意图、原始返回的 fallback 与 route、子会话实际请求标识、Provider 返回身份及用量账单。检查开始/结束的默认模型、cancel 和回执后是否出现额外调用。把静态结论和真实 Host 证据分别标注。
5. 回滚在同一隔离 profile 的官方插件入口禁用并卸载本次添加的插件，恢复测试 profile 的非敏感配置快照，新建会话后确认 delegate 消失、默认模型与试验前一致。若仍有 child 或未结算请求，按原有 ID 检查并保留证据。当 Host 不支持隔离或无法确认回滚边界时中止安装。

已知风险为未知目录 ID 的派单前降级、普通文本渲染不显示 fallback、配置身份不等于实收模型、cleanup 与安全预算外置。详见审查报告。
