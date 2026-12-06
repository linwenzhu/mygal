# S0-W · Windows DeepSeek Harness
目标：RTX 3060 上实际验证 AI 美术和音乐生产，交付可复现素材，而不是只调研。读取 ../management/ 与 ../dependency_research.md。分支 feature/s0-windows-assets；拥有 docs/windows/、handoff/windows-s0/，不改游戏核心/公共契约。

## W01–W04 环境与工具
- 实测 nvidia-smi（型号、专用显存、驱动）、CPU/RAM/磁盘、Git/Python/uv/Node/FFmpeg、代理及现有环境。按 6/8/12GB 实际情况选最小工作流。
- ComfyUI NVIDIA 便携版优先；实际验证 CUDA、启动、最小图像输出。候选 v0.47.0。
- VNCCS 候选 3.4.4 / 3.3.0，节点与工作流同一兼容快照；先验证 Character Creator、Emotion Studio、局部重绘、透明背景。
- 调查 Anima/Illustrious 等具体权重，只下载第一轮必要模型；记录 checkpoint/VAE/编码器/LoRA 的来源、版本、许可、大小和校验值。按最新 Windows 自主执行规则在预算内直接下载必要免费组件；超预算/付费才需人工决定，不盲装全部。

## W05–W06 实际素材
- 临时角色 A：参考图、自然/微笑/生气三种立绘；同底图局部修改表情，固定身份、姿势、服装、画布、站位；透明 PNG。角色 B：基础立绘，角色明显可区分。制作对照预览。
- BG_TEST_ROOM_DAY、BG_TEST_ROOM_NIGHT（或黄昏，记录实际时段）及第二地点背景，1920×1080，空间结构一致。双人 CG 为非阻塞扩展。
- 记录工作流 JSON、节点版本、种子、提示词、采样、参考和遮罩、显存峰值、耗时、尝试次数、失败及人工修图。不要用独立随机人物冒充差分。

## W07–W08 音乐与后处理
- ACE-Step 1.5（候选 v0.1.8）独立 Python 3.11/3.12 环境，按显存验证 2B Turbo 或低显存路径。图像和音频任务分别运行。
- 实际生成 20–30 秒轻柔无歌词纯音乐 BGM_TEST_DAILY；温馨/悲伤扩展不阻塞。保留 WAV，FFmpeg 转 Ren'Py 可用 Opus/OGG；检查时长、采样率、削波、三次循环接缝。普通测试音不得冒充 AI 生成。
- 图像检查透明度、尺寸和对齐；保留原始文件。

## W09–W10 交付及实机
handoff/windows-s0/{manifest.yaml,licenses.yaml,characters/,backgrounds/,cg/,audio/,workflows/,previews/}。
ID：SPR_TEST_A_CASUAL_NEUTRAL/SMILE/ANGRY、SPR_TEST_B_CASUAL_NEUTRAL、BG_TEST_ROOM_DAY、BG_TEST_ROOM_NIGHT、BGM_TEST_DAILY。manifest 每项 asset_id/type/relative_path（相对交付根）/dimensions 或 duration/source/model_version/quality_status/license_status/sha256；授权独立记录。临时质量待审核，不冒充作者批准。允许共享的小型测试成品可提交，其他提供明确交接方法及清单。禁止权重、密钥入库。
从固定源码自动本地构建并验证 Windows，不等待 Mac ZIP，不要求手工传输；缺输入时先做其它独立任务。

## 验收
docs/windows/W01_environment.md、docs/windows/S0_windows_acceptance.md（真实命令/版本、输出路径、日志、失败、资源用量、许可和人工待审）。提交独立分支并报告 commit。DeepSeek 不能解决的 CUDA/自定义节点问题整理最小复现、错误栈和尝试记录，由 ChatGPT 决定是否升级 Codex。不要等待其他端即可开展独立任务。

