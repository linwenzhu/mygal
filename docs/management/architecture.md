# MyGal 技术架构 V1.1
以 docs/dependency_research.md 为历史调研依据，以 decisions.md 为当前决策。以下为目标架构，尚未证明全部实现。

## 生产链
作者设定/细纲 → Oh Story（优先 DSH 插件，AVG 适配）→ 人工审稿确认 → renpy-storyboard（上游知识库 + MyGal 适配）→ Markdown 分镜 / YAML 演出及缺失素材 → Windows 生成素材 → macOS 导入 → Ren'Py → 自动校验、试玩、发布。

## 分工
ChatGPT 负责管理文档、技术决策、任务与验收审查；作者转发任务、审美和正式批准。Windows DeepSeek Harness 负责本地 ComfyUI/VNCCS/ACE-Step、素材后处理和实机；macOS DeepSeek Harness 负责Skill实际使用、内容创作、独立审稿、分镜生产、常规集成与实机验收；macOS Codex 负责可复用Skill设计/重构、数据契约、核心Ren'Py工程、编译器/校验器、关键回归和复杂问题。Codex不默认长期暂停；按实际高价值任务分配，DSH不通过插件自行调用。没有自动远程调度。

## 权威文件与接口（待 Codex 冻结）
- story/：人设、细纲、草稿、批准稿、分路线连续性；优先适配 Oh Story 原有结构，避免双份记忆。
- storyboard/：Markdown 供作者阅读，YAML 为演出数据权威源；两者由同一数据或校验保持一致。对白只引用批准稿 line_id；选择必须源自作者批准剧情。
- assets/manifest.yaml、licenses.yaml：唯一素材索引及授权。handoff/windows-s0/ 为 Windows 交付根，relative_path 相对该根；包含 manifest.yaml、licenses.yaml、characters/、backgrounds/、cg/、audio/、workflows/、previews/。每项含 asset_id/type/relative_path/source/model_version/quality_status/license_status/sha256 和尺寸或时长。路径不得越界；待审核、待授权素材不能发布。
- ID 建议 SC001、SC001_L001、SC001_SH001、ROUTE_COMMON、CHR_TEST_A、SPR_TEST_A_CASUAL_NEUTRAL、BG_TEST_ROOM_DAY、BGM_TEST_DAILY。具体 schema 由核心工程任务冻结；变更必须记录兼容性。
- 演出事件：background/show_character/hide_character/expression/position/animation/dialogue/narration/music/stop_music/sound/transition/pause/show_cg/choice/jump。缺失素材独立需求，不假定存在；演出能力注册表限制可用动画。S0 允许 Codex 直接依据结构化分镜写 .rpy，格式稳定后才做轻量转换器。
- game/：Ren'Py 代码、原生 GUI、ATL、运行素材；生成脚本与权威源分离。tools/、tests/：Python 3.12+uv 的校验器和测试，不需要数据库、服务端或大型 Agent 框架。

## 工作区与安全
三个执行端独立分支/工作树，不并行修改同一文件。核心端冻结契约后由 ChatGPT 评审再供内容端使用。开发端不改 docs/management、docs/tasks、docs/reviews；验收写各自 docs/windows 或 docs/macos 子目录。只提交可共享且必要的素材；大型权重、缓存、密钥、废稿不入 Git。禁止未批准付费、破坏性操作、强推、擅自合并 main。


## V2 目标架构（2026-12-06，作者已确认，尚未迁移验收）
制作端 mygal-generator（DSH/Skills、项目/事实管理、创作审稿修订分镜、Windows素材请求/适配、校验导出）→ 版本化 Content Package v1（批准剧本、逻辑分镜、角色/资产/授权、manifest/hash）→ 独立 mygal-game（数据导入/确定性编译、Ren'Py运行、GUI、存读档、构建）。Game可导出静态能力描述供Generator预检，不依赖对方源码/进程或联网；两端通过同一版本协议快照兼容。Generator不需Ren'Py，Game不需DSH/LLM或制作端，玩家包不需制作Python。原仓库保留管理与历史，目标新仓库默认私有；无新Web服务/数据库/微服务。生产工具移出评测专用路径并支持不同game_id、跨场景、隔离存档。以 [M26任务](../tasks/m26_architecture_decoupling.md) 的真实隔离验收为准，现有V1仍为历史实现依据。
