# M03 · Oh Story DSH 安装与实际调用验证

2026-12-04 · 分支 `feature/s0-macos-content`

## 结论

`oh-story-dsh` 已真实安装并在运行中的 DSH 桌面会话里生效，`oh_story_role` 子角色和插件内置参考已实际调用。**但插件是 Web 工作台型插件，宿主必须提供 `webServer` 服务**：隔离的 headless profile 只能装到配置层，运行时停在 `pending (waiting for service: webServer)`。因此运行验证放在 DSH 桌面 profile（`desktop`）完成；隔离 headless 结果如实记录为限制，不冒充通过。

## 上游与版本

| 项 | 记录 |
| --- | --- |
| 仓库 | https://github.com/zenstory-ai/oh-story-dsh |
| 版本 / 提交 | `v0.1.30`（npm `@oh-story/dsh@0.1.30`）；上游 HEAD `45d3ee0 release: prepare v0.1.30 (Oh Story 0.13.1, Drama Skills 0.14.0)` |
| 内置技能包 | Oh Story 0.13.1（14 Skills / 7 Roles / `agents_version: 47`）、Drama Skills 0.14.0、NovelToGame 0.9.0、video-recap-skills 0.9.0 |
| 许可证 | MIT（仓库根 `LICENSE`） |
| 引擎要求 | Node.js ≥ 24；DSH `>=0.2.2-rc.5 <0.2.3-0`（本机 DSH `0.2.2-rc.5`，内置 Node 24.21.0） |
| 与本项目已装 Skill 的关系 | 内置 Oh Story 与 `tools/install_skills.sh` 固定的 0.13.1 同为 `545d022`；两套内容同源 |

## 一、隔离安装（headless profile，工作区内 DSH_HOME）

为避免污染真实 `~/.dsh`，先在 `.local/dsh-home` 建独立 profile：

```sh
export DSH_HOME="$PWD/.local/dsh-home"
dsh --profile ohstory --from-default-profile headless --dump-config   # 建 profile（bundles: dsh-base, dsh-headless）
dsh plugin --profile ohstory add @oh-story/dsh@0.1.30                 # pnpm + @oh-story/dsh 0.1.30，exit 0
dsh --profile ohstory --dump-config | grep -A1 oh-story               # 组合树出现 id: oh-story
```

配置层安装成功，但 headless 启动时：

```text
dsh: warning: 1 entry did not activate
oh-story (@oh-story/dsh): pending (waiting for service: webServer)
```

同一次 headless 会话里模型仍只看到项目 `.agents/skills` 的 9 个 Skill，没有 `oh_story_role`，也没有插件钩子。原因是插件把工作台 API 挂在 DSH 的 `webServer`/HTTP 连接上，headless profile 不提供该服务。完整日志：[evidence/oh-story-dsh-headless-isolated.log](evidence/oh-story-dsh-headless-isolated.log)。

## 二、桌面 profile 实际安装（正式路径）

用 `plugin_manager` 的 `install_bundle` 装入当前正在运行的 `desktop` profile：

```text
plugin_manager install_bundle target=@oh-story/dsh@0.1.30
→ stage=enable, changed=true, application=applied, version=0.1.30, warnings=[], packageResult.exitCode=0
```

文件系统与配置已核对：`~/.dsh/profiles/desktop/package.json` 的 `dependencies` 与 `dsh.profile.bundles` 均含 `@oh-story/dsh`，`node_modules/@oh-story/dsh` 版本 `0.1.30`。安装后同一会话立刻多出插件工具 `oh_story_role`、`oh_story_production`、`oh_story_bundled_reference`，共享 Skill 目录里也多出插件技能包（`story-*`、`short-drama-*`、`novel-to-game`、`video-recap`、`browser-cdp`）。证据：[evidence/oh-story-dsh-install.txt](evidence/oh-story-dsh-install.txt)。

## 三、实际调用证据

本会话真实发生的调用（会话遥测见 [evidence/session-tool-calls.txt](evidence/session-tool-calls.txt)）：

