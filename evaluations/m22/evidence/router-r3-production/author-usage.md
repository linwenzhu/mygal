# R3 生产使用说明（作者）

- 隔离 R2 测试 Web 已停止；生产 Desktop profile 已安装并启用 `mygal-desktop-model-router` v0.3.0。
- 在需要让 Kimi 执行一个明确子任务时，在消息首行写：
  `@mygal-route kimi-custom kimi-k3.1-pro`
  下一行起是允许发给 Kimi 的任务正文。插件只做一次显式子任务，不自动分流、不并发、不重试。
- 父会话保持 DeepSeek Flash；若你想用 GLM，可另写 `@mygal-route glm-custom glm-5.3`（需实际可用且你自行承担费用）。
- Kimi/GLM 请求会使用你的正常账户计费，并会把任务正文发送给对应 Provider；不要发送正式企划、私密素材或会话历史。USD 5 专项预算不等于日常消费授权。
- 实际跨模型验收尚未执行；首次使用属于你的主动操作，Agent 不自动发送请求。