## 最新追加指令（优先于前文不一致项）
核心分支已提交 0feddb90eda3cd149d86b33578d531a56c8ce9f2，无需等 Codex。先读取该固定提交的 handoff/README.md、story/fixtures/characters.md、storyboard/asset_requests/SC001.yaml、assets/manifest.yaml、docs/macos/S0_macos_acceptance.md。可用 git fetch origin feature/s0-macos-core 并 git show 指定提交:路径，不覆盖本分支。
第一优先完整替换《闭馆前》：A neutral/smile；B neutral/uneasy/smile；日夜同构图背景；BGM_TEST_DAILY 30–60秒（20–30秒仅初测）；SFX_TEST_TAPE 和 SFX_TEST_RAIN（具体时长、内容见需求）。立绘导出500×760、固定锚点、character_id 必填，日夜1920×1080。A angry、额外背景、双人CG为扩展实验，不阻塞。清单根键 assets/licenses，许可字段 status/terms/evidence；所有测试资产 test_only:true，先 generated/pending，作者审美与许可审核后再批准。生成后不能由 Agent 自行把质量标为 approved。Windows ZIP 不在远端 Git，联系作者传输报告所列内部包或用固定核心提交重建。实际运行并记录两条路径及读档。未完成任务如实报告。

## 2026-12-04 22:24 最新调度
macOS 内容端 dd53c85 已通过独立验证；当前主要阻塞为 Windows 真实素材。原 10 项需求不变，以 SC001 固定需求为准，先交可审预览、实际生成工作流、清单/许可证据、GPU 与日志；可以分批先交已完成素材，不必等待额外实验。生成失败须记录阻塞，不能用占位冒充真实产物。全部测试素材明确 test_only:true，作者审核前不标 approved。集成使用内容端最新导入器；Windows 实机需使用实际内部测试包（源包未在仓库，向作者取或按固定代码重建）。Mac 端等待交付，不必等待额外 Codex 开发。

## 双端交付后的最新任务（优先）
6e76047 已收到10项，不重复生成。补齐可复现去背、音效、音乐后处理脚本/版本/权重哈希和许可来源（含去背权重、ACE-Step 权重与输出条款、Illustrious 条款），标明内部使用与公开发行分别待审；不要自行批准。补 VNCCS 实际安装/调用证据或明确未完成，不把同种子 txt2img 宣称为局部 inpaint。现有预览交作者，只有被判不合格才按固定底图局部编辑最小返工。等待 Mac 最新预检、作者批准和集成 ZIP 后，核对 SHA256，在 Windows 实机跑两路径、跨进程存读档、中文、音频、快进/回滚与显示，记录证据；旧核心临时副本通过不可替代最终包。无需新增扩展素材、模型或重复调研。

## 最新追加 · W11 表情差分专项（S0 必做）
e5259e7 的复现与许可资料已审阅，不重复。立即执行 [W11 独立任务书](windows_vnccs_expression.md)：真实运行 VNCCS CharacterCreator/Clothes/Emotions，固定同一角色生成六种表情，A 原同种子与 B 原生对照，必要时 C 独立局部编辑，客观 mask 外像素/alpha/锚点差异、预览及切换实测。隔离实验，不覆盖已集成的10项旧素材。原生失败如实记录，不以配置探针或普通工作流冒充。并行接收 Mac 本地 MyGal-S0-win.zip（SHA256 ac7868ce657600feea4745532a34ba100aa1249cf12bdd4e18b561e4d0c7f472），先核对哈希再实机验收同包。提交两个独立报告，不自行批准、不合并 main、不调用 Codex。

## 最新交付规则：禁止要求作者手工传文件（覆盖所有旧 ZIP 传输指令）
作者要求所有跨端交付自动化。MyGal 当前 GitHub 仓库为 public，S0 内部测试包尚未获公开发行批准，禁止将 ZIP 上传 public Releases、公开网盘、Git LFS 或直接入 Git。既有文件不追加公开传播。无需改变仓库可见性、创建新仓库或配置额外账号。
Windows 端直接从 GitHub 拉取已集成固定源码 commit 8abf49280db9fdff3378280174183cbe46b35faf（证据提交 1dfc5c4bd911ad814044c368b32173d004a36212），在单独 detached worktree 中重建 Windows 内部包；不得覆盖 Windows 素材分支。使用 Ren'Py 8.6.2.26112614、uv sync --locked、项目现有 build_entry --channel internal --sdk <SDK绝对路径> --packages win；默认使用该独立 worktree 中尚不存在的专用输出目录，不传入现有目录。先核对固定源码 commit、已集成10项清单 SHA256 和导入文件实际哈希，再运行 pytest、strict、Lint 和原生测试；实际构建、解压、运行 Windows ZIP，记录本地生成的 ZIP SHA256、两个分支、存读档/两路径/中文/音频/回滚/显示实机结果。若 Windows SDK CLI 参数不兼容，从本地 SDK 文档及实际 launcher 核实并使用安全等效命令，不绕过门禁。
Windows 重建包的 ZIP SHA256 可以不同于 Mac 原先构建的 Windows ZIP（时间戳、构建环境等），禁止宣称是 Mac 原 ZIP 字节级同一包；本轮验收口径变更为同一固定源码、同一资产哈希、同一 SDK 版本下各自构建并真实运行，两端记录各自包哈希。Mac 已有包验收证据不重跑，保留本地旧 ZIP，仅需确保证据和源码可获取。若必须验证同一个二进制包，以后在用户明确批准私有访问受控渠道后由执行 Agent 自动上传下载；当前无需该条件，不要求作者手动传文件。W11 继续并行、不覆盖旧集成资产。不得公开发行、调用 Codex 或擅自合并 main。

