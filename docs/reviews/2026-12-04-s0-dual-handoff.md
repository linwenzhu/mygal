# S0 双端交付审阅 · 2026-12-04
固定审阅对象 macOS [9b2b68e](https://github.com/linwenzhu/mygal/commit/9b2b68e3dc60d1a72c0f6c07056721e85ad31484)、Windows [6e76047](https://github.com/linwenzhu/mygal/commit/6e76047cb12f4f025e4b7bd656835a6ebc1ffe81)，管理基线 3ca93bc。依据源码、远端文件树、清单、工作流与报告；未独立运行软件、未目视审核图片/试听音频。
## macOS
bc003f3 固定干净工作树记录 64 pytest（代码提交描述63，以最终日志64为准）、5原生用例32断言、48 strict、10资产、1剧本/分镜通过；内部 staging 与公开阻断、--out 负例通过。源码确认新增/替换 S0 test_only:true、内部 strict、已有输出目录防护。接受 S0 有限安全修复，不再循环扩展。注意现有目录复用判断为 dedicated 后代而非精确 channel 路径，父级 symlink 未全检查；本轮实际集成一律使用新建不存在、无 symlink 的独立输出目录，保留原包，禁止覆盖任意目录；可随集成小修收紧，不单独启动新轮。未实际用新入口 SDK distribute。
## Windows
10项实际交付文件及清单各10条：A neutral/smile、B neutral/uneasy/smile、日夜背景、44.2565s ACE-Step BGM、0.22s按键、2.5065s雨声（后两项 numpy 合成），均 generated/pending、test_only:true。报告在固定核心临时副本替换素材后 Windows Lint 和5用例32断言通过；不等于最新内容分支正式导入/发行ZIP验收。远端有工作流、预览、音频原始 WAV 与截图，未见模型权重。6GiB RTX3060 Laptop，Illustrious XL v0.1 单图19–20s，背景30–38s；ACE-Step约19min，多数为加载。实测技术链基本通过。
## 尚未满足/限制
- 立绘实际为同种子 txt2img + 共用 alpha，而非冻结身体局部 inpaint；不能证明角色身体/构图逐像素一致。夜景为 img2img denoise0.82 + 调色，不能仅凭参数保证同机位。需作者查看预览；如不合格做最小修复。S2 对照必须验证真正 VNCCS/局部编辑，现有产物不能当该链路已通过的证据。Windows W01 指向 hardware.json 等未见远端，部分去背/音频脚本只在本地；补可复现脚本/固定权重哈希、VNCCS 实际安装与节点证据或明确未验证。音乐循环试听待审核。
- 许可仍全部 pending；Illustrious TERM_OF_USE 对双方输出归属有文字，非完整商业合规保证；ACE-Step MIT 文件不是单独权重许可的充分证据。Windows 补模型版本/权重与输出条款、去背工具来源，分别列内部测试使用与公开发行许可；SFX 自制合成可核查脚本。作者确认质量与相应权利后再批准，不替作者决定。
- Mac 最新导入器 dry-run 支持 pending；Windows 报告用了旧版拒绝待审的导入器，不算结构失败。需以最新 Mac 分支实际预检全部10项，核对哈希/媒体/ID，保留 Windows 原始交付和许可文档。不修改原始 pending 记录，另记作者批准决定，获批准后更新两清单、导入、回归、实际构建ZIP和双端实机；当前不得 apply 或公开发布。
## 下一步
Windows 优先提供可审核预览、复现和许可证据；Mac 取固定 Windows 交付与证据进行只读预检，准备审核单和集成。得到作者明确质量及内部使用许可确认后才 apply；重新构建 Mac/Windows 内部包，固定哈希，双端按两路线存读档、中文、音画、快进/回滚验收。S0 未通过，未合并 main；Codex 暂停；不启动 S1 正式生产。
