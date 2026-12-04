# 技术与管理决策日志
2026-12-04

| ID | 决策 | 状态/依据 |
|---|---|---|
| D001 | Ren'Py 8.x，固定剧本离线 AVG | 已定；8.6.2 为历史候选，实际锁定待实测 |
| D002 | Oh Story 为创作基础；优先 oh-story-dsh | 已定方向；DSH 插件、hooks、审稿和状态机制待验证；Codex 版本作备选 |
| D003 | 直接复用 renpy-storyboard，不部署完整 renpy-agent | 用户已确认获得 Skill 复用授权；授权证据和修改/公开分发范围仍需登记，不扩展到整个上游 |
| D004 | Windows RTX 3060 负责 ComfyUI/VNCCS/ACE-Step，Mac M3 16GB 负责剧本及集成 | 已定；Windows 显存待测，Mac 历史约26GiB剩余磁盘需复测 |
| D005 | DeepSeek Harness 主执行，Codex 核心工程，ChatGPT 指挥/审阅，作者最终批准 | 已定；Harness 兼容性及产出质量待实测 |
| D006 | 单一数据源、Markdown/YAML、Python+uv、Git，无运行时 AI/数据库/前后端框架 | 已定；数据协议待冻结 |
| D007 | 模型与服务逐项核查授权、版本、真实运行 | 已定；所有付费须作者确认；Windows 免费必要下载按最新自主规则预算执行，其他端原规则不变；代码许可不等于模型/输出许可 |
| D008 | 管理文档由 ChatGPT 写入，执行端独立分支、验收后再合并 | 已定；main 只放已确认管理基线及审阅后代码，不强推 |
| D009 | 1500 字 PoC → 3000 字切片 → 12000 字 Demo | 已定方向；预算/工期/素材量是估算 |
| D010 | 暂不决定正式题材和人物 | 等待作者 |

历史研究保留于 ../dependency_research.md，不将后来获得的授权伪写为当时已知事实。

## 最新交付规则：禁止要求作者手工传文件（覆盖所有旧 ZIP 传输指令）
作者要求所有跨端交付自动化。MyGal 当前 GitHub 仓库为 public，S0 内部测试包尚未获公开发行批准，禁止将 ZIP 上传 public Releases、公开网盘、Git LFS 或直接入 Git。既有文件不追加公开传播。无需改变仓库可见性、创建新仓库或配置额外账号。
Windows 端直接从 GitHub 拉取已集成固定源码 commit 8abf49280db9fdff3378280174183cbe46b35faf（证据提交 1dfc5c4bd911ad814044c368b32173d004a36212），在单独 detached worktree 中重建 Windows 内部包；不得覆盖 Windows 素材分支。使用 Ren'Py 8.6.2.26112614、uv sync --locked、项目现有 build_entry --channel internal --sdk <SDK绝对路径> --packages win；默认使用该独立 worktree 中尚不存在的专用输出目录，不传入现有目录。先核对固定源码 commit、已集成10项清单 SHA256 和导入文件实际哈希，再运行 pytest、strict、Lint 和原生测试；实际构建、解压、运行 Windows ZIP，记录本地生成的 ZIP SHA256、两个分支、存读档/两路径/中文/音频/回滚/显示实机结果。若 Windows SDK CLI 参数不兼容，从本地 SDK 文档及实际 launcher 核实并使用安全等效命令，不绕过门禁。
Windows 重建包的 ZIP SHA256 可以不同于 Mac 原先构建的 Windows ZIP（时间戳、构建环境等），禁止宣称是 Mac 原 ZIP 字节级同一包；本轮验收口径变更为同一固定源码、同一资产哈希、同一 SDK 版本下各自构建并真实运行，两端记录各自包哈希。Mac 已有包验收证据不重跑，保留本地旧 ZIP，仅需确保证据和源码可获取。若必须验证同一个二进制包，以后在用户明确批准私有访问受控渠道后由执行 Agent 自动上传下载；当前无需该条件，不要求作者手动传文件。W11 继续并行、不覆盖旧集成资产。不得公开发行、调用 Codex 或擅自合并 main。

## D011 · Windows 有限自主执行
按作者减少阻塞的要求采用 [Windows 自主执行规则](../tasks/windows_autonomous_execution.md)。在专用环境内免费必要依赖/节点/权重、配置修复、分支提交默认执行，先做替代及独立工作；仅高风险/预算超限/创意发行等真正决策需集中请示。技术完成与作者审美/发行授权分离。不得绕过宿主权限确认、付费、改系统安全或擅自公开。默认任务下载预算10 GiB、预检后剩余20 GiB为本轮管理设定，后续可按作者要求调整。