- `oh_story_role`，role `consistency-checker`，共 2 次。第一次子角色因工具面受限无法读文件而拒绝编造；改为内联细纲、人物、文风、SC001 共享事实与全文行号后，第二次返回完整问题清单，驱动了 SC002 审稿的 2 处必须改与 5 条建议（见 [M04](M04_creation_flow.md)）。
- `oh_story_bundled_reference` 的工具声明与 38 条固定参考路径在会话工具清单中可见；本轮未单独调用（审稿由角色直接完成），如实记录。
- 插件技能与项目技能同名时的实际加载：`skill story-review` 返回的 base directory 是项目路径 `.agents/skills/story-review`，说明**项目级共享 Skill 优先于插件内置同名 Skill**；插件自己的工具与角色不受影响。
- DSH 运行时 `oh_story_role` 子角色只有固定参考资料工具、没有工作区读写工具，插件文档也要求角色任务自包含。这不是失败，而是该插件的角色调用约定：调用方应把材料内联进 prompt。
- 隔离 headless 验证需要模型凭据时，只在工作区 `.local/dsh-home/` 的 gitignore 目录内复制一份凭据并仅导出给子进程；未打印明文、未写入仓库，用后已删除。`oh_story_bundled_reference` 只确认了工具声明与固定参考路径可见，**本轮未单独调用**，验收总述以本条为准。

## 四、共享 Skill 与 hook / 状态兼容性

**共享 Skill：支持。** DSH 会读取工作区 `.agents/skills`，`mygal-avg`、`mygal-storyboard`、`renpy-storyboard`、`story-*` 均在同一会话可用；`skill` 工具实际加载成功并返回项目路径。插件 README 说明：若用户级 `~/.agents/skills` 存在同名 Skill，可用 `DSH_AGENTS_HOME` 强制使用插件内置版本；本轮实测项目级同名 Skill 同样优先，因此本仓库内容工作使用固定的上游 0.13.1 项目版，插件内置的 DSH 桥接版本被遮蔽。这对 MyGal 是可接受的：版本同源，且本项目需要的是 `mygal-*` 适配层。

**hook：源码与运行表现一致，但对 MyGal 不触发。** 插件的 `native-hooks.ts` 拦截 `write` / `edit` / `str_replace_editor` / `apply_patch`，只对 Oh Story 项目布局的正文路径生效（`正文/第N章*.md`、`正文.md`，并要求书目录存在 `大纲/` 或 `追踪/`），用于细纲门禁和追踪提醒。MyGal 的剧本在 `story/`，不使用该布局，因此本轮写作与分镜没有被插件钩子改写或拦截；这符合“内容端自己维护状态、作者批准后才入库”的约定。

**状态：隔离。** 插件安装在 DSH profile，不在仓库内；`oh_story_role` 审稿没有写文件。SC002 候选只在 `evaluations/dsh/` 与 `docs/macos/deepseek/`，没有写入 `story/` 正式状态、没有创建 `追踪/`、没有改 `game/`。`git status` 可复核。

## 五、未验证与限制

- 桌面工作台的四个页卡（小说/短剧/游戏/视频）没有做浏览器可视化验收：本轮无浏览器控制能力，且不重启用户 GUI。工具与技能在会话层已生效，UI 呈现留待作者在界面上确认。
- 插件内置技能包的 DSH 桥接文本没有逐条运行：它们被项目同名 Skill 遮蔽。若作者要切到插件版技能，按插件 README 在启动前设置 `DSH_AGENTS_HOME`，再开新会话复核。
- `oh_story_production` 只声明未调用：本轮没有短剧生产任务。

## 复现步骤

```sh
# 隔离配置层（不污染 ~/.dsh）
export DSH_HOME="$PWD/.local/dsh-home"
dsh --profile ohstory --from-default-profile headless --dump-config
dsh plugin --profile ohstory add @oh-story/dsh@0.1.30

# 正式安装（在 DSH 桌面内）
plugin_manager install_bundle target=@oh-story/dsh@0.1.30

# 验证
cat ~/.dsh/profiles/desktop/package.json
node -e "console.log(require(process.env.HOME+'/.dsh/profiles/desktop/node_modules/@oh-story/dsh/package.json').version)"
```

`dsh` 指 DSH 桌面内置 CLI：`ELECTRON_RUN_AS_NODE=1 "$DSH_NODE_EXECUTABLE" "$DSH_INSTALL_DIR/lib/bin.js"`。隔离 profile 的 `DSH_HOME` 与凭据副本都在 `.local/`（已 gitignore），不随仓库提交。
