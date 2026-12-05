# M21 V2 分镜创作任务（Codex 交付后执行，DSH 独立新会话）

前置（必须真实记录）：
- 固定 tools/skills 提交：<待 Codex HANDOFF 的 fixed commit>；V2 分镜 Skill 路径按其 HANDOFF；独立审查 Skill 同。
- 真实 Skill 调用方式二选一并在 run.md 记录：native load（DSH skill 可用）或显式 read fallback（完整读取 SKILL.md + 必要 references，记录每个文件路径/hash）。
- 只读：`evaluations/m21/inputs/SC001.yaml`、characters.md、writing_style.md、shared-context.md、schema/capabilities、固定 10 素材预览；不读旧九份、不读其他候选/评分、不读 M19 候选、不联网。

任务：
1. 第一遍只读冻结稿，输出情绪节拍：每个有意义转折的 line_id、当前情绪/触发/新情绪、表情素材是否可用/是否保持、听者反应依据；不改对白/旁白/选项/控制流。
2. 第二遍安排可见角色、left/right（默认双人 A 左 B 右，单人可 center；双人时禁止 center 以免真实 500px 重叠）、服装/姿势/道具、进退场、每镜首尾状态；画外说话显式标记；静止合法。
3. 第三遍只用已验证能力：表情必须有情绪变化依据且只改脸图不改 slot/scale；普通对话优先静态；重要变化才用安全效果；未实现效果记缺口并静态降级；缺素材单列需求。
4. 输出：人读分镜 Markdown、唯一机器源 `scene.yaml`、`asset_requests.yaml`、`state_trace.csv`、`run.md`（prompt/输入 hash/模型/耗时/token/Skill 加载方式/偏差）。Markdown 从同一设计生成且一致。
5. 全部 line_id/两路线覆盖；分支汇合点显式恢复/继承状态，不串线；保留固定 ID。

写入：`evaluations/m21/SC001/v2/`（不得覆盖 baseline 或 M20 原产物）。
