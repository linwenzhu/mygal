# MyGal 开发约定

- 游戏是离线、固定剧本的 Ren’Py 视觉小说。脚本工具、Skills 和素材生产均在开发端运行。管理文档在 `docs/management/`，任务入口 `docs/tasks/README.md`，审阅记录 `docs/reviews/README.md`，执行端只读。
- 正式题材、人设、世界规则、重大事件、语言风格及稿件入库由作者确认。技术测试仅用 `story/fixtures/`；`internal_test` 表示冻结的测试输入。
- 起稿依次读取作者人设、关系、细纲及该路线的上下文。用 `$mygal-avg` 接入 Oh Story，另起审稿步骤。状态用 `draft`、`reviewing`、`revision_required`、`approved`。自动修改默认最多两轮。只有作者确认后才归档正式稿并更新同路线剧情记忆。
- 分镜用 `$mygal-storyboard` 读取原版规则及演出知识库。对白、旁白和选项由源稿的稳定 ID 引用。素材先查 `assets/manifest.yaml`。缺项写入 `storyboard/asset_requests/`。
- `game/` 是游戏包的内容，`story/`、`storyboard/`、`assets/` 属于制作端。素材的视觉/听觉审核与授权审核分别记录。原始交付物留在交付目录。
- macOS 核心工程在 `feature/s0-macos-core`，内容端小型修复在 `feature/s0-macos-content`。Windows 的生成工作流和交付走 `feature/s0-windows-assets` 及 `handoff/windows-s0/`。先核验交付再复制导入。禁止强推、擅自合并 main 或提交密钥、模型、大型缓存。
- 提交前运行 Python 工具、Ren’Py Lint 与剧情自动测试。集成后运行 `uv run --locked python -m tools.check_dialogue --strict`；公开/发行构建必须走 `uv run --locked python -m tools.build_entry --channel public`（先严格台词、素材、分镜与 release gate，失败即中止），内部包用 `--channel internal` 单独出（同样严格台词）。构建输出只能是新建目录或带项目管理标记的 `.local/build/<channel>`，不得指向既有源码/交付目录或 symlink。Launcher 或手动打包可绕过该入口，不能据此宣称已验收。当前 fixture 树必须被公开入口拦截。真机运行、发行包构建和跨平台实测各自记录。
