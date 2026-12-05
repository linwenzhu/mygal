# R3 回滚

安全窗口内退出 Desktop 后：
```sh
# 1) 移除 managed 配置行（保留无关配置）
/usr/bin/ruby <R3_PKG>/config/render-patch.rb remove "$HOME/.dsh/profiles/desktop/cordis.patch.yml" > /tmp/patch.next
mv /tmp/patch.next "$HOME/.dsh/profiles/desktop/cordis.patch.yml"
# 2) 卸载插件
dsh plugin --profile desktop remove mygal-desktop-model-router
```
或用安装前快照 `.local/m22/prod-r3-backup/{package.json,cordis.patch.yml,pnpm-lock.yaml}` 恢复；生产默认模型/Provider 不变。安装/启用阶段 0 模型请求。
