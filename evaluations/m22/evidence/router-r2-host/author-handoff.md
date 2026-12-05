# 作者 GUI 授权交接（M22-R2，隔离 profile）

- 使用隔离 profile `m22-router-test`，不是日常 Desktop。
- 测试 Web 已在本机运行：`http://127.0.0.1:54674/`；带登录 token 的完整 URL 仅保存在本机权限 600 的文件中，不进入本文件、GitHub 或聊天。
- 请在浏览器打开本地 URL 完成登录；菜单按实际 UI 为准：Plugins → Subagent → Model selection。
- 只勾选精确路由 `kimi-custom` / `kimi-k3.1-pro`；若 UI 要求父路由同时勾选，再勾 `deepseek-official` / `deepseek-flash`。不要勾选 GLM（本轮不扩展）。
- 保存后**不要发送任何 prompt**；只有能确认新 Session 不会自动推理时，才创建新 Session 让 policy 生效。
- 完成后回复“授权完成”；如页面异常或需要退出，关闭测试 Web 并告知，生产 Desktop profile 不受影响。
- 授权只表示可选模型，不等于费用批准；首次真实试次仍需 ChatGPT 明确调度与费用/上限证明。
