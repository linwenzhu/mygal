# M23 零费用 dry-run（M22-C 工具）

- 运行环境：DSH 0.2.2-rc.5，M22-C 固定 `2e014bf` 工具，本地 Python/uv，mock 模式。
- 结果：`unittest` 25/25 通过；`offline_demo` 24 个模拟 job，`real_requests=0`、`real_cost=0`、视觉能力阻塞 2、确认瞬态重试 1。
- 说明：这是 M22-C 通用 mock runner 的复用验证，不是 M23 固定题包/工具的真实执行；M23 Codex 固定 SHA 未到，不能声明 M23 端到端 dry-run 通过。
- 证据：本地日志 `m22-tools-unittest.log`、`m22-offline-demo.json`（由 DSH 生成，未提交原始内容；摘要见 machine-summary）。
