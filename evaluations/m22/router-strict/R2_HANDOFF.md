# M22-R2 macOS DSH 交接

已在 DSH `0.2.2-rc.5` 的一次性空白 profile 通过官方 CLI 安装、注册、禁用和卸载测试。真实工具注册表、LLM waterfall、Session 和 Session Query 已实跑。试验中的 Agent、spawn 与 Provider adapter 为合成 fixture。付费仍阻断。日常 Desktop、既有 `m22-router-test` 和作者 GUI 未被此次 Codex 测试打开或修改。 [验收报告](../../../docs/macos/M22_R2_host_plugin_acceptance.md)

## 固定检出及一次性验证

在 ChatGPT 审阅发布完整 R2 SHA 后执行。使用新目录。命令中的 `dsh` 应是本机已确认的 rc.5 官方 CLI。若命令不在 PATH，可用 App 自带 launcher，路径见示例。

```sh
export M22_R2_SHA='<管理方发布的完整 R2 SHA>'
CHECKOUT="$(mktemp -d)/mygal"
git init "$CHECKOUT"
git -C "$CHECKOUT" fetch --depth=1 https://github.com/linwenzhu/mygal.git "$M22_R2_SHA"
git -C "$CHECKOUT" checkout --detach FETCH_HEAD
test "$(git -C "$CHECKOUT" rev-parse HEAD)" = "$M22_R2_SHA"
PKG="$CHECKOUT/evaluations/m22/router-strict/host-plugin"
DSH='/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh'
sh "$PKG/build.sh" --check
sh "$PKG/tests/run-tests.sh"
sh "$PKG/tests/run-rc5-smoke.sh" "$DSH"
```

查看 [固定包 SHA-256](evidence/r2/source-lock.json)。临时 Host smoke 自行创建空白 DSH home，用内存 Provider 替身。它不创建 Web listener。官方安装、禁用、卸载分别经实际启动检查。

## 在既有隔离 profile 安装并检查

先确认当前官方 launcher 使用的 DSH home 与 R1 隔离 profile 记录一致，确认 `m22-router-test` 的非敏感快照及进程状态。以下安装和启动均使用 `--profile m22-router-test`。避免使用 `--from-default-profile` 覆盖既有隔离目录。若原版依然安装，在该隔离 profile 先卸载原版。日常 Desktop 继续由原来配置管理。

```sh
"$DSH" --version
"$DSH" plugin --profile m22-router-test add "file:$PKG" --offline --ignore-scripts
TRIAL_ROOT="$(mktemp -d)"
TRIAL_ROOT="$(cd "$TRIAL_ROOT" && pwd -P)"
chmod 700 "$TRIAL_ROOT"
mkdir -m 700 "$TRIAL_ROOT/case-a"
sed "s|/ABSOLUTE/ISOLATED/M22-ROOT|$TRIAL_ROOT|" \
  "$PKG/config/inspection.template.yml" > "$TRIAL_ROOT/inspection.yml"
"$DSH" --profile m22-router-test --patch "$TRIAL_ROOT/inspection.yml" --dump-config |
  awk '/^- id: mygal-m22-strict-router$/ { found = 1; print } END { exit !found }'
```

模板指定 DeepSeek Flash → Kimi K3.1 Pro 的确切 ID，可登记 GLM 但首轮工具只接受 `trialChild`。当真实目录还不能安全确认时保留已有记录。启动前检查 profile 的任何自动推理、账号发现及元数据查询。R1 的 `/models` 是否收费仍待核实。只有在外部请求有隔离保障，或能确认检查不会触发实际 Provider 请求时，才继续启动隔离 Web。仅靠工具入口和 `llm/stream` veto 无法阻止更早的元数据请求。

```sh
DSH_TELEMETRY_DISABLED=1 "$DSH" --profile m22-router-test \
  --patch "$TRIAL_ROOT/inspection.yml" \
  --patch "$PKG/config/verify-registry.yml" \
  --host 127.0.0.1 --port 54672 --no-open
```

控制台的 `mygal-m22-verify-registry` 观察项应显示 `registered:true` 及 `originalPresent:false`。它只检查真实工具注册表。若日志未出现、无法确认模式、或创建 Session 可能触发请求，暂停 GUI 验收并留证。不要发 prompt 来验证注册。

安装、启动和无请求路径经 DSH 验证后，把就绪的本机测试 Web 入口私下交给作者。登录使用本机官方入口。确认实际菜单后引导作者在 **Plugins → Subagent → Model selection** 只授权 `kimi-custom/kimi-k3.1-pro`，若 UI 明确要求再同时勾选父路由。保存设置后不发消息。rc.5 在新 Agent 创建时把设置持久化为 Session policy。仅在能保证零模型请求时检查新会话的当前 policy。无法证明时，把 GUI 设置和 Session policy 分别标明。等待作者操作期间保持安全可用的隔离环境，授权并不构成付费许可。

## 停止或回滚

先到启动隔离 Web 的终端按 Ctrl-C。需要保留包但暂时停用时，下次启动加 `--patch "$PKG/config/disable.yml"`，观察注册结果为 `registered:false`。完成试验后卸载并恢复非敏感快照，只有在已确认零请求时才启动一次观察回滚。保留尚未对账的记录。

```sh
"$DSH" plugin --profile m22-router-test remove mygal-m22-strict-router
"$DSH" --profile m22-router-test --dump-config |
  awk '/^- id: mygal-m22-strict-router$/ { found = 1 } END { exit found }'
```

回滚后，真正的工具注册否定证据来自同一隔离 profile 的注册观察项。仅配置 dump 缺少条目时，记录为组合层证据。Web 链接与登录材料不进入 GitHub。

## 允许的下一步

只继续隔离安装及无模型调用的 GUI 授权。首个合成试次的真实请求上限、费率、原请求账单关联与 USD 5.00 共用额度仍待证明。当前版本的真实调用入口始终拒绝。 [最小试次与费用契约](evidence/r2/paid-trial-contract.json)
