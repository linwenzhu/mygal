# M25-R1 · 额外修订申请与 L023 专项验收

2026-12-06 · 任务书 [M25-R1](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m25_r1_revision_approval.md) · Codex 固定 `e2cbf70cf6b04262d0a665bb324bf9ba1f3983fa` · DSH 基线 `228d119` · 旧 R1 真实模型请求 **0** · L023 专项 1 次 Kimi 修订

## 结论

**旧 M 候选的 L013 经作者批准，但 L023 是原门禁 hard 受保护行，旧候选仍 blocked。** 作者随后开 L023 专项：新候选保留 L023 原文、只把 L013 纠正为十秒，L013 重新批准后 **finalize accepted**。M 链现在有**可阅读终稿**，但仍**没有分镜/试玩**；S 链可玩版本不变。因此不能宣布两条流水线均完成，也不能新增严格 A/B 游戏对照；原 GLM 3/4 召回率不变。

## 1. 旧候选（保留为历史）

- 初稿 sha `dc2c8b…`；旧候选 sha `f116e7…`；原审稿 sha `0f381d…`。
- 默认诊断：`unauthorized plot or prose change at SC001_L013`；hard：`SC001_L023`。
- 完整 diff 5 处：L008/L039/L040 在原审稿内；L013 操作员补录 Extra-1；L023 为 hard（`只剩钟声` → `只剩挂钟的滴答声`）。
- Extra-1 已获作者批准（`decision_sha 0a6aa53c…`），`revalidate` 为 `approved_line_ids=[L013]`、`remaining_lines=[]`、`hard=L023`、整体 blocked；未冻结。
- 旧候选未被覆盖；旧诊断、审稿指标、失败记录保留。

## 2. L023 专项（作者已批准“开l023”）

- 新 Kimi 修订只处理同一场景：**保留 L023 原文**，拒绝 RV005 的风格改写；把 L013 纠正为十秒；保留 L008/L039/L040 的审稿内修正。
- 新候选 sha `5733ef4e…`；diff 仍为 L008/L013/L039/L040，**L023 无 diff**。
- R1 新案 `case_id eaf43083…`：Extra-1 `request_sha c06d67…`；作者批准 `decision_sha 48bb1f…`；`revalidate` 为 `pending_fact_review`（L013 approved，L023 无 hard，strict 48，两路线 35/36）。
- `finalize` 返回 **accepted**；`final/frozen.yaml`、`final/reading.txt`、`final/report.json`（`semantic_review=confirmed`）已生成。
- 没有新审稿、没有 M 分镜、没有 M 试玩；旧审稿 3/4 与旧候选 blocked 原样保留。

## 3. 作者交付

- **A 可阅读**：`阅读-A.txt`，即 R1 批准的 M 终稿；**无分镜/无试玩**，不评分。
- **B 可阅读/可玩**：`阅读-B.txt` + `试玩-B.command`（S 链）；填 B 的 0–100 分。
- 不做 A/B 游戏质量胜负；M 只有阅读稿，没有 Ren'Py 演出。
- A/B 与 S/M 映射在评分锁定前不公开。

## 4. 费用

| 项 | 估算 USD |
| --- | ---: |
| 旧 R1（inspect/prepare/decide/revalidate） | 0 |
| L023 新 Kimi 修订（4 provider 响应 + 1 title） | 0.168987 |
| L023 父编排（22 responses） | 0.055962（非高峰） |
| **L023 all-in** | **0.224949**（非高峰） |
| M25 原 all-in | 0.970557（非高峰） |
| **M25 + L023** | **约 1.195506**（非高峰） |

- L023 all-in 比“预计 <$0.2”高约 12%，原因是父编排；仍远低于原 M25 USD 2.00 上限。实际 Provider 账单 unknown。
- 没有为 M 分镜、第二 reviewer 或重抽付费。

## 5. 生产流程更新

独立审稿 → Kimi 修订（问题单内修改 + 额外客观问题申请）→ 独立复核/作者授权 → 事实与结构 gate → 冻结终稿 → 分镜。受保护行/增删行/路线/选项/角色/结局不走快速通道；如 L023 这类受保护节拍，应在**新专项任务**中明确保留/处理，而不是用“全都批准”硬推。Kimi 为当前默认主笔；GLM 仅备选第二意见，不强制每篇使用。

## 6. 限制

- 仅一个合成 SC001 场景、4 个控制缺陷；L023 专项只做修订，不补分镜，不能证明 M 链完整生产可用。
- 旧 GLM 审稿漏 F02 的 3/4 召回率不变；L013 的修复来自修订+作者批准，不应改写成审稿命中。
- M 终稿与 S 终稿可能文本相近，但 M 无演出；不能把阅读稿当可玩结果。
- 音频/动作中间帧/旧素材债仍按 M25 记录；未新增审美结论。

## 7. 交付

- 本报告；`evaluations/m25/evidence/dsh/r1-summary.json`；`r1-l023-final-status.json`。
- 作者包：`.local/m25/author/`（A 阅读、B 可玩；`A-R1-状态.md`）。
- 私有审批/密钥/真值/原稿/映射：本地受限目录，不提交。
- Codex 固定 `e2cbf70`；只 push `feature/m22-dsh-eval`，不合并 main。
