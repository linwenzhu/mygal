# M24-D · SC001 三模型分镜与匿名实机试玩（DSH）

2026-12-05 · 任务书 [M24-D](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m24_macos_dsh_storyboard.md) · 固定包 `436eb8d0740d77044d89032a86a40f13aeb1d5ed` · 基线 `ad02d21556b6d7c39306818e40df352e91ea789d` · 分支 `feature/m22-dsh-eval` · Ren'Py `8.6.2.26112614`

## 结论

**Round 1：三份 SC001 首稿各一份；A/C 可实际游玩，B 在共享结局段被编译器判为 branch state 泄漏（模型问题，原稿保留、未修复、未重生成）。Round 2：作者要求修复 B 并重新盲评；B 的修复版仅重排共享段状态收束事件（不改台词/路线/剧情），与原始 A/C 一起重新随机后三份均可玩。** 原始 B 仍保留 blocked；修复版不是模型首稿，不能当严格对照。作者已给 Round 2 序数 **A > C > B**（B 的评语：人物忽大忽小；未给 0–100，不代填数字），Round 2 揭盲 **A = Kimi 修复版、B = DeepSeek、C = GLM**；A 是确定性修复版，不是 Kimi 原稿。子样本费用仍为 round 1 的 usage 估算 **USD 0.725–0.791**；加 M24 父编排后 all-in 约 **$0.919（off-peak）/ $1.180（peak）**；实际请求在 21:42 后为非高峰，约 $0.919，低于自设 $1.00。Round 2 无新增 child 模型请求，但父会话 token 仍有消耗，不能写成 0 总费用。实际账单 unknown。

## 固定输入与执行条件

- M24-C 固定提交 `436eb8d0740d77044d89032a86a40f13aeb1d5ed`；SC001 47 个 line ID、46 段文本/2 个选项、两条路线汇合 `sc001_end` 并回标题。
- V2 Skill `mygal-storyboard-v2` SKILL `b3988a5b…`、contract `9d6a0dc6…`；read 模式，`task.md` 内联 Skill/contract，三份输入锁聚合 `03c313fa…` 完全一致。
- 三个候选均为独立 `subagent` 会话、相同工作区模板、相同 `task.md` 正文；模型各生成一份最终 YAML，**父 Agent 未改写、未代修、未重生成**。
- 偏差：subagent harness 在 task 末尾追加 364 字符 final-answer 说明，`conditions_match=false`；候选使用 read/bash 工具读取工作区。三份 prompt 正文与冻结 `task.md` 一致，prompt SHA `52454e…` 相同；模型差异不来自父改写。
- 实际模型响应 58 次（DeepSeek 42、Kimi 3、GLM 13，工具循环展开），标题请求 0；各候选只保存第一份最终 YAML。

## 技术结果（匿名）

| 编号 | 状态 | 两路线 | 严格文本/选项 | 逐句帧 | 最小中缝 | lint / native | 备注 |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| A | playable | 2 | 48 | 99 | 462 px | 0 / 0 | 中点覆盖 minor；音频未实听 |
| B | blocked | — | — | — | — | — | `sc001_end/SC001_S009/event 1`: branch state leaks into shared interaction；模型责任 |
| C | playable | 2 | 48 | 112 | 36 px | 0 / 0 | L046/L047 中缝 36 px，作者需看是否拥挤；中点覆盖 minor |

> Round 1 的 A/B/C 与 Round 2 的 A/B/C 不是同一编号；Round 1 的模型映射仍只在本地，不要跨轮对比字母。

- A/C 均 `all_line_frames=true`、`path_exact=true`、`route_counts path1=35/path2=36`、`strict_checkpoint_coverage=true`、`settled_checks=true`。
- B 没有可执行 build；失败点已写入本地报告，未修复、未重抽。
- 音频触发已记录（BGM/雨声/磁带），但未实听，音质/时长均为 `unknown`。
- `midpoint_missing` 各为 2–4 个中点采样缺口（minor/coverage），不冒充完整动作中间帧验收。

## Round 2 · 修复 B 与重新盲评

作者要求修复 B 并重新打乱顺序后盲评。原始 B 保留、仍 blocked；修复版仅对 `SC001_S009` 做**最低限度的状态收束重排**：

- 把 `background`（含 `dissolve`）从共享段第 1 事件移到 `expression`×2、`position`×2、`stop_music` 之后、第一句 `narration` 之前。
- 不改任何台词、line ID、选项、分支、角色、素材或剧情；原始 `first-2.yaml` 完整保留。修复不是模型生成，是 DSH 的确定性重排。
- 修复后与原始 A/C 重新交给 `m24.py compare`，**三份均 playable**：2 路线、严格 48 项、lint 0、native 0、逐句帧 100/112/99、最小中缝 36/36/462 px、中点覆盖 minor。
- 新 A/B/C 已重新随机；其中一份是修复版，作者界面不标明哪份、也不标明模型。新映射只留本地。
- Round 2 是探索性可玩性复核，不是严格三模型首稿对照：修复版不是模型原稿，原始 B 的失败仍留在记录中。Round 2 无新增模型请求、无新增费用。

### 作者 Round 2 结果（序数锁定）

