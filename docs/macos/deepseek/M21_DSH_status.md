# M21-D · DSH 使用与独立验收（阶段状态）

2026-12-05 · 分支 `feature/m21-storyboard-v2`（基于 `origin/main` `f5636c9`）

## 结论

**DSH 侧交接、M19 匿名、素材一致性、固定输入与 R1 视觉控制证据已完成；V2 Skill 创作/审查/实机验收尚未开始，因为 Codex 固定交付分支 `feature/m21-codex-toolchain` 尚未出现在远端。未把 R1 实验数据当作 V2 通过，也未宣称视觉盲评。**

## 已完成

| 项 | 结果 | 证据 |
| --- | --- | --- |
| M20 原工具补交 | M20 工具缺失由 `.git/info/exclude` 的 `tools/` 误伤；已补交 `434821b`（M20 分支）与 R1 工具 `d8de20c`（R1 分支），复现命令入 `evaluations/m21/m20-handoff/` | 分支 commit |
| R1 交接 | 修复数据/脚本/日志/未解决问题已提交 `feature/m20-r1` `33370b3`；原始 M20 与匿名入口未被覆盖 | `evaluations/m20/repair-r1/`（分支）、`evaluations/m21/m20-handoff/` |
| R1 视觉控制样例 | A/B/C 三组真实逐句帧（每句 35 帧，各保留 3 张关键帧+state.jsonl）；三组 r1.stay 4/4、return_load 3/3、rollback+preferences 7/7 通过；匿名入口 v1 两路线+跨进程读档、v2/v3 冒烟通过 | `evaluations/m21/r1-control/` |
| 真实几何修正 | left/right 500px 立绘 bounds x=284/1136；center x=710 与 right 重叠；双人时 center 已在数据层拒绝 | `defects.csv`、`R1-VISUAL-NOTES.md` |
| M19 匿名阅读 | 12 篇随机匿名阅读版、technical-only 预检（发现 1 篇人物性别误写、2 篇保留分镜标签）、空作者评分表；映射仅本地 gitignore | `evaluations/m21/m19-anonymous/` |
| 素材一致性 | 旧 M20 表情差分改变 51–61% 身体像素；Windows A_same_seed 与旧 B base/smile 同哈希但缺同源 uneasy；B_vnccs 是不同角色；已给精确最小差分需求 | `evaluations/m21/asset-consistency.md` |
| 固定输入 | SC001/SC002 源稿、人物、文风、公共事实、schema/capabilities/manifest、哈希 | `evaluations/m21/inputs/` |
| R1-C 最小语义修订 | C 组 SC001 数据修订（显式段首状态/禁用绝对动画/拒绝双人 center/分支 end 统一） | `evaluations/m21/r1-c/` |
| 上游复用记录 | Drama/ GalForge/ renpy-storyboard 固定 commit、17 文件哈希、规则→AVG 改造→未采用 | `upstream-lock.json`、`source-reuse.md` |

## 未完成 / 阻塞

1. **等待 Codex**：远端无 `feature/m21-codex-toolchain`，无 V2 Skill 源文件、编译器、HANDOFF；DSH 不重复开发、不修改核心代码（按任务分工）。
2. Codex 交付后仍需：固定 commit 独立 worktree → 真实 Skill load/read fallback 记录（区分方式）→ SC001 V2 创作 + 独立审查 + 至多两轮修订 → 同工具对比 R1-C → SC002 泛化 → 真实实机两路线/存读档/回滚/快进/逐句帧/动作前后 → 匿名入口 + 0–100 评分表 → `M21_storyboard_v2_acceptance.md`。
3. R1 编译器级终态/分支状态断言、B/C 全部逐句目视、素材差分修复仍待核心工具/Windows 差分，不在本分支修改。
4. 未调用 Codex 子 Agent、未合并 main、未发布内部包/未批准素材、未代填作者评分。

## 固定引用

- 管理基线 `origin/main` `f5636c9`；M20 `7eb7eb5`（tools 补交 `434821b`）；R1 `33370b3`；runtime `8abf49280db9fdff3378280174183cbe46b35faf`；Ren'Py 8.6.2.26112614。
- 上游：drama-skills `028d8698...`（MIT）、galforge `e8071886...`（MIT）、renpy-storyboard `9664c1af...`；哈希见 `evaluations/m21/upstream-lock.json`。
- DSH 0.2.2-rc.5 / Flash High；V2 阶段尚未运行，无 token/耗时可报。
