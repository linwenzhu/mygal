# macOS S0 第二轮修复审阅 · 2026-12-04
审阅固定提交 [46de258](https://github.com/linwenzhu/mygal/commit/46de258c9f1b2f08d0f5be5d77624a981356e4e1)，代码提交 8c0687e，管理基线 7bbcd0f。静态审阅及提交证据，不独立重跑。
## 已验证证据
52 pytest、10素材、1剧本/1分镜、48 strict 台词选项、Ren'Py Lint 0、5原生用例32断言。独立 detached worktree 固定 8c0687e 复跑；内部 staging 实际成功，公开 dry-run 预期拦截，尚无新构建入口实际 ZIP/真机证据。预检列待审，apply 双批准，替换已有 test_only 素材强制保留；限定 S0 语法检查提前跳转，非通用解析器。
## 新发现：集成前必须修
P0 tools/build_entry.py stage_build 使用 _reset_dir 对用户指定 --out 递归删除；仅禁止源根/祖先及 game/ 内，--out 指向 story/、assets/、handoff/、.git 或任意现有外部目录仍可能删除数据。不得对现有任意目录运行该入口。限制输出到专用 .local/build/<channel> 或新建不存在的目录，复用目录必须有本项目构建标记且在受控位置，拒绝 symlink/危险路径；加临时目录负例保护真实源文件，不对真实源树做删除实验。内部分发之前完成。
P1 plan_handoff 仅继承已有 test_only；全新 S0 ID 未携带该标记仍可漏过，应在 S0 交付路径强制 true 或拒绝，新增负例。公开 gate 对旧未索引媒体先阻断，内部 staging 会排除；正式公开构建前仍需明确旧文件隔离策略，暂不阻塞内部 S0。
P1 internal gate 当前使用非严格 check_dialogue，最终内部集成包须使用 strict 或先严格检查；实际 SDK distribute 入口只静态确认参数，日志仅证明 staging，不证明新入口已成功产出 ZIP，真实素材到位后实际构建及双端测试。
## 决策
除 P0 安全修补及小型 S0 标记/严格检查外，不再扩展工程。Windows 远端仍无分支，不推断本地未工作。等待真实 SC001 素材、人工审批及双机验收。Codex 保持暂停；S0 整体未通过，不合并 main。正式发行门禁扩展留待后续。
