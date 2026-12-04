# M19 · DSH 端剧本创作对照（B/D 组）

本目录是 [M19 任务书](../../../docs/tasks/m19_writing_model_comparison.md) 中 DeepSeek Harness 端的交付：**B 组（直接创作）** 与 **D 组（Oh Story 0.13.1 + mygal-avg）**，三题各一篇，共 6 份。

## 固定条件

| 项 | 值 |
| --- | --- |
| 管理基线 | `origin/main` `635d510`（本分支起点） |
| 固定内容提交 | `1dfc5c4bd911ad814044c368b32173d004a36212`（只取允许输入，不合并） |
| 人物/细纲/文风 | 从固定提交抽取，快照与哈希见 [inputs/](inputs/) 与 `inputs/input-hashes.json` |
| 共享事实 | SC002/SC003 共用 [inputs/shared-context.md](inputs/shared-context.md)（磁带已归还、窗外天黑、同意下次再见；SC002 次日下午；SC003 小幅信任） |
| 模型 | DeepSeek Harness 会话内 `deepseek-official/deepseek-flash`，思考强度 `high`（即任务书所述 DSH Flash High） |
| Harness | DSH 0.2.2-rc.5 |
| Skill（D 组） | `mygal-avg`（固定内容提交）与 Oh Story 0.13.1（上游固定 `545d022adfe00484d98d415747db7210c8a787aa`） |
| 隔离 | 每题独立新会话；材料以路径白名单给入；禁止读取历史样稿、旧评审、其他样本、游戏/分镜代码与联网；写作输出由会话自己落盘 |
| 流程 | 一次初稿 → 一次独立审稿 → 最多一次修订；只盲评修订稿；不因质量重跑 |
| 字数 | 650–850 汉字（对白+旁白+选项），另记录含标点字符数 |
| SC001 选项 | 文字与跳转固定：`留下来，听完这十秒。→ sc001_stay`、`先把磁带交还给她。→ sc001_return` |

## 目录

```
inputs/                 输入快照、共享事实、哈希
D/SC00X/                D 组：prompt-writer/review/revision、draft.md、review.md、final.md、run.json
B/SC00X/                B 组：同规格
```

`run.json` 记录模型实际标识、思考强度、DSH/Skill 版本、各阶段耗时、汉字/字符数、工具使用、偏差与未知项（token/费用可见性等）。生成时的中间工作目录在 `.local/m19/isolated/`（gitignore，不入库）。

## 边界

- 不修改正式剧情、`game/`、`story/`、`storyboard/`；本分支只有本目录的实验交付。
- 不读取 Codex 端实验结果，不调用 Codex；不合并 main。
- 不判断胜负；作者盲评后由 ChatGPT 汇总。
