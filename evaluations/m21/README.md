# M21-D · DSH 使用与独立验收（进行中）

按 `docs/tasks/m21_dsh_validation.md`：核心编译器/状态模型/校验器/V2 Skill 由 Codex 负责；DSH 负责交接、M19 匿名、素材一致性与固定输入，并在 Codex 交付后真实使用新版 Skill 做 SC001/SC002 创作、独立审稿与实机视觉验收。

## 已完成

- `m19-anonymous/`：12 篇匿名阅读版（随机 ID）+ 技术预检 + 作者评分表（空）；映射本地 gitignore。
- `m20-handoff/`：原 M20 工具（已补交 feature/m20-dsh-storyboard 434821b）、R1 交接与未解决问题、复现命令。
- `asset-consistency.md` + `asset-hashes.csv`：旧素材表情差分身体变化 51–61%；Windows A_same_seed 与旧 B base/smile 同哈希但缺同源 uneasy；B_vnccs 是不同角色；已给精确最小需求。
- `inputs/`：SC001/SC002 冻结源稿、人物、文风、公共事实、schema/capabilities/manifest 与哈希。
- `r1-c/`：C 组 SC001 最小导演语义修订数据（独立数据，不改核心）。
- `r1-control/`：R1 三组真实逐句帧（各 3 张关键帧+state.jsonl）、三组测试通过日志、匿名入口测试通过记录、真实几何修正（left/right x=284/1136；center 710 与 right 重叠；双人 center 已拒绝）。

## 等待 Codex

- 尚未见远端 `feature/m21-codex-toolchain`。V2 Skill 源码、编译器、HANDOFF 未到；DSH 不重复开发、不修改核心代码。
- 交付后：固定 commit 拉取 → 独立 worktree → 真实 Skill load/read fallback 记录 → SC001 V2 创作/审查/两轮修订/实机（对比 R1-C）→ SC002 泛化 → 匿名入口与 0–100 评分表 → 验收报告 `docs/macos/deepseek/M21_storyboard_v2_acceptance.md`。
