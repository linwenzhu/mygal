# M24 限制与偏差

- 三个候选均通过独立 subagent 会话生成；prompt 正文与冻结 `task.md` 一致，但 harness 追加了 364 字符 final-answer 后缀，因此 `conditions_match=false`，不是严格同 prompt 对照。
- 采用 `read` 模式：`task.md` 内联 `mygal-storyboard-v2` SKILL 与 contract；候选还使用 read/bash 工具检查工作区，未由父 Agent 改写或代修。
- 3 个候选只各保存一份最终 YAML；B 的编译被拒绝，原稿保留，未修复、未重生成。
- B 失败点：`entry/SC001_L016_2:sc001_return sc001_end/SC001_S009/event 1: branch state leaks into a shared interaction; explicitly reconcile it`，归因模型。
- C 的最小中缝为 36 px（L046/L047，两条路线），明显小于 A 的 462 px；工具判可玩，作者需在实际画面中判断是否拥挤/遮挡。
- 两条可玩路线均通过 2 路线、48 项严格文本/选项、lint、逐句帧与结算检查；`midpoint_missing` 仍为覆盖缺口（minor），音频未实听（unknown）。
- 公共素材债未关闭：旧表情整身 RGB 差异、A 无 uneasy、磁带/标签/盒子/录音机/钟声/关灯缺素材、雨声约 2.51 秒。
- 费用为 usage × 官方费率估算，非 Provider 账单；父会话编排未计；标题请求 0；实际账单 unknown。
- 作者评分锁定前不公开 A/B/C 与模型映射；映射仅在本地私有目录。
