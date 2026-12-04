# S0 macOS 核心审阅 · 2026-12-04
审阅对象 [0feddb9](https://github.com/linwenzhu/mygal/commit/0feddb90eda3cd149d86b33578d531a56c8ce9f2)，main 管理基线 c429a99。远端仅见 main 与 feature/s0-macos-core。依据仓库源文件与报告，未在本机重跑。
## 结论
核心接口可暂冻为 S0 测试契约；内部游戏证据基本通过，整个 S0 尚未通过。报告记录 Ren'Py 8.6.2、Oh Story v0.13.1 Codex 起稿/solo 审稿、原版 storyboard 9664c1a 和适配版实际调用、708 汉字、10 镜、48 台词/选项、25 pytest、5 原生用例32断言、mac 包跨进程19断言。Windows 包已构建而未真机验收；真实素材未交付；DSH 与完整 Oh Story hooks 未验证；文学和演出盲评未完成。作者尚未批准正式故事。
## 问题与优先级
- P0 集成：核心报告基线 e4b5899，核心树缺 docs/management 等管理目录，必须先在独立集成分支合并最新 main，保留双方文件；不得覆盖 main。README/AGENTS 中旧文档入口和分工需对齐。
- P0 Windows 需求：原任务要求 A 三表情，实际 SC001 请求 A neutral、B neutral/uneasy/smile、背景日夜、BGM 和两个 SFX；以核心 storyboard/asset_requests/SC001.yaml 为准，补齐 A smile（manifest 中尚有占位）并将其他实验列非阻塞。立绘 500×760 导出，角色归属 character_id 必填。BGM 目标30–60秒，20–30秒只作首次生成验证。
- P0 权限门禁：import_assets dry run 与 apply 都要求质量 approved/integrated 和许可 approved；未审先由 validate_assets 对交付目录做结构/媒体检查，作者确认后再导入。测试素材明确 test_only:true，不能自动转为可发行；当前 build 分类并未强制调用 --release 门禁，公开包前必须阻断 test_only、未批准剧本/素材和未纳入索引的文件。
- P1 校验缺口：check_dialogue 跳过缺失 .rpy，且只检查选项 jump，不核对普通段末跳转；严格集成模式须拒绝缺失/孤儿脚本并核对实际分支流。validate_story 检查可达与存在结束路径，尚不保证所有路径必结束；S0 可明确禁止循环。import_assets 未强制替换立绘尺寸与原锚点兼容，需加尺寸/锚点验收和负例。Markdown/YAML 漂移、跨场景跳转属于后续扩展，先保证 S0 单场景。
- P1 DeepSeek：已有 Codex 版写作/分镜成果，不重建；验证 oh-story-dsh 及共享 Skill 的真实调用，固定版本，复用当前契约，保持状态隔离。A/B/C 分镜已有输出，仅适配版可玩，不等于质量胜出。
- P1 Windows 包不在 Git 树，须从本机交付区安全传输并核对报告哈希，或用固定核心提交重建；记录真实来源，不虚构下载链接。
## 决策
暂不合并 main，不继续扩大 Codex 工作。DeepSeek 执行兼容性、真实素材和小型修复/集成；复杂问题再升级。S0 门禁仍需实际图像音乐、双方真机及作者审核。管理任务以 main 最新 docs/tasks 为准。
