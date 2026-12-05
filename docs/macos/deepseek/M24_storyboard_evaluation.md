# M24-D · SC001 三模型分镜与匿名实机试玩（DSH）

2026-12-05 · 任务书 [M24-D](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m24_macos_dsh_storyboard.md) · 固定包 `436eb8d0740d77044d89032a86a40f13aeb1d5ed` · 基线 `ad02d21556b6d7c39306818e40df352e91ea789d` · 分支 `feature/m22-dsh-eval` · Ren'Py `8.6.2.26112614`

## 结论

**三份 SC001 首稿已各生成一份：A/C 可实际游玩，B 在共享结局段被编译器判为 branch state 泄漏（模型问题，保留原稿、不修复、不重生成）。** 作者入口已就绪，A/C 两条路线均可点选；B 标为无法试玩。作者尚未评分，A/B/C 与模型映射在评分锁定前不公开。费用为 usage 估算：约 **USD 0.725–0.791**，低于本次自设 **USD 1.00** 上限；实际账单 unknown。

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

- A/C 均 `all_line_frames=true`、`path_exact=true`、`route_counts path1=35/path2=36`、`strict_checkpoint_coverage=true`、`settled_checks=true`。
- B 没有可执行 build；失败点已写入本地报告，未修复、未重抽。
- 音频触发已记录（BGM/雨声/磁带），但未实听，音质/时长均为 `unknown`。
- `midpoint_missing` 各为 2–4 个中点采样缺口（minor/coverage），不冒充完整动作中间帧验收。

## 作者匿名体验

- A：`sh /Users/Admin1/Projects/mygal/.local/m24/author/试玩-A.command`
- C：`sh /Users/Admin1/Projects/mygal/.local/m24/author/试玩-C.command`
- B：本轮无法试玩，跳过评分；不修稿、不重生成。
- 使用说明：`.local/m24/author/开始试玩.md`；每条路线各看一遍，填 `.local/m24/author/scores.csv` 的 A/C 0–100 总分和可选备注。
- 作者界面不含模型名、Provider、费用和 A/B/C 映射；映射只在本地私有目录。

## 费用（usage 估算，不是账单）

| 模型 | 响应数 | input | output | cache read | cache write | 估算 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| deepseek-flash | 42 | 71,441 | 74,882 | 3,466,624 | 0 | $0.066–0.132（峰/谷） |
| kimi-k3.1-pro | 3 | 206 | 12,617 | 29,696 | 27,392 | $0.187 |
| glm-5.4 | 13 | 84,798 | 55,213 | 584,064 | 0 | CNY 3.392 / $0.471 |

- 合计约 **USD 0.725–0.791**；DeepSeek 缓存命中按官方 `$0.006/M` 计，峰/谷按实际时段给出范围；Kimi/GLM 按官方价；GLM 汇率为 7.2。
- 不含父会话编排 token；标题请求 0；实际 Provider 账单 unknown，不能把估算当实扣。
- 本次自设硬上限 **USD 1.00**，未超；未追加第四份或 SC002。

## 限制

- 公共素材债：旧表情整身 RGB 差异、A 无 uneasy、磁带/标签/盒子/录音机/钟声/关灯缺素材、雨声约 2.51 秒；不计入模型分镜能力。
- B 的失败是模型分支状态问题，不是共用编译器问题；未修复。
- C 的 36 px 中缝在工具判可玩范围内，但明显小于 A 的 462 px；作者实机判断。
- 音频未实听、动作中间帧覆盖不足、旧 R1-C 断言遗留；不能宣称完整视觉/听觉验收通过。
- 本轮只有 SC001 一个场景，作者分数与 A/B/C 映射在锁定前不公开；写作暂定名次不能外推为分镜结果。

## 交付与本地入口

- 本报告；`evaluations/m24/evidence/dsh/`（`run-summary.json`、`cost.json`、`author-entry.md`、`limitations.md`、`machine-summary.json`、`input-lock.json`、`conditions.json`）。
- 作者入口：`.local/m24/author/`（A/C 可玩，B skip；不提交 Git）。
- 私有原稿、A/B/C 映射、原始会话、截图与逐篇费用：`.local/m24/private/`（不提交 Git）。
- 固定包：M24-C `436eb8d0740d77044d89032a86a40f13aeb1d5ed`；本报告与证据只 push `feature/m22-dsh-eval`，不合并 main。
