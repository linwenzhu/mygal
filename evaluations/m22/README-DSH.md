# M22-D 使用与验收说明

本分支以 Codex M22-C 固定交付 `2e014bf9137d1f4b164fdf6c33522484790e2d13` 为祖先；Codex 工具/模板/测试/锁原样保留，DSH 只做独立验证与准备，不改核心文件。

## 已独立验证（免费离线，无 API）

- `uv run --locked --offline --project evaluations/m22 python -m unittest discover -s evaluations/m22/tests -v`：**25/25 通过**（日志 `evidence/dsh/dsh-unittest.log`）。
- `python tools/offline_demo.py`：mock 模式 24 个模拟 job 完成、real_requests=0、real_cost=0、视觉能力阻塞 2、确认瞬态重试 1（`evidence/dsh/offline-demo-dsh.json`）。
- 真实 provider 能力核实：DSH 0.2.2-rc.5 仅配置 `deepseek-official`；`deepseek-flash` 可路由（off/low/high/max，text+image）；`deepseek-v4-pro` 内置但本会话未授权；Kimi/GLM 未配置，实际 ID/推理/视觉/价格 unknown。见 `provider-capabilities.md`。
- 0 预算门禁演练：用待验证 profiles 冻结 bundle、生成 plan、初始化无审批账本；`preview` 所有 job 均 blocked，`status` charged=0、unknown_attempts=0；`prepare` 因私有工作区必须在 Git 外而拒绝。证据在 `evidence/dsh/`。
- 未发出任何真实请求；未读取/打印 key；未把 mock 说成真实；未执行 DSH headless 真实会话。

## 真实实验为何未执行

1. Kimi（moonshotai）与 GLM（zai）未配置 key；不能猜 model_id。
2. DeepSeek Pro 本会话路由未授权（需作者在 DSH GUI 选择/授权）。
3. 预算批准 = 0（含余额）；无请求次数/币种/上限批准。
4. 即使有免费额度，R0 要求的真实 DSH 单会话票据流程需要作者配置与执行端工作区确认。

## 下一步（作者授权后）

按 `plan.md` 与 Codex HANDOFF：作者在本机配置 key/启用模型并批准预算范围 → 用冻结 bundle 创建 profiles（verified、真实 capability_source、pricing、caps）→ 新 plan/ledger → 手工 DSH 会话（每模型独立、同题同输入、无 router）→ settle/metrics/blind。M21 V2 技术通过后，T05 结构对照才可用；视觉 T06 仅限真实支持图像的模型。
