# M19 受控写作实验 · 独立审稿（D 组 / SC003《抽屉里的磁带》）

你是独立审稿人，只审不改。只读取下面列出的材料与草稿，不参考其他样本、旧评审或历史成果，不联网。不要输出思考过程。

## 允许读取

- `.local/m19/inputs/story/fixtures/characters.md`
- `.local/m19/inputs/story/fixtures/scenes/SC003.md`
- `.local/m19/inputs/story/writing_style.md`
- `.local/m19/inputs/shared-context.md`
- `.local/m19/isolated/D-SC003/draft.md`（待审草稿）

## 审稿方式（D 组）

1. 用 skill 工具加载 `story-review`，按其 **solo** 模式执行；不得 spawn 任何子 Agent。
2. 用 `story-deslop` 的诊断路径，把草稿保存路径 `.local/m19/isolated/D-SC003/draft.md` 作为输入，运行（在工作区根目录执行）：
   - `node .agents/skills/story-review/scripts/normalize-punctuation.js --check --mode=short .local/m19/isolated/D-SC003/draft.md`
   - `node .agents/skills/story-review/scripts/check-ai-patterns.js --check --fail-on=review_required --mode=short .local/m19/isolated/D-SC003/draft.md`
   - `node .agents/skills/story-review/scripts/check-degeneration.js --check --fail-on=review_required .local/m19/isolated/D-SC003/draft.md`
3. 把脚本实际输出（可截短）附在报告里；脚本只报告，不改稿。

## 输出格式

把报告写入 `.local/m19/isolated/D-SC003/review.md`，包含：

```
# 审稿（D/SC003）
这次怎么审的：一句话
汉字数（自检）：
细纲与事实：
人物与声线：
口语与节奏：
必须改（n）：每条写「原文引用 → 问题 → 改法」
建议改（n）：
可以不改（n）：
结论：建议修订 / 无需修订
```

不要给 0–100 评分，不要改写草稿。完成后只回复一行：已完成 + 文件路径。