# M21 上游规则复用

固定版本和逐文件 SHA-256 见 [upstream-lock.json](upstream-lock.json)。MyGal 在当前试验实现中运行自己的 Ren’Py 代码。上游全文和运行时保留在本地检出，四个版本均由工具核实。

| 源文件与规则 | 实际复用 | 适配边界 |
| --- | --- | --- |
| Drama 分镜 SKILL、shot-craft SHT-01/02/08/12 | 轻量单场、按情绪节拍分镜、起点→动作→终点、反应有上下文、悬念按渠道揭露。创作 Skill 的前两遍以此组织。 | 放弃模型秒数、切镜密度、电影运镜、首尾帧视频提示。玩家决定文字停留时间。 |
| Drama blocking-playbooks SHT-13/15、continuity-and-locks CON-01/02/07 | 记录左右、在场与画外、衣着、道具和背景时段，确认 UI 不挡关键内容。只记影响后续的净变化。 | 双人正视舞台使用 MyGal 左右，编译器用实图 alpha 检查。无镜头轴线、视频参考配额或造型锁软件依赖。 |
| Drama storyboard stage-contract、format-spec | 保留稳定镜号与来源。结构硬门禁由编译器做，语义要求由独立审查证实。 | 沿用 MyGal ID 及 YAML。人读稿从 YAML 生成，无第二套机器格式。 |
| Drama review SKILL、stage-contract REV-02/03/09、rubric-visual-motion、generated-media | 独立只读问题单、严重等级、源稿/状态/真实画面三方核对、修复归属和复审。静态合法。 | 没有剪辑回炉和视频评级。低严重度建议不会升级为机械失败。 |
| GalForge SKILL、engine-notes 舞台和测试 | 继承未变的舞台属性，明确进退场，分开验证脚本、画面、可达性和真实引擎。 | 用 Ren’Py scene list layer + ATL，逐路由引擎回放。没有 JS 运行时、绘图代理、配音或网页依赖。 |
| GalForge consistency-review §10–13、character-writing §4、defaults-check 画面声音 | 逐路径读汇合、画外标记、姿势/表情与旁白一致、优先报告有依据的偏差。 | 省略每几句变脸、商业写作指标、默认特效用量和子代理部署。依据文字节拍选择演出。 |
| renpy-storyboard SKILL、原版模板、full-inventory、effects-catalog、renpy-mapping | 事件顺序、画面/声音/互动齐列，注册能力作为选用上限。参考中的 ATL、切换、分支映射仅用于核对。 | 没有下游编码模型补意图。旧绝对坐标效果由同一组相对 ATL 关键点产生可预测终态。 |
| 固定 MyGal schema、mygal-storyboard、清单及核心验证器 | 沿用同一注册表、源稿和角色/素材校验、strict 文本/跳转。 | 实验 V2 只加版本、理由、源行锚点和画外标记。正式仓库协议保持原版。 |
| Oh Story 写作、solo 审查、deslop | 保留写作纪律、独立审查、诊断和作者文风层级。见 [写作适配审查](writing-skill-review.md)。 | 商业网文模板、代理与作者记忆仅按实际授权和 AVG 适用范围由调用方裁决。 |

DSH 原 R1 的 alpha 外包围框、动作前置条件、段首显式快照和回放检验作为共同底座。沿用其真实坐标校验结论，将 bbox 换算修正为 Ren’Py xalign 在精灵缩放后剩余空间中的对齐。复用固定数据并按两条路线执行；编译器不重写原分镜。
