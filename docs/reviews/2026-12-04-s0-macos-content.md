# S0 macOS DeepSeek 内容端审阅 · 2026-12-04 22:24（北京时间）
固定审阅对象 [dd53c85](https://github.com/linwenzhu/mygal/commit/dd53c85237f29a07f8b8ffc07a62f1c5d3564e56)。该分支已合并旧核心和 949b3cc 管理基线；未见 Windows 远端分支。依据仓库报告、日志及源代码静态审阅，未独立执行测试。
## 结论
macOS 独立任务基本通过，S0 整体未通过。DSH 0.2.2-rc.5 + @oh-story/dsh 0.1.30 桌面插件实际安装；项目 Skill 可识别，oh_story_role 实际调用两次（首轮缺材料，第二轮内联后成功）；SC002 候选 686 字、35 行，原版7镜、适配8镜，临时副本 schema 校验成功。SC002 未做 .rpy、未试玩、未进入正式状态，非正式文学质量结论。SC001 基准未改。报告记录 pytest 41、原生5用例32断言、strict 48 项通过；发行门禁预期失败。合成素材包演练不代表真实生成或导入。
## 限制及证据修正
- M03 明确 oh_story_bundled_reference 仅工具声明可见，未实际单独调用；验收总述误写为已调用。按 M03 与 telemetry 为准。桌面 UI 未验收；headless 缺 webServer，插件不激活；同名项目 Skill 优先，插件原生 hook 不覆盖 story/，长期记忆自动更新仍未验证。无需强制启用整个插件工作台。
- test-results.txt 标注测试时 HEAD 为 54faab6（后续提交前工作树）；建议最终固定 commit 再做一次干净复验，保留日志，不把当前日志称为独立复跑。
## 残余工程缺口（有限任务，交 DeepSeek）
1. P1 import_assets.py 的 installed = {**row,...} 仅保留 incoming 的 test_only；如果替换 test_only 占位时 incoming 遗漏或为 false，可丢失隔离标记。对 S0 交付强制 true，替换既有 test_only 不得隐式降级；正式转正另经作者批准。加缺字段/false负例。预检文档也误说 test_only 直接失败：实际内部导入只要求双批准，test_only 应允许内部使用、禁止公开发行。
2. P1 release_gate.py 为独立命令，README 约定并非强制打包；增加明确公开构建入口 fail-closed（先 strict、素材、分镜及 release gate，再构建），内部包独立，禁止宣称任意 Launcher 构建均强制拦截。release gate 尚未校验所有脚本语义，只覆盖 generated 带 label 的场景及 images/audio。旧素材替换后仍在 game/，会成为未索引媒体；制定安全清理/隔离与干净构建流程，不删除原交付。不需要现在重做全发行框架。
3. P2 strict 检查段末与目标存在，但未阻止段内提前 jump/return 或跳转到合法却非源稿目标；S0 限定语法，补反例，明确不是通用 Ren'Py AST。后续跨场景、复杂条件分支再扩展。
4. P2 isolated DSH_HOME 的凭据副本虽 gitignore，仍需避免重复存放，检查未入库；不输出秘密。保留项目级共享 Skill 路线。
## 调度
Mac 完成上述小修与干净复验后暂停等待真实素材，优先节省调用额度。Windows 唯一主要阻塞：先交 10 项 SC001 真实素材及作者可审预览、许可和真实工具验证；无远端分支并不代表本地未工作。作者确认后，Mac 导入并重建内部包，Windows 真机验收，双方复查后决定 S0 合并；Codex 暂停。S1 盲评须同模型同输入同条件，不把不同场景的 SC001/SC002 当模型对照。正式题材未定。
