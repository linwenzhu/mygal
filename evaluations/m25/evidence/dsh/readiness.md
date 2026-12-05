# M25-D 零费用就绪

2026-12-05 · 基线 `f50fae1` · M25-C 尚未交付 · M25 预算未批准 · 真实模型请求 0

## 已完成

- 核实 DSH/Provider/model：Kimi K3.1 Pro、GLM-5.4、DeepSeek Flash 均可用；M23/M24 已实际调用。
- 锁定 Skill：mygal-avg、story-short-write、story-review、story-deslop、mygal-storyboard-v2、mygal-storyboard-review 的 SHA。
- 核查 M23 Kimi 初稿：K-W01/K-W02 内容完整，但角色/场景与 SC001 A/B 阅览室素材不匹配；不能直接复用为同素材共同初稿。
- 准备 S/M 两链阶段、审稿最小结构、私有 truth 计划、确定性修复边界、匿名入口方案、费用申请。
- 未发送任何真实 M25 模型请求；未生成新初稿/审稿/修订/分镜。

## 阻塞

1. **M25-C 固定包未交付**：`feature/m21-codex-toolchain` 仍 `436eb8d`，无 `evaluations/m25`/HANDOFF；DSH 不能接入固定 baseline/工具。
2. **M25 预算未批准**：申请硬上限 USD 2.00；未获批准前不调用收费模型。
3. **共同初稿未定**：K-W01/K-W02 与 SC001 素材不兼容；需 Codex 固定包提供 A/B 阅览室短稿，或明确新素材授权。
4. **私有 truth 未冻结**：需固定 baseline 后设置 3–5 处客观缺陷；当前无真值、无审稿上下文泄漏。
5. **审稿能力未验证**：GLM 审稿尚无实际证据，不能假设多模型更好。

## 下一步

1. 等 Codex 推送 M25-C 固定 SHA；审阅后读取 HANDOFF。
2. 用固定 baseline/工具准备 fixture、truth、双链工作区；本地 dry-run 编译/实机/匿名入口。
3. 提交最终 readiness + 精确费用；作者批准后各链一次审稿/修订/分镜。
4. 不自行调用 Codex 子 Agent、不合并 main、不挪用 USD5/M23/M24 预算。
