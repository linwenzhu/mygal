# M21 上游复用记录（DSH 独立复核）

来源与哈希：`upstream-lock.json`（固定 commit、MIT、逐文件 sha256）。上游全文未复制入库。

| 上游文件 | 可复用规则（面向 MyGal AVG） | AVG 改造 | 未采用 |
|---|---|---|---|
| drama-skills storyboard SKILL + blocking-playbooks | 单场镜头调度、起点→动作→终点、站位/视线/持物 | 一镜=shot_id/segment/emotional_intent/events[]；仅 left/center/right | 短剧项目目录、集数/时长配额 |
| storyboard shot-craft / format-spec | 切镜有据、镜头表与人读稿格式 | 静态对话优先；Markdown 从唯一 scene.yaml 生成 | 首尾帧提示词、视频提示词 |
| storyboard stage-contract | 舞台状态、在场/退场、状态延续 | 显式 visible/slot/expression 状态；分支汇合独立建立 | 视频首尾帧生成 |
| review SKILL + rubric-visual-motion | 独立审查、问题分级、证据/影响/修改要求 | 审查定位 route/line_id/shot_id，责任层设计/转换/渲染/素材 | 生成媒体评分、渲染流水线 |
| review stage-contract / generated-media | 跨镜检查、反静默掩盖 | 机械不变量交程序拒绝（重叠/隐式重排/未注册素材） | 媒体生成验收 |
| assets continuity-and-locks | 角色/服装/道具连续性 | 固定 10 素材，缺失单独需求；不混底图 | 制片工具链 |
| galforge consistency-review | 逐路径分支检查、汇合点、真实运行验收 | 两路线逐句状态+真实帧 | GalForge 网页引擎/像素绘图/配音 |
| galforge SKILL/character-writing/defaults-check/engine-notes | 角色声线、状态默认值、运行验收 | 只取审查/状态规则 | 完整 GalForge 运行时/写作指标 |
| renpy-storyboard 五文件 | Ren'Py 已实现效果知识库 | 只用 MyGal 已验证能力；禁绝对镜头动画 | 视频/电影镜头规则硬套 |

## 结论

- 复用方向明确：Drama 负责调度/审查规则，GalForge 负责状态/连续性，renpy-storyboard 负责可实现效果；不另造能力。
- 实际 V2 Skill 源码与编译器由 Codex 交付（`feature/m21-codex-toolchain`）；DSH 未复制/改写其核心源码，待固定提交后只用不造。