## 最新审阅调度：W11/W12
2c3355b已审阅。W12同源Windows实机核心通过，不重建/重跑；61 pass/3权限失败如实保留，CRLF/权限兼容性列欠账，不改系统权限。W11 A/C六表情证据保留，B原生角色生成已跑通但表情缺节点。（历史调度，已由最新自主执行规则及 W11 实际完成状态取代。）不重新生成A/C、不默认下载SAM或大模型；若仍阻塞报告并请求作者决定替代C。不要覆盖旧素材、自动批准或合并main。

## 最新执行规则（覆盖前文）
必须先读 [Windows 自主执行规则](windows_autonomous_execution.md)，例行安装、下载、调参、故障修复与独立分支提交无需逐项请示。W11 原生 6/6 技术完成 0319eb744c9f410ee5962738f8e735eef9fb4f13，W12 已完成，不重复实验。作者审美/公开许可留待独立审核，不是技术任务阻塞。
## 下一项：W13 最小服装/姿态一致性验证（非正式生产）
利用已跑通的 VNCCS，验证当前测试成年角色的 Clothes/Additional Poses 能否在固定角色档案下产出正常日常服装及一张不同姿态的透明立绘；各先一张，复用固定模型与现有配置，不新增角色/正式服装设定，不批量生成。若原生失败，按自主规则尝试必要依赖与有限修复，保留失败并用现有普通局部编辑/参考约束做最小替代，明确非原生。重点解决原生底图衣着与预设不符的问题，记录身份/服装/姿态/锚点/透明度、耗时和实机单场景展示；无审美评分不阻塞技术结项。输出 docs/windows/W13_costume_pose.md、可复现工作流与本地可打开预览；仅明确可公开共享的脱敏证据入自己分支，未批准素材留本地，不再把内部全身图上传 public Git。W11既有结果冻结不覆盖。若 M20 构建脚本已补齐且可从远端检出，则另以固定源码自动在 Windows 构建匿名试玩（不读取M19、不揭盲）；脚本仍缺则记为依赖未就绪、继续W13，不重建分镜设计。不调用Codex、不合并main。


## 最新任务：W14
6991938 已审阅，QI2下载和原生Clothes完成、静态参考Additional Poses部分通过，完整Pose Studio仍阻塞。执行 [W14角色一致性](w14_character_consistency.md)，复用已有模型和成品，优先同底表情差分、换装/姿态、锚点和实机切换。不得升级系统驱动、批量重抽、上传未批准彩色图或覆盖原素材。只提交 Windows 独立分支。


## 最新任务：W15 音乐专项
执行 [W15](w15_music_generation.md)，继续 feature/s0-windows-assets，从14aa832核对已有成果。复用W05/W06 ACE-Step 1.5 Turbo和FFmpeg，六首GAL不同情绪纯音乐，串行生成、统一循环与音量、独立Ren'Py试听场景、作者总分/备注。原始音频/成品/试听工程本地保留，公共Git仅脚本、脱敏清单和证据。无新大型模型下载、驱动升级、付费API或正式游戏修改，不重复W14；不干扰M24。


## 后续任务：M26-E 独立游戏验收（W15之后）
当前 W15 继续优先；随后按 [M26-D/E](m26_dsh_independent_acceptance.md) Windows 部分和固定Game SHA/内容包独立checkout运行、构建并启动exe，验证无需Generator/模型环境/旧工程，中文、分支/跨场景、存读档与音频。可以先零费用核查环境和现有素材接口；不重做W14/W15，不干扰W15、不新增下载或付费。
