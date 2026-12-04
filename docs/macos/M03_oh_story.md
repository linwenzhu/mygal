# M03–M06 · Oh Story 安装、适配和真实调用

使用 v0.13.1，固定提交 `545d022adfe00484d98d415747db7210c8a787aa`，MIT，Node.js 18+。本机在 `.local/oh-story/` 保存仓库，用 `.agents/skills/` 中的链接提供 `story`、`story-setup`、`story-short-write`、`story-long-write`、`story-review`、`story-deslop`。每次安装检查源、提交及技能目录一致性。 [上游源码与许可](https://github.com/zenstory-ai/oh-story-claudecode/tree/v0.13.1) · [Codex 安装说明](https://github.com/zenstory-ai/oh-story-claudecode/blob/v0.13.1/docs/hosts.md#codex)

上游另提供 `$story-setup` 完整部署路径。已检查它会修改项目 AGENTS、部署标记、项目级 hooks、自定义 agent 及参考资料。S0 使用其仓库加载方案，并采用 solo 审查。完整 hooks 在项目启用及信任后另行测试。全局 Codex 配置保持原样。

```sh
bash tools/install_skills.sh
codex exec --ephemeral --json -s read-only --ignore-user-config
node .agents/skills/story-deslop/scripts/check-ai-patterns.js --mode=short <草稿路径>
```

- 起稿实际调用 `$mygal-avg` 并读取 `$story-short-write`。对话记录验证了对适配规范、人设、细纲和上游笔法参考的读取。原始输出见 [SC001 初稿](../../story/fixtures/reviews/SC001-initial.md)。
- 独立会话实际调用 `$story-review` 的 solo 模式与 `$story-deslop`，核对视角、角色声线、分支互不泄漏及道具动作。诊断脚本退出码 0，标准输出为空。 [单人审稿](../../story/fixtures/reviews/SC001-solo.md)
- 首轮修订补全两条跳转并修正两处道具动作。最终文本和选项708 个汉字，技术冻结为 internal_test，状态 reviewing。 [修订记录](../../story/fixtures/reviews/SC001-revision.md) · [规范稿](../../story/fixtures/scripts/SC001.yaml)
- 用原版和适配版保留对照接口。创作按路线复用上游 `追踪/_tracking-state.json`，正式稿经作者确认后才更新连续性。本次测试稿未写入正式记忆。 [AVG 规范](../../story/writing_style.md) · [三组对照](../../evaluations/README.md)

[显式调用和命令退出记录](evidence/codex-invocations.md)
