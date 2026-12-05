# M21 · 分镜 Skill V2 与实机验收（DSH 侧）

2026-12-05 · 分支 `feature/m21-storyboard-v2`（以 Codex 固定交付 `b379fb7e07acc1bf68686071749b81969a1cd38e` 为祖先）· 管理起点 `origin/main` `f5636c9`（M22 另有 `4ee3676`）

## 结论

**SC001 V2 与 SC002 V2 均通过独立审查：0 Blocker / 0 Major，实机两路线、存读档、回滚、lint 与 strict 通过；可作为作者试玩候选。** 但“完整视觉通过”仍受两个已知限制约束：① 固定旧素材的表情差分是整身/服装变化（素材债，非坐标可修）；② 未做作者审美评分、无音频采集。因此本报告不宣称审美通过，也不宣称 R1-C 盲评对照有效。

## 实际使用 Skill（如实记录）

- 创作：subagent 首先 `skill("mygal-storyboard-v2")`，**native load 失败**（该会话可用目录无此项）；按交接 fallback 显式读取 `/Users/Admin1/Projects/mygal/.agents/skills/mygal-storyboard-v2/SKILL.md`（sha256 `b3988a5b…`）与 `references/contract.md`（`9d6a0dc6…`），两者与 Codex 交付副本 hash 一致。**未声称 native 成功。**
- 审查：独立新会话同样 native 失败，fallback 读取 `mygal-storyboard-review` 的 `SKILL.md`（`918b8bf9…`）与 `references/report.md`（`850f2091…`）。
- 安装/验证：Codex `skills_check.py install/verify` 于隔离 `.agents/skills`，哈希表见 Codex `upstream-lock.json`；当前 DSH skill catalog 随后列出两项，但已完成会话仍按 fallback 记录。
- 未调用其他模型、未使用 router/子 Agent 代替被测模型；所有会话为 DeepSeek Flash High（模型 `deepseek-flash`）。

## SC001 V2

- 来源：冻结 `SC001.yaml`（47 行/48 文本选项/两路线），7 镜/68 事件，schema_version 2；line 47/47 各一次、46 条文本逐字一致；两路线均走 `sc001_end`。
- 设计/检查：`m21.py check` → paths 2 / checks 81 / diagnostics 0；`storyboard.md`/`state_trace.csv` 由编译器生成并一致。
- 实机：strict 48、lint 通过；path1 35/35、path2 36/36 断言；save/load、preferences+rollback 全部通过；真实逐句 76 帧（两轮一致），抽看 L001/L010/L016/L019/L023/L030/L040/L047 等。
- 独立审查：`review-1`（0 Blocker / 0 Major / 2 Minor / 8 Note）→ 一轮最小修订（仅音效锚点、stop_music、元数据）→ `review-2`（0/0 / 2 Minor / 11 Note，技术通过）。2 个 Minor：rain 单次 2.5s 覆盖不到“十秒”的 L022 后停顿；旧表情差分整身变化（素材债）。
- 已知 Note：A 缺 uneasy、道具/标签/钟声无素材、夜景亮度读感、离场无走位/关灯、`emotional-beats.md` 残留“48 文本项”、无运行期音频证据。

## SC002 V2（泛化）

- 35/35 行、11 镜/52 事件、schema_version 2；`m21.py check` paths 1 / checks 52 / diagnostics 0；strict 35、lint 通过；单路线实机 path1 35/35，真实 35 帧；抽看 L001/L013/L014/L015/L016/L025/L026/L027/L030/L034/L035。
- 审查：`review-1` 1 Major（L015 笑意收起时序）+ 2 Minor（文档 2→1 close_up、缺 state_trace）→ 有据修订（仅事件顺序/文档/state_trace）→ `review-2`：**通过**，0 Blocker / 0 Major / 1 Minor（旧 check 路径引用，交付前已更正元数据）/6 Note。L015 已由真实帧与 trace 确认 A=NEUTRAL。
- 限制：单路线，未采集 SC002 存档/读档；close_up/dissolve 无中段帧；未实听音频；素材/道具 Note 未关闭前相关镜头不计“视觉通过”。

## 视觉证据与边界

- 证据：`evaluations/m21/evidence/dsh/{SC001-v2,SC002-v2}/frames/`（真实 Ren'Py 8.6.2.26112614 逐句 PNG 抽样）、各 `*.log`、`state_trace.csv`；完整 35/76 帧在本地 `.local/`。
- 真实几何：A 可见框 [349,754]、B [1216,1555]，中缝 462px，无重叠/出界；`step_back` 实帧复位为 0 px 差（A 区）且日志 zoom=1.0/xoffset=0。
- 未做：作者审美、音频试听、动作中间帧、跨分辨率/自动模式完整覆盖。
- **素材债**：旧 500×760 表情图 alpha 轮廓一致，但 RGB 整身变化（A_SMILE 231,662 px；B_UNEASY 195,272；B_SMILE 195,283），与 `assets.md`“同画布/身体”声明不符；正式出片前需 Windows 按“仅脸部变化”返工，见 `asset-consistency.md`。

## 对照与匿名入口

- 同编译器/素材构建了 `R1-C` 与 `V2` 两版本随机匿名入口；R1-C 的 `preferences_rollback` 有 1 条遗留测试断言失败（legacy board 与固定测试模板差异），两路线/存读档正常。**因此不宣称有效盲评对照**，作者只体验 V2 单版本；两版本工程与映射仅本地。
- 启动命令见 `evaluations/m21/evidence/dsh/playtest.md`：V2 `.../v2-project run`；SC002 `.../sc002-project run`。映射 `.local/m21-playtest/v2-vs-r1c-map.local.json` 不入库。
- `blind_scores.csv` 仅表头，作者可给 0–100 总分/严重问题/备注；Agent 未代填、未排名。

## 与 M21-C / M21-D / M22 的关系

- Codex M21-C 固定交付 `b379fb7` 提供 P0 编译器/校验器/两套 Skill；本分支以其为祖先并保留 Codex 工具/技能原样（未改核心代码）。
- DSH 此前 M21-D 准备（M19 匿名、M20 交接、素材一致性、固定输入、R1-C 数据、R1 控制样例）已并入本分支；原准备分支状态保存在 tag `backup/m21-dsh-prep`。
- M22-D 已另建 `feature/m22-dsh-eval` 完成 provider 能力核实与 0 预算准备；四模型真实调用仍阻塞（Kimi/GLM 未配置、DeepSeek Pro 未授权、预算 0、M22-C 工具未交付）。

## 未解决 / 下一步

1. 素材整身差分返工（Windows 精确需求已给）；关闭前不宣称“表情视觉通过”。
2. R1-C 对照入口的 1 条测试断言失败需由 Codex 工具/测试模板处理，本轮不改；确认后可恢复两版本盲评。
3. SC002 存档/读档与音频/动作中间帧证据待补。
4. 作者对 SC001 V2/SC002 V2 的 0–100 评分与审美判断；评分前不做模型/Skill 优胜结论。
5. M22-C 固定 runner 到达后按 `evaluations/m22/plan.md` 执行；预算未批准前不调用付费 API。
