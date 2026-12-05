# M23 零费用 dry-run（M22-C 工具）

- 运行环境：DSH 0.2.2-rc.5，M22-C 固定 `2e014bf` 工具，本地 Python/uv，mock 模式。
- 结果：`unittest` 25/25 通过；`offline_demo` 24 个模拟 job，`real_requests=0`、`real_cost=0`、视觉能力阻塞 2、确认瞬态重试 1。
- 说明：这是 M22-C 通用 mock runner 的复用验证，不是 M23 固定题包/工具的真实执行；M23 Codex 固定 SHA 未到，不能声明 M23 端到端 dry-run 通过。
- 证据：本地日志 `m22-tools-unittest.log`、`m22-offline-demo.json`（由 DSH 生成，未提交原始内容；摘要见 machine-summary）。

## Codex M23 固定交付离线验证（2026-12-05）

- 固定提交：`e098f905263a04d9aa8f88c54e3a9babfe06f5c0`；W01/W02，native/read 两种 Skill 模式。
- `m23 freeze` native/read 均成功，bundle hash `8fab7037…` / `b06161ba…`。
- `m23 plan` mock + `init` + `mock`：6 个 job 全部 `ok`；manual-dsh plan 的全部真实 job 仍因 capability/pricing/caps 未证而 blocked。
- `tests/test_m23.py`：**12/12** 通过；`run-rc5-skill.sh`：**2/2 PASS**（发现两个冻结 Skill，首条内存流前注入两份完整指令，零工具调用、零模型请求）。
- 以上不是实际 M23 首稿，也没有作者评分；真实执行仍未批准/未进行。
