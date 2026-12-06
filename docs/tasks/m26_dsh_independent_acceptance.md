# M26-D/E · 两端独立使用验收（macOS DSH / Windows DSH）

2026-12-06 · P0 · [总任务书](m26_architecture_decoupling.md)；[Codex 工程任务](m26_codex_decouple.md)。目标是独立复验两工程，不由 DSH 重做工程。不需要再跑多模型评测，不调用 Codex 子 Agent。M26 新增实际模型请求 0，未获新授权不做付费生成；禁止 Team Router、生产 Router 改动和大型下载。

## D · macOS DSH（立刻并行准备，固定交付后独立验收）

1. 保留当前 feature/m22-dsh-eval bfd6afce402971a21248dd1274684adcb0839851 和本地私有稿/审批/评测文件。M25-R1 已有新 M 阅读终稿但无分镜，不补 M 分镜、不改历史排名。先核实现有合法 SC001/SC002 或已批准的 S 终稿/分镜/素材路径、Oh Story 固定版本、DSH 实际 Skill 与非敏感模型配置、macOS SDK/uv；给 Codex 非敏感迁移输入清单，不公开私有正文或实际账单，不为核查发模型请求。不要迁移生产配置、切换默认工作区或手工复制历史密钥。
2. 收到 ChatGPT 审阅的 Codex 两仓库固定 SHA/协议 hash 后，分别 clone/checkout 至**互不依赖的独立物理目录**，不在旧 repo 的子目录里做伪隔离。若仓库权限未就绪，按固定本地迁移产物复验并标远端 pending，不能把旧 checkout 冒充新仓库。用独立 venv、清洁 PATH/工作目录/环境变量，记录实际命令与版本；不删除作者旧目录、不改当前正常 DSH profile。
3. Generator 独立验收：新 DSH 项目会话在 Generator 工作区启动，不提供 Game 源码、Ren'Py SDK 或游戏运行进程；核对 README 的项目初始化、作者事实/人物/剧情状态、各阶段真实 Skill 文件与 native/read 入口（非推理方式核验或 fixture），使用同一固定已有合法稿件/离线 mock 输出，完成审稿/修订、额外申请批准的合成回归、规范稿/分镜、素材请求/接收/合法校验、导出内容包。至少两个不同项目和跨场景 fixture，核对项目数据/ID/路径/状态不串。不得用实际旧作者批准记录冒充新项目授权；合成审批明确测试用途。实际模型创作仍为未新调用，不宣称真实 LLM 新流程已通过。导出的 package manifest/hash/profile/schema 与 Game 固定协议一致，不携带草稿、密钥、制作记录或模型代码。
4. Game 独立验收：仅 Game checkout + 两个内容包 + 自身依赖/SDK；阻断对 Generator、旧 repo、模型配置与网络的访问（使用临时隔离而非删除真实目录）；按文档执行导入、确定性编译、实机/内部构建，验证真实 Ren'Py 版本、项目切换及存档隔离、SC001 两路线/另一个跨场景项目、存读档/回滚、文本/选项、人物位置/尺寸/遮挡、音频触发、GUI。检查导入失败负例及旧成功安装仍可用；确认没有跨目录 import/git fetch 或环境隐式引用。构建包在独立目录无制作端 Python/uv/DSH 时启动；若 SDK/环境无法完全隔离，具体说明限制。音频实际未听、动作中间帧欠缺、旧素材债分别记录，技术运行不代表审美。
5. 给作者实际可开入口、两个新仓库地址与固定版本、生成器新工作区建议、独立游戏运行入口、一次完整内容包交接演示、正式创作时的最简步骤。验收报告区分“旧模型能力已测试”与“M26 离线拆分验证”，不强制作者重做盲评/评分，不重跑 M23/M24/M25。若共用 bug，给 Codex 最小复现、原始输入 hash 与实际依赖，不自行重写。
6. 交付：旧 repo feature/m22-dsh-eval 上 docs/macos/deepseek/M26_independent_engines_acceptance.md 与脱敏机器摘要；引用新工程真实固定 SHA、包 hash/版本、独立执行/负例证据、实机范围和剩余 blockers。新仓库仅按 Codex 约定的独立验收分支提交必要测试记录；不得直接改其核心代码、合并 main 或公开私有内容。

## E · Windows DSH（W15 优先，不打断音乐任务）

- 当前 feature/s0-windows-assets d6f41fbb37dbd8f39806d19bf2e599566e805bed 只是 W15 调度同步，未见 W15 新交付。先按 W15 完成已有 ACE-Step 本地六首 BGM、后处理与试听任务；不为 M26 重新生成 W14/W15，不安装新权重、不升级驱动/CUDA/torch。
- 可并行只做零费用准备：现有 Windows SDK/uv/FFmpeg、合法测试资产、磁盘、Git 访问能力；确认 W14/W15 可通过素材交付 manifest + hash 进入 Generator，而不让 Game 依赖 ComfyUI/VNCCS/ACE-Step 或 F: 绝对路径。W15 未完成不阻塞 macOS M26；素材接口只用已有合法 fixture 复验。
- W15 交付后且 M26 固定 Game SHA、协议及同一测试包可用时，独立 Windows checkout，不 clone Generator、不需要模型环境/生成器进程/旧 mygal 源码、尽量离线。按真实命令导入包、编译、运行 Ren'Py、构建内部 Windows 发行包，在独立目录启动实际 exe，核对跨场景/分支、中文、GUI、存读档（跨进程）、回滚、音频触发与可听状态、项目/存档隔离；检查 Windows 路径/case/保留名/ZIP 安全负例。若当前 Windows 没有可合法访问的包，先跑同一协议合成公开 fixture，记录差异，禁止要求作者手工搬工程或擅自上传原音乐/立绘。
- 记录实际 SDK/OS/依赖、固定仓库与包 SHA、命令、实机/构建与安全检查、可打开本地路径；明确 audio audition unknown/pending 时不代替听感。仅提交脱敏报告 docs/windows/M26_game_independent_acceptance.md 与机器证据到旧 Windows 执行分支，或新 Game 验收分支（按交接约定）。不修改 Game 核心，不合并他人分支，不上传未经批准的构建、素材、密钥、生产文件。

## 共同结项条件

独立运行不是把两个目录都放在一个工作区里。须证明制作端不依赖游戏引擎源码/SDK、游戏端不依赖制作引擎/AI/网络，且同一生成器与游戏核心可用于另一项目，唯一业务接口是固定内容包与静态能力数据。不能真实隔离/跨端获取/运行时验收就如实 partial。原 MyGal 旧仓库保留管理与历史，未获批准不自动切换正式生产、不开展 M27。