- 作者排序：**A > C > B**；B 的备注：人物忽大忽小。未给 0–100，`scores.csv` 保持空白，不代填数字。
- 揭盲：**A = Kimi K3.1 Pro 修复版；B = DeepSeek Flash；C = GLM-5.4**。
- B 的尺寸变化对应 DeepSeek 稿的 `step_back`（L010）、`close_up`（L015）、`move_center`（L046）；`close_up`/`step_back` 改变立绘缩放，`move_center` 还使 L046/L047 中缝缩到 36 px。
- 本场景结论（带限制）：Kimi 修复版 > GLM > DeepSeek。A 不是模型原稿，Round 1 的 Kimi 原稿 B 仍 blocked；这不是严格三模型首稿排名，只是单场景探索。

## 作者暂时结论（2026-12-05）

- 作者确认并暂时保留：**Kimi（A，修复版）效果最好**；Round 2 排序 **A > C > B** 保留。
- 暂定方向：本 SC001 场景以 Kimi 修复版为首选；GLM-5.4 备选；DeepSeek Flash 暂不适合需要稳定立绘大小的场景，可继续做低成本结构初稿。
- 限制：只有一个 SC001 场景；A 是确定性修复版，不是 Kimi 原始首稿；Round 1 的 Kimi 原稿仍 blocked；小样本，不作普适模型排名，也不外推 M25。
- 未新增模型请求或费用；结论先保留，等 M24 正式验收/更多场景再复核。

## 作者匿名体验（Round 2，已完成）

- 作者已完成序数评价 **A > C > B**；B 的备注为“人物忽大忽小”；未给 0–100，`scores.csv` 保持空白。
- 回放入口：`.local/m24/author2/开始试玩.md`。
  - `sh /Users/Admin1/Projects/mygal/.local/m24/author2/试玩-A.command`
  - `sh /Users/Admin1/Projects/mygal/.local/m24/author2/试玩-B.command`
  - `sh /Users/Admin1/Projects/mygal/.local/m24/author2/试玩-C.command`
- Round 1 包保留在 `.local/m24/author/`（A/C 可玩、B skip），仅作记录；当前用 `author2`。
- 已揭盲：A = Kimi 修复版、B = DeepSeek、C = GLM；A 是修复版，不是模型原稿。

## 费用（usage 估算，不是账单）

| 模型 | 响应数 | input | output | cache read | cache write | 估算 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| deepseek-flash | 42 | 71,441 | 74,882 | 3,466,624 | 0 | $0.066–0.132（峰/谷） |
| kimi-k3.1-pro | 3 | 206 | 12,617 | 29,696 | 27,392 | $0.187 |
| glm-5.4 | 13 | 84,798 | 55,213 | 584,064 | 0 | CNY 3.392 / $0.471 |

- 子模型样本合计约 **USD 0.725–0.791**；DeepSeek 缓存命中按官方 `$0.006/M` 计，峰/谷按实际时段给出范围；Kimi/GLM 按官方价；GLM 汇率为 7.2。
- 父会话编排（M24 开始后 82 个 assistant 响应，含 Round 2）：peak **$0.390** / off-peak **$0.195**。
- **M24 all-in = 子样本 + 父编排：off-peak $0.919 / peak $1.180。** 实际请求在 21:42 后为非高峰，约 **$0.919 < $1.00**；若按峰价口径则略超。
- 全项目 M23+M24：子样本约 **$1.26–1.35**，父编排约 **$0.55**，all-in 约 **$1.81–1.83（off-peak）**；峰价口径约 **$2.44**；R3 早期作者 Kimi 调用约 $0.0164 未计。实际 Provider 账单 unknown，不能用估算当实扣。
- 未追加第四份或 SC002。

## 限制

- 公共素材债：旧表情整身 RGB 差异、A 无 uneasy、磁带/标签/盒子/录音机/钟声/关灯缺素材、雨声约 2.51 秒；不计入模型分镜能力。
- 原始 B 的失败是模型分支状态问题，不是共用编译器问题；Round 2 修复版是确定性重排，不是模型原稿，不能替代或掩盖原始失败。
- Round 2 三份的最小中缝为 36/36/462 px；36 px 的两份需作者实机判断是否拥挤/遮挡，工具判可玩不等于审美通过。
- 音频未实听、动作中间帧覆盖不足、旧 R1-C 断言遗留；不能宣称完整视觉/听觉验收通过。
- 作者已给序数 A>C>B 并揭盲；只有 SC001 一个场景，A 是修复版，不能当严格原始首稿排名；写作暂定名次也不能外推为普适分镜结果。

## 交付与本地入口

- 本报告；`evaluations/m24/evidence/dsh/`（`run-summary.json`、`round2-summary.json`、`cost.json`、`author-entry.md`、`limitations.md`、`machine-summary.json`、`input-lock.json`、`conditions.json`、`conditions-round2.json`）。
- 作者入口：`.local/m24/author2/`（Round 2，A/B/C 均可玩，其中一份为修复版；不提交 Git）。
- Round 1 入口保留：`.local/m24/author/`（A/C 可玩、B skip），仅作记录。
- 私有原稿、A/B/C 映射、原始会话、截图与逐篇费用：`.local/m24/private/` 与 `.local/m24/private/round2/`（不提交 Git）。
- 固定包：M24-C `436eb8d0740d77044d89032a86a40f13aeb1d5ed`；本报告与证据只 push `feature/m22-dsh-eval`，不合并 main。
