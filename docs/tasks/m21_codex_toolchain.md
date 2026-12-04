# M21-C · Codex 分镜工具链与 Skill 研发（当前最高优先级）
作者明确：以后主动为Codex安排适合其能力的高价值工作，不再默认闲置。Codex是核心工程与可复用工具负责人；DSH是内容生产与独立验收负责人。本任务授权直接运行Codex，不需要DSH代为调用，不使用dsh-subagent-codex。Codex选择当前可用高质量模型/较高推理强度并记录可见配置；未知如实标明，不另开付费API。M19已完成，不重新写稿或读取匿名候选。
## 1. 接管与工作区
读取最新 origin/main 的 m20_visual_repair.md、m21_storyboard_skill_v2.md、macos_deepseek.md 与本任务。先检查 feature/m20-dsh-storyboard 最新提交及本机未提交成果，保留全部，不覆盖/清理其他工作区。若DSH已有R1代码，在其提交后以固定commit接管并优先复用；若尚未完成，基于M20固定 7eb7eb5736dec34bfe41a88369221b48e010afea 及运行时 8abf49280db9fdff3378280174183cbe46b35faf 隔离开发，不等待作者评分。原M20九份分镜、匿名映射、原入口、M19稿件、正式游戏都冻结。独立分支 feature/m21-codex-toolchain；仅Codex拥有M21核心编译器、状态模型、校验器、测试及实验Skill源文件的写权限。DSH停止同一文件的修改；其现有修复作为交接提交/独立补丁，不丢弃、不双方各自重写。记录实际基线与继承方式，禁止强推/合并main。
## 2. P0：共同演出层修复
按M20-R1的已知缺陷与验收要求实现，不重复制作9份导演分镜。获取/保全旧render_scene.py、convert_native_a/b/c.py、build_group.py、build_blind.py及实际依赖；若旧脚本仅DSH本地存在，由DSH在原分支提交可共享源码，Codex可先做控制场景和新Skill设计，不要求作者手传，不猜测缺失脚本内容。
- 建立轻量确定性状态（角色、可见性、sprite、表情、slot、底锚、scale、offset、alpha、动画、背景、音频、分支状态），明确事件前置条件与终态。修复双center、slow_zoom绝对对齐、move_center碰撞、step_back不复位、隐藏角色误重显、背景scene清层、分支状态丢失、重复show/动画等，避免隐式修改位置；选择明确的拒绝或可追踪安全降级，不静默掩盖。
- 用现有Ren'Py 8.6.2.26112614做最小实机控制样例；几何/状态与图像素材差分分开。验证相同tag表情替换、站位与缩放、alpha实际边界、进退场、背景保持、快进、回滚、存读档。负例必须证明坏输入被检测。以固定neutral可做几何测试，但不能称完整表情验证。旧素材若不一致，提出精确差分需求给Windows；统一素材与固定源稿，不能为某一组单独换图。真实日志和截图/时序采样入证据，不宣称目视未看过的画面。保持合法的原有对白/选项与控制流，原R1对照语义修订由DSH独立完成。
- 结构化scene.yaml唯一机器源，避免下游模型发挥；现有schema优先，必须变更时保留旧格式兼容、版本/迁移与负例。仅在M21隔离范围编写代码，核心合入待审。不造大型框架。
## 3. P0：设计可被DSH实际使用的Skill
按m21_storyboard_skill_v2.md固定上游：Drama Skills 028d8698c5ce18d66dba4d6e975fa82fb294869e（storyboard/review与相关references）、GalForge e80718864e6b0d6cfc95ee16cca72c2ebeb0872a（舞台、分支审读及视觉测试规范）、renpy-storyboard 9664c1af2d9e2920dcf1d00134e37417770984be（已有五文件），MyGal固定1dfc5c4。先阅读原始规则、定位能直接复用的模块与冲突；记录文件→规则→AVG适配→未采用原因，不重新造已有能力。不把短剧视频提示词/时长配额或网页引擎移入传统AVG。源代码本地固定检出，记录版本与来源；非商业本地实验不因商业授权调研停工，公开再分发边界仍遵守。
- 交付 evaluations/m21/skills/mygal-storyboard-v2/SKILL.md 和 mygal-storyboard-review/SKILL.md（独立职责），按需references、模板、短正负例。写作Skill负责情绪节拍、可见角色、固定站位、姿势/表情、起止状态、必要效果、唯一YAML与人读稿一致、稳定ID及缺资产需求。审查Skill独立读源稿、图像、状态轨迹，定位到route/line_id/shot_id，证据、影响、修复要求、责任层、Blocker/Major/Minor/Note，不直接改稿。
- 规则明确：静态是合法默认，表情必须有情绪变化依据，听者反应有上下文，不按每句/说话人切镜；站位与表情分离、无目的动作禁止、状态可追溯、分支汇合独立处理。对机械不变量由程序强制，不仅自然语言提醒。保持作者审美裁决，不滥用特效或抹掉所有有效演出。
- DSH兼容性：标准SKILL.md frontmatter、相对路径、可按需读取reference，无Codex专有工具、subagent插件、隐藏个人记忆、硬编码账户或API。提供从固定源安装/检查/卸载的可复现命令与失败处理、独立审查提示模板。Codex先做最小自测与合成正负例，不代替DSH真实加载和内容创作。DSH最终以独立会话验证native load或显式read fallback（实际方式分别记录）。
## 4. P1：审查既有写作Skill与通用回归
读取固定mygal-avg、Oh Story现有适配及M19任务约束（不看候选原文/映射/评分），审查是否适合DSH常规使用、稳定输入与输出、独立审稿、人物与路线知识隔离、禁止擅改正式内容。只修明确的工具/格式/规则缺陷或给出最小建议；不因未经盲评的主观偏好替换正式写作Skill，不启动新的剧本实验。建立轻量可重复Skill检查：frontmatter/引用可达性/输入输出/正负例/运行能力/版本记录。不要做通用Agent框架或大规模benchmark。P0优先，P1未完成如实报告。
## 5. 交付/交接
提交 feature/m21-codex-toolchain：evaluations/m21/skills/、tools/、tests/、fixtures/、upstream-lock.json、source-reuse.md、HANDOFF.md、evidence/codex/、docs/macos/M21_codex_toolchain_acceptance.md；必要R1补丁/生成脚本独立注明来源。HANDOFF含固定源码commit、准确文件路径、依赖/安装与调用命令、输入/输出契约、测试命令、已知限制、真实运行日志、两种Skill的DSH调用方法、如何从固定提交自动构建。对照组R1-C的导演语义由DSH保持原设计最小修订；Codex不产出M21正式候选，不接触M19盲评，不代替作者评分。
提交后提供准确commit与交接报告；DSH可自动检出固定commit，在独立feature/m21-storyboard-v2工作树执行创作/审查/实机验证，不等待作者手传。出现DSH使用问题，DSH记录最小复现并在自身分支保留证据，由Codex统一修工具；常规内容问题DSH自行解决。Codex完成本轮后由指挥安排下一项高价值任务，不再默认长期暂停；避免无必要消耗额度。免费小依赖自主安装，局部阻塞先排查/继续独立事项，不绕过系统/宿主权限、不付费、不公开内部包、不合并main。
