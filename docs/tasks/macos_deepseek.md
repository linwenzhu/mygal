# S0-MD · macOS DeepSeek Harness
目标：验证实际文学及分镜工作流，负责常规执行，Codex 负责核心协议和游戏工程。读取 ../management/ 与 ../dependency_research.md。分支 feature/s0-macos-content。工作范围 docs/macos/deepseek/、story/、storyboard/scenes/、storyboard/asset_requests/ 和经协调的项目级适配 Skill；上游插件/安装配置先隔离测试。不得覆盖 Codex 的 game/、tools/、tests/、公共 schema、AGENTS.md。

## MD01 环境
检查实际磁盘、Node/npm/Git/uv/Python/FFmpeg、代理、DeepSeek Harness 版本及已安装 Skill。安装/验证 Ren'Py SDK 可协助核心端；协调同一 SDK 路径，避免重复下载或改系统 Python。候选 Ren'Py 8.6.2。Mac 不装大型图像音乐模型。记录真实命令与结果。

## MD02 Oh Story
调查 https://github.com/zenstory-ai/oh-story-dsh 的真实安装方式、版本和兼容性，优先 DSH 插件；https://github.com/zenstory-ai/oh-story-claudecode v0.13.1 为对照/备选。检查 hook、agent、状态文件及写入范围，在隔离目录试装。实际执行写作及独立审稿（如支持 solo）和文风诊断，保存调用证据；不能假定 Codex 版本所有功能在 DSH 等价。失败记录并继续。
AVG 适配保留人设、细纲、记忆、伏笔、审稿，弱化网文爽点/钩子/留存；对白自然、潜台词、留白、视角、画面文字分工、分路线知识隔离。保留原版用于对照。只在作者批准后更新正式状态，默认最多两轮修改。
建立人设、世界观、关系、总纲、路线、场景细纲、文风及状态模板（优先兼容上游），不擅自设定正式题材。准备两名临时角色、初遇/日常/冲突三个细纲；至少真实创作审稿一段 500–1000 字测试稿，准备 S1 三组九篇盲评结构（总分、严重错误、成本、人工时间），不必提前批量生成。

## MD03 分镜
用户已确认获得 renpy-storyboard Skill 复用授权（不扩大至完整项目；公开提交上游原文前确认授权范围）。读取 https://github.com/little-KaoKao/renpy-agent/tree/main/resources/renpy-storyboard 的 SKILL.md、模板及三个 references。实际验证 Harness 能否识别共享 .agents/skills，记录上游 commit、安装路径、调用和产物证据。无需部署完整 TS/Claude/RunningHub。
先使用原版 Skill 对同一测试稿生成 Markdown 分镜。适配规则保留演出知识库；不得改变对白、旁白、剧情或选项；只使用已注册演出，缺资源列需求；不机械每句切镜，初期无 Live2D/3D/复杂 Shader。等核心协议冻结后再生成 YAML（引用 line_id 和素材 ID）与素材需求，确保 Markdown 和 YAML 一致。不得擅自设计第二套 schema。测试稿和正式批准稿分开。
准备原版/适配版/直接实现三组演出对照，暂不要求三个游戏都完成。

## MD04 常规测试及协作
核心端交付后按已公布命令执行测试、Lint、中文/存档/快进/回滚、素材导入与打包等常规验证，记录真实结果；不得直接改核心代码，复杂错误提供最小复现交 ChatGPT 分配。实际审美/文学质量由作者决定。Windows 未交付真实素材时只做占位测试。

## 交付
docs/macos/deepseek/S0_content_acceptance.md：工具版本、安装调用证据、测试稿/分镜路径、创作模板、适配规则、权限/许可、实际测试结果、待核心契约事项、阻塞及 commit。可先完成独立部分，不因等待 Codex 耗费循环调用。提交独立分支，不合并 main。

## 最新追加指令（优先于前文不一致项）
核心端已完成 Codex 版 Oh Story、原版/适配 storyboard、模板、SC001、校验器和游戏，固定提交 0feddb90eda3cd149d86b33578d531a56c8ce9f2。不要重做。保留本地已有成果；内容工作树应以核心固定提交为代码基线，合入最新 origin/main 的管理文档（只在自身分支，冲突报告，不合并 main），或先独立隔离验证 DSH 后再接入。
重点：实际安装并验证 oh-story-dsh，读取既有 mygal-avg、mygal-storyboard 及固定上游知识库；验证同一测试输入的写作、solo 审稿/替代机制、状态隔离、分镜输出及 schema 校验。不得覆盖 SC001 基准稿和现有 A/B/C 对照结果；新增 DSH 候选置于 evaluations/ 或 docs/macos/deepseek/。报告是否支持共享 Skill、hook/状态兼容性。核心契约以固定提交 storyboard/schema/README.md、capabilities.yaml、handoff/README.md 为准。
随后在独立分支处理小型工程问题：更新 README/AGENTS 管理入口；为 check_dialogue 加严格集成模式（缺失/孤儿脚本及普通跳转验证），为测试素材保留 test_only、立绘替换规格校验、公开发布前强制 --release 门禁及正式剧本检查增加负例。不得以内部测试包冒充正式发布；复杂问题记录最小复现转交 Codex。Windows 素材未审时只做预检，作者批准后才导入。保留原核心测试报告并重新运行全套测试。此追加任务允许上述限定核心文件改动，不做架构重写。
