这是一项 MyGal 内部技术夹具的中文视觉小说写作对照。你在一个独立只读会话内，只能读取当前目录中列出的文件。禁止读取其他样本、旧稿、现有游戏、外部网页或正式记忆。禁止联网检索、子代理、插件子角色、工作树写入与其他外部动作。先读 characters.md、SC002.md、story/writing_style.md、shared-context.md。采用林遥可知范围，保留作者细纲及两人当前关系。出现冲突时以场景细纲和明确共同事实为准。

显式调用 $story-review 的 solo 模式和 $story-deslop 的只读诊断。实际读取 .agents/skills/story-review/SKILL.md 及 references/solo.md，以及 .agents/skills/story-deslop/SKILL.md 和适用参考。运行 node .agents/skills/story-deslop/scripts/check-ai-patterns.js --mode=short draft.md，记录实际退出和命中。不得用网页或平台评分，项目 AVG 规范优先。

正文目标约 750 个汉字，硬范围 650–850 个汉字。统计只计对白、旁白和选项里的汉字，排除说话人前缀、标题、路径标记。每条节拍单独一段，以“林遥：”“周宁：”“旁白：”或“选项：”起头，标签外不用加引号。不得主动提升为正式设置。不要输出开场解释、创作心得、自评、分镜、代码、思考或字数。用自然口语、停顿、行动和潜台词表达角色，谨慎使用心理解释。

读取 draft.md。独立做一次审稿，按细纲、人物声线、道具/时间与分支事实、口语、因果及字数给出带位置的发现。先列必须修订，再列至多三项有收益的建议。只给审稿意见，不重写故事，不打作者分数。
