# M22-R3 Desktop Model Router 交接

适用 DSH Desktop `0.2.2-rc.5`。包名 `mygal-desktop-model-router`，版本 `0.3.0`，工具 `mygal_model_delegate`。默认关闭，启用后仍需要作者逐条消息指定委派。生产安装交给 macOS DSH，在管理方审阅并发布固定 R3 SHA 后执行。

## 固定检出和零请求验证

```sh
set -eu
export M22_R3_SHA='<管理方发布的完整 R3 SHA>'
CHECKOUT="$(mktemp -d)/mygal"
git init "$CHECKOUT"
git -C "$CHECKOUT" fetch --depth=1 https://github.com/linwenzhu/mygal.git "$M22_R3_SHA"
git -C "$CHECKOUT" checkout --detach FETCH_HEAD
test "$(git -C "$CHECKOUT" rev-parse HEAD)" = "$M22_R3_SHA"
PKG="$CHECKOUT/evaluations/m22/router-production/host-plugin"
DSH='/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh'
test "$("$DSH" --version)" = '0.2.2-rc.5'
sh "$PKG/check.sh"
sh "$PKG/tests/run-tests.sh"
sh "$PKG/tests/run-config-tests.sh"
sh "$PKG/tests/run-rc5-smoke.sh" "$DSH"
```

测试创建一次性 DSH home。包管理在其空白 Desktop profile 实跑。真实 Host 的 Agent loop、工具、Session Query 和本地 spawn 用内存模型验证，不接触作者的账号。 [包哈希](evidence/source-lock.json)

## 安装到作者的 Desktop

使用已核实的实际 Desktop profile 目录。默认是 `~/.dsh/profiles/desktop`，有部署自定义的 DSH home 时使用其对应目录。先确认 R2 与原版的安装状态和默认模型记录。已批准的安全窗口内完全退出 Desktop，再执行下列命令。备份始终留在本机。

```sh
DESKTOP_PROFILE="${DSH_HOME:-$HOME/.dsh}/profiles/desktop"
test -d "$DESKTOP_PROFILE"
BACKUP="$(mktemp -d)"
chmod 700 "$BACKUP"
for file in package.json cordis.patch.yml pnpm-lock.yaml; do
  test -f "$DESKTOP_PROFILE/$file"
  cp -p "$DESKTOP_PROFILE/$file" "$BACKUP/$file"
done
shasum -a 256 "$BACKUP/package.json" "$BACKUP/cordis.patch.yml" "$BACKUP/pnpm-lock.yaml"
"$DSH" plugin --profile desktop list --depth 0
"$DSH" plugin --profile desktop add "file:$PKG" --offline --ignore-scripts
"$DSH" plugin --profile desktop list --depth 0
cmp "$PKG/lib/index.mjs" "$DESKTOP_PROFILE/node_modules/mygal-desktop-model-router/lib/index.mjs"
```

上述官方命令只安装本地包。它默认关闭。也可在 Desktop 的 Plugins 页面用同一个 `file:<绝对包目录>` 安装。不要用聊天 prompt 调 `plugin_manager` 做零调用检查。若原版 `delegate` 在本 profile 可用，R3 会拒绝自己的委派。由 DSH 先确认该旧包的作用和回滚范围，避免操作无关插件。 [官方 Desktop CLI](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/desktop/README.md)

## 启用及零调用确认

Desktop 关闭时，将 R3 的独立配置保存到该 profile 的 patch。脚本只生成合并后的配置，检查通过才原子替换文件。若存在独立配置的同名条目，脚本会拒绝，请在官方配置编辑器里仅更新 R3 这一行。模板不含 Provider 设置或凭据。

```sh
apply_mygal_patch() {
  patch="$DESKTOP_PROFILE/cordis.patch.yml"
  next="$(mktemp "$DESKTOP_PROFILE/.mygal-patch.XXXXXX")"
  if /usr/bin/ruby "$PKG/config/render-patch.rb" "$1" "$patch" > "$next"; then
    chmod 600 "$next"
    mv "$next" "$patch"
  else
    rm -f "$next"
    return 1
  fi
}
apply_mygal_patch enable
```

打开日常 Desktop。用 Plugins 页面查看独立包及插件行是否激活，记录现有默认模型、已有 Provider 和无启动错误的证据。普通会话不会接纳条件式工具。在零调用阶段不通过聊天验证工具可见性。若只确认了包已安装而没有运行态证据，分别记录。重启不得有未经作者请求的推理。

作者在日常 Desktop 进入实际 UI 的 **Plugins → Subagent → Model selection**，先勾 `kimi-custom` / `kimi-k3.1-pro`。只有作者想用 GLM 时才额外勾选 `glm-custom` / `glm-5.3`。父会话须使用模板中精确的 `deepseek-official` / `deepseek-flash`。设置应用到新建的非分叉会话。只有确认创建动作不会推理时，才在零调用验收期间检查新会话。作者以后主动发委派时，使用下面的纯文本格式。

```text
@mygal-route kimi-custom kimi-k3.1-pro
给这部虚构海边悬疑故事提两个章节标题。
```

首行两个值是实际 Provider ID 和 Model ID。模型显示名称和别名不会替换它们。其余正文是允许发给所选模型的全部任务文本。父模型可以执行这个条件式工具，插件不会主动派单。账户正常消费与 USD 5.00 专项分开。

## 禁用、卸载和恢复

选择安全窗口并退出 Desktop。仅暂停可执行 `apply_mygal_patch disable` 后重启。完全卸载时在同一已关闭的 profile 运行：

```sh
apply_mygal_patch remove
"$DSH" plugin --profile desktop remove mygal-desktop-model-router
"$DSH" plugin --profile desktop list --depth 0
```

若安装失败且原备份后没有其他配置改动，用原备份恢复三份文件并比较字节。若期间有其他工作，先保留当前快照，只撤销 R3 的差异。待重启后再用 Plugins 页面检查 R3 行消失、原默认路由一致及普通会话配置完整。

```sh
for file in package.json cordis.patch.yml pnpm-lock.yaml; do
  cp -p "$BACKUP/$file" "$DESKTOP_PROFILE/$file"
  cmp "$BACKUP/$file" "$DESKTOP_PROFILE/$file"
done
```

本轮仍禁止真实模型验收。专项父子费用链和真实账号限制未核实，第一次实际跨模型验收等待管理调度。 [验收报告](../../../docs/macos/M22_R3_production_router_acceptance.md)
