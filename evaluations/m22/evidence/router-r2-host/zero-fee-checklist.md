# 零费用准备清单（R2-A）

- [x] Host 0.2.2-rc.5、desktop profile、隔离 `m22-router-test` 就绪；生产 profile 未变。
- [x] 官方 CLI 安装/卸载/启动/停止命令已从本机 help 核实；测试 Web 可启动（token 仅本地打印，不入库/聊天）。
- [x] 原版 router 已卸载，未重装到生产；隔离 profile 当前只有 base/web bundles。
- [x] 非敏感模型映射：deepseek-official/deepseek-flash；kimi-custom/kimi-k3.1-pro；glm-custom/glm-5.3（可选）。
- [x] DeepSeek/Kimi 官方费率已读取并记录；GLM 标 unknown。
- [x] 未创建 Session、未发 prompt、无模型推理请求；本轮 R2-A 0 请求。
- [ ] R2 固定 SHA/审阅交付（等待 ChatGPT）。
- [ ] R2 严格插件安装 + 真实 Host 加载/工具注册/回滚证据（等 R2）。
- [ ] 作者 GUI 授权（等插件安装与测试 Web 就绪后再请求）。
- [ ] Provider 账号余额/硬限额/账单关联（需作者安全界面或执行端授权）。
- [ ] R2 适配层强制父/子/循环/重试最坏成本上界（等 R2 验收）。
- [ ] ChatGPT 明确首次试次调度（未批准前不发送真实请求）。
