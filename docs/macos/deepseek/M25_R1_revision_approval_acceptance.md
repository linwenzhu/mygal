# M25-R1 · 实际失败稿额外修订复核与待批状态

2026-12-06 · 任务书 [M25-R1](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m25_r1_revision_approval.md) · Codex 固定 `e2cbf70cf6b04262d0a665bb324bf9ba1f3983fa` · DSH 基线 `228d119` · 真实模型请求 **0** · 费用 **0**

## 结论

**已接入 R1 新门禁并在真实 M 链失败稿上复现：L013 作为操作员补录的 Extra-1 已获作者批准并绑定；但 L023 被原门禁判 hard 未授权，revalidate 仍 blocked。** 批准 EXTRA-1 没有让 M 通过；没有生成/覆盖 M 终稿或分镜，没有重跑模型，S 链既有可玩版本不变。

## 1. 实际稿件复核

- 使用 `.local/m25/private` / 真实 RUN vault 的 M 链原始字节：初稿 sha `dc2c8b…`，失败候选 sha `f116e7…`，原审稿 sha `0f381d…`。
- `m25_r1.py inspect` 复现默认诊断：`unauthorized plot or prose change at SC001_L013`。
- 完整 diff 共 5 行变化：
  - L008、L039、L040：对应原审稿 RV001/RV002/RV003，属于原问题单内修改。
  - L013：审稿未列 objective 的时间矛盾，操作员补录 Extra-1，pending。
  - **L023**：原门禁判 hard unauthorized；它是额外硬阻塞，不能走 Extra-1 快速通道。
- 没有发现其他差异；旧审稿原件、3/4 召回率、旧 blocked 诊断均保留不变。

## 2. R1 案例状态

- `prepare` 已建立独立案例（`case_id fbfa94ff…`），Extra-1 绑定原稿/候选/行/前后文，`request_sha256 c5d4c3…`。
- 作者 2026-12-06 回复“全都批准”；已记录为 Extra-1 的明确批准，`decision_sha256 0a6aa53c…`。
- `revalidate` 当前：`status=blocked`、`approved_line_ids=[SC001_L013]`、`decisions Extra-1=approve`、`remaining_lines=[]`、`hard_diagnostic=SC001_L023`。
- 审批有效期至 2026-12-13；未 finalize，未产生 M 冻结终稿；L023 仍阻断。

## 3. 作者确认页

本地入口：`.local/m25-r1/作者确认页.md`（副本在 `.local/m25/author/R1-确认页.md`）。

- Extra-1：L013 `可以留下听半分钟。` → `可以留下听十秒。`；依据 facts“只同意试听十秒”与 L014/L015；只影响开场选择前的时长。
- 申请来源明确标为 `operator_backfill`，不是模型主动申请。
- 重要：即使批准 Extra-1，L023（`只剩钟声` → `只剩挂钟的滴答声`）仍是 hard 阻塞，M 链不会因此通过；不产生 M 终稿/分镜，不能宣称两链完成。
- 作者已回复“全都批准”；Extra-1 已记录并复验，但 L023 的 hard 规则不受该批准影响。

## 4. 测试与费用

- M25-R1 新增测试 + M25/M24/M21 回归：**88 passed**。
- 真实模型请求 0；无新增费用；未使用 M25 USD2、Router USD5 或 M23/M24 预算。
- 仅本地读取既有失败稿、运行 m25_r1 校验；未公开原稿/truth/映射。

## 5. 生产流程

独立审稿 → Kimi 修订（问题单内修改 + 额外问题申请）→ 独立复核/作者授权 → 事实与结构 gate → 冻结终稿 → 分镜。R1 只允许精确、最小、普通对白/旁白更正；受保护行、增删行、路线/选项/角色/结局等仍需另行任务和明确授权。Kimi 作为当前默认主笔；GLM 仅备选第二意见。

## 6. 边界与下一步

- M 链仍无终稿/分镜；S 链可玩版本保留，作者评分入口不变。
- Extra-1 已批准并复验；L023 仍 blocked，M 不通过。
- 若要让 M 通过：需另开针对 L023 的修订/授权（会涉及新模型调用/新预算）或接受 M 失败；本轮不重跑、不补分镜、不伪造结果。
- 交付：本报告；`evaluations/m25/evidence/dsh/r1-summary.json`；作者确认页。
