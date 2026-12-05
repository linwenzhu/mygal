# M22-R1 Model Router 交接

交付为独立离线适配、费用账本和验收材料。DSH `0.2.2-rc.5` 接入依据来自本机包的静态检查。真实付费入口为 `blocked`，阶段 C 由 macOS DSH 在隔离 profile 单独验证。接收方使用交付消息中的完整 Git SHA。 [验收报告](../../../docs/macos/M22_R1_strict_router_acceptance.md)

## 安装并复现离线交付

在固定 MyGal 提交的独立检出中使用 Node.js 26，本次用 `v26.12.1`。适配用标准库和 Node 内置 SQLite，无需 npm 安装。目录可直接从该检出运行。Node 启用权限模式，测试只访问源码和一次性工作目录，网络及子进程权限均关闭。

```sh
sh evaluations/m22/router-strict/run-tests.sh
sh evaluations/m22/evidence/model-router-only/run.sh /absolute/path/to/pinned/model-router \
  "$(npm root -g)/npm/node_modules/semver"
python3 evaluations/m22/router-strict/probe-host-bundle.py \
  '/Applications/DeepSeek Harness.app/Contents/Resources/app.asar'
```

第二条使用已准备的干净上游检出 `f97a824f8ad4c5d507762a6a46874cb32a5778a8` 及 npm 随附的 node-semver `7.8.5`。npm 布局不同时可传入本机 node-semver 包目录。第三条只读取已安装 App 的指定代码条目，输出哈希与源码定位。三个步骤均无需启动 DSH 或触发模型请求。 [完整证据](evidence/summary.json)

下面准备一个只含合成数据的独立账本和 CLI 配置。请在固定 MyGal 检出的仓库根目录执行。

```sh
strict="$(pwd -P)/evaluations/m22/router-strict"
lab="$(mktemp -d)"
lab="$(cd "$lab" && pwd -P)"
chmod 700 "$lab"
mkdir -m 700 "$lab/trials" "$lab/trials/case-a"
node --permission --allow-fs-read="$strict" --allow-fs-write="$lab" \
  --input-type=module - "$strict" "$lab" <<'NODE'
import { writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const [, , source, lab] = process.argv
const { CHILD, config } = await import(pathToFileURL(source + '/tests/mock.mjs'))
const root = lab + '/trials'
writeFileSync(lab + '/config.json', JSON.stringify(config(root)), { mode: 0o600 })
writeFileSync(lab + '/trial.json', JSON.stringify({
  trialId: 'T-synthetic-1', ...CHILD, cwd: root + '/case-a', brief: 'Synthetic dry run.',
}), { mode: 0o600 })
NODE
router_cli() {
  node --permission --allow-fs-read="$strict" --allow-fs-read="$lab" --allow-fs-write="$lab" \
    "$strict/cli.mjs" "$@"
}
router_cli preflight "$lab/config.json" "$lab/trial.json"
router_cli status "$lab/router.sqlite"
```

`preflight` 输出合成父、子及合计最坏成本，本例合计 `5.000000000`。它不预留；真正的串行、余额检查与预留在适配器启动合成 Host 前执行。CLI 命令都不启动模型。执行测试可观察完整派单和对账。

## 账本和中断恢复

- 本试验的所有父、子、循环和必要重试应共用同一个隔离账本路径。其他 M22 实验保持独立。SQLite 上锁后一并检查已结算、未决预留与新请求上界。每个费用类别按整数纳美元独立向上取整，非 USD 用锁定的保守换算。
- 用 `status <ledger>` 找到未决 fingerprint，用 `attempt <ledger> <fingerprint>` 查看原会话和已结算请求。已知原 Provider 请求 ID 通过 `observe <ledger> <fingerprint> observation.json` 绑定。观察字段为 `role`、`provider`、`id`、`sessionId`。
- 若原离线进程确定已结束且预留仍处于 `held`，执行 `recover <ledger> <fingerprint> confirm-stopped` 转成 `unknown`。此操作保留全部预留。按原会话及已观察请求准备完整回执，再执行 `settle <ledger> receipt.json`。合成回执格式见测试 fixture。
- `settled` 表示对账完毕，重复提交相同回执幂等。只有双方最终确认瞬态未受理且零扣费才能得到 `retryable`。仍需明确设置 `retry: true`、同一试验与费用约束、不同的父会话和足够余额，只允许一次。已知越界、实收身份不一致或超上限费用结算为 `violation`，全账本冻结。
- 状态未明确或缺身份、usage、币种、原 ID 时保留 `unknown`。关闭测试后仍有未决时保留账本及回执、从新试验隔离。完全对账的纯合成临时目录可归档或移除。

[回执 fixture](tests/mock.mjs) · [机器验收契约](acceptance-contract.json)

## macOS DSH 阶段 C 安装、检查与回滚

1. 按管理任务书确认目标 Host、现有安装和默认路由。通过本机官方 UI 或当前版本 help 核实能隔离的 profile 和固定版本安装方式。保存非敏感前置快照。若无法隔离，停止安装。
2. 如需安装，在隔离 profile 的官方入口固定**原版** `f97a824f8ad4c5d507762a6a46874cb32a5778a8`，核对版本和文件 SHA-256。设置合成试验范围内经核实的精确目录二元组。通过 Plugins → Subagent → Model selection 选择允许项，在可保证零模型调用的情况下建立新会话。用管理 UI、工具注册表或非敏感日志分别记录 `host_loaded`、`delegate_available`、非敏感目录与当前 Session 授权。对可能自动触发模型的动作先停用或跳过。
3. 离线验证严格适配的错误 ID、未授权和无目录 Mock。原版已知可 fallback，真实会话禁止发送错误 ID 负例。当前交付是独立适配，暂无经过证明的严格适配 Host 挂载方式。阶段 C 同时收集后续接入所需的关键证据，包括公开可用的可信 Session policy 接口、Provider 官方 cap 和费率资料、账单关联及所有计费路径；任何缺项继续保留付费阻断。
4. 在同一隔离 profile 通过同一官方入口禁用、卸载本次新增原版插件，恢复非敏感快照。以零调用方式新建会话，核对 `delegate` 消失且默认路由与快照一致。若保留测试 profile，默认禁用插件，并保留费用或生命周期未决的记录。记录回滚实际结果。

阶段 C 的专项模型请求上限为 **0**。阶段 D/E 等待管理方审阅、真实不可绕过的父子/工具循环费用门禁及明确调度。 [macOS DSH 独立任务书](https://github.com/linwenzhu/mygal/blob/83165278d0ced9f5ccf9b4ccb5e9fc804e90aa32/docs/tasks/m22_r1_macos_dsh.md)
