# 作者 GUI 授权交接预告（尚未发出，等 R2 安装后）

1. 测试 Web：`http://127.0.0.1:<分配端口>/`，仅向作者当前私有对话提供；token 不入库/聊天。
2. 明确使用隔离 `m22-router-test`，不是日常 Desktop profile。
3. 菜单以实际 UI 为准：Plugins → Subagent → Model selection；只勾选 `kimi-custom/kimi-k3.1-pro`（如 UI 要求父 `deepseek-official/deepseek-flash` 同时勾选才操作）；GLM 不先开。
4. 保存后不发送 prompt；只有能证明新 Session 不会自动推理时才创建；回复“授权完成”。
5. 异常/需要退出：关闭测试 Web；按 HANDOFF 回滚隔离 profile。生产 profile 不动。
