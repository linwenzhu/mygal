# M20 · 分镜演出质量对照实验验收（macOS DSH）

2026-12-05 · 分支 `feature/m20-dsh-storyboard` · 管理基线 `origin/main` `f723094` · 固定内容 `1dfc5c4` · 实机源 `8abf492`

## 结论

**已完成 9 份实际分镜设计（A/B/C × SC001–SC003）、九份结构校验、SC001 三组真实 Ren'Py 演出与统一匿名试玩入口；作者盲评与 SC002/SC003 实机未做，S0 正式游戏未改动。**

- 九个设计全部经独立审查与至多一次修订，原生格式保留（A 自由叙事、B 上游模板、C Markdown+YAML）。
- B 组真实加载 `renpy-storyboard` 并读取 SKILL/模板/三个 references；C 组另加载 `mygal-storyboard`；A 组未加载任何分镜/写作 Skill。逐阶段技能加载见各题 `run.json`。
- 中立转换后 9/9 `validate_storyboard` 通过（冻结临时工程）；另有 `validate_story`、`validate_assets` 记录。
- SC001 三组从同一 runtime `8abf492` 构建独立工程：同 10 素材、同 UI、同起点；`strict` 48/48、Lint 0、两路线、跨进程存读档、回滚重选、自动/快进全部通过。
- 匿名入口把三组随机映射为「试玩版本 1/2/3」，真实映射仅在本机 gitignore 文件；入口 lint 0、4 个匿名测试用例通过、6 张匿名截图。
- 未发布内部包、未合并 main、未读取 M19 稿件/Codex 结果、未修改正式剧情/游戏/资产许可。

## 一、固定输入与版本

| 项 | 实际值 |
| --- | --- |
| 模型 / 思考 | `deepseek-official/deepseek-flash`，`reasoning_effort: high`（逐阶段 session 日志均有 provider/model） |
| Harness | DSH 0.2.2-rc.5 |
| Ren'Py | 8.6.2.26112614 |
| 上游 renpy-storyboard | `9664c1af2d9e2920dcf1d00134e37417770984be`；本地 `.agents/skills/renpy-storyboard` 与 `.local/renpy-agent` 五个文件逐字节一致 |
| 适配 mygal-storyboard | 固定内容提交 `1dfc5c4` 的 `.agents/skills/mygal-storyboard/SKILL.md`（sha256 见 `inputs/input-hashes.json`） |
| 输入快照 | `evaluations/m20/inputs/`：SC001/SC002/SC003 source YAML、characters、writing_style、shared-context、schema、capabilities、manifest、中性素材描述与 10 张预览 |
| 哈希冻结 | `evaluations/m20/inputs/input-hashes.json`（含输入与 Skill 文件 SHA256） |

## 二、SC003 内部测试稿（唯一新增文字）

- 独立新会话，仅使用 SC003 细纲、人物、文风、公共事实（磁带已归还、同意下次再见、关系小幅信任；磁带属周宁且留在待归还盒内，移动盒子不改变归属）。一次写作、一次独立核对、一次修订。
- 最终正文 **704 汉字**（去说话人前缀口径），**38 行**，冻结为 **3 段**（`sc003_intro`/`sc003_conflict`/`sc003_resolve`）、38 个稳定 line_id 的 source YAML，`validate_story` 通过；之后三组共用。SHA256：`0905bb90edfc918e47c9e100e2f65491e61bb4bdd7718dc2fbf3c8617b3f1188`。
- 核对记录：`evaluations/m20/inputs/` 与本地 `.local/m20/sc003/`；本结果不作为模型写作对照，只作为 SC003 分镜的输入。

## 三、九份分镜

| 组 | 题 | 镜头 | segment | line 覆盖 | 结构校验 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| A | SC001 | 25 | 4 | 47/47 | 通过 | 自由叙事，事件序列明确 |
| B | SC001 | 20 | 4 | 47/47 | 通过 | 上游模板原生格式 |
| C | SC001 | 21 | 4 | 47/47 | 通过 | Markdown+项目 YAML |
| A | SC002 | 17 | 2 | 35/35 | 通过 | 14 处镜头级动画未进实机（见限制） |
| B | SC002 | 13 | 2 | 35/35 | 通过 | 模板字段机械转换 |
| C | SC002 | 13 | 2 | 35/35 | 通过 | — |
| A | SC003 | 26 | 3 | 38/38 | 通过 | 1 处镜头级动画未进实机 |
| B | SC003 | 13 | 3 | 38/38 | 通过 | — |
| C | SC003 | 11 | 3 | 38/38 | 通过 | — |

- 三阶段会话共 30 个独立会话（9 设计 + 9 审查 + 9 修订 + SC003 写/核/修 3 个），总报告 token 约 37.79M（含缓存读取，按 DSH 会话日志求和），总耗时约 87 分钟；逐题拆分在各 `run.json` 的 `process.stages`。
- 技能证据：B 组设计会话加载 `renpy-storyboard`；C 组加载 `renpy-storyboard` + `mygal-storyboard`；A 组设计会话无 Skill 加载（均可从会话日志 `skills_loaded` 复核，已写入 run.json）。
- 审查/修订记录：各题 `review.md`、`final-design.md`；原生设计 `native-design.md` 保留。

## 四、中立转换与结构校验

- 转换工具：`evaluations/m20/tools/convert_native_{a,b,c}.py` 将原生设计映射为项目 `scene.yaml`；统一 `render_scene.py` 渲染、`build_group.py` 构建。规则与损失逐题记录在 `mapping-notes.md`。
- 九份 scene.yaml 在冻结临时工程中运行 `validate_storyboard` 全部通过；另跑 `validate_story` 与 `validate_assets --probe-audio`。日志：`evaluations/m20/evidence/validation.txt`。
- 机械转换损失：A 组镜头级动画（无 `character_id`）保留在 YAML，但共享 renderer 只实现角色级动画与转场，因此未进入实机：A/SC002 14 处、A/SC003 1 处，其余 0。`asset_requests.yaml` 本轮为空对象；原生设计里的缺失道具/SFX/背景变体只在设计「素材需求」段落登记，没有缺失素材进入 scene.yaml 或实机，未做静默替换。

## 五、SC001 三组实际演出

| 组 | 构建 | strict | Lint | 两路线 | 跨进程存读档 | 回滚重选 | 自动/快进 | 结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 同 runtime 8abf492 + 同 10 素材/UI | 48/48 | 0 | 通过 | 通过（进程 1 存、进程 2 读并走另一路线） | 通过 | 通过 | 可玩 |
| B | 同上 | 48/48 | 0 | 通过 | 通过 | 通过 | 通过 | 可玩 |
| C | 同上 | 48/48 | 0 | 通过 | 通过 | 通过 | 通过 | 可玩 |

- 使用统一中性测试（`runtime/neutral_tests.rpy`），只断言剧情不变项（两条路线文本、菜单、存读档、回滚、跳过/自动），不套用旧 S0 的组专属视觉断言；各组演出差异在 scene.yaml 指标与匿名试玩中评价。
- 每组构建日志与断言数见 `evidence/runtime-tests.txt`；三组分别通过 `check_dialogue --strict`、`validate_storyboard`、`validate_assets`，Lint 0。
- 渲染源码：`evaluations/m20/runtime/generated/{A,B,C}-SC001.rpy`（三组共用同一渲染器，不改文案/选项/控制流）。

## 六、匿名试玩入口

- 生成：`tools/build_blind.py` 从固定 runtime 与三份冻结 scene.yaml 构建一个入口工程，三组随机映射为「试玩版本 1/2/3」；菜单、标题、文件中不显示组别、模型或来源。真实映射写在本机 `.local/m20/blind/anon-map.local.json`（gitignore，不随仓库提交）。
- 入口工程（local，不进 Git）：`.local/m20/blind/project`；启动命令见 `evaluations/m20/evidence/anonymous-entry.md`。
- 复测：Lint 0；4 个匿名测试用例通过（版本 1 两路线 + 跨进程读档，版本 2/3 冒烟）；6 张匿名关键截图在 `evaluations/m20/evidence/blind/`。
- 边界：不发布匿名内部包/GitHub Releases/网盘；Windows 试玩留待 Windows 端从固定源码本地生成（本轮不做）。

## 七、指标与盲评

- `evaluations/m20/metrics.csv`：逐组逐题的镜头数、segment、事件数、台词事件、表情切换、站位、动画、转场、pause 次数与总秒数、音乐/音效触发、选项/跳转、事件台词比、未渲染镜头级动画、覆盖率、校验与实机结果。多不等于好，未做主观加权。
- `evaluations/m20/blind_scores.csv` 仅表头，分数由作者根据匿名入口实际游玩填写；本报告不预填、不代替审美判断。
- 运行成本：token/耗时按 DSH 会话日志记录；费用/额度与人工修改分钟不可见，记为未知。

## 八、限制与未完成

1. SC002/SC003 仅设计与结构化，未做实机（按任务优先级，SC001 三组优先完成）。
2. A 组镜头级动画损失已记录，未用其他手段补演；B 组文字化效果无法无损映射的不进入实机，逐题 `mapping-notes.md` 记录。
3. 未为每组单独制作带组别标注的截图（匿名入口只保留匿名截图），作者体验以匿名入口为准。
4. 未运行 Windows 试玩/实机；未发布内部测试包；未合并 main；未读取 M19 稿件或 Codex 结果；正式剧情、游戏、素材许可均未修改。
5. 本分支只提交 `evaluations/m20/` 与本报告；构建工程、runtime worktree、匿名入口与真实映射均在本地忽略目录。

## 九、复现

```sh
# 输入/设计/转换/校验：见 evaluations/m20/README.md
# SC001 实机（三组）
uv run --locked python evaluations/m20/tools/build_group.py --runtime .local/m20/runtime \
  --scene-yaml evaluations/m20/A/SC001/scene.yaml --source evaluations/m20/inputs/SC001.yaml \
  --out .local/m20/builds/A-native
RENPY_PATH_TO_SAVES=... .local/sdks/renpy-8.6.2-sdk/renpy.sh .local/m20/builds/A-native/project test m20.save_stay

# 匿名入口
uv run --locked python evaluations/m20/tools/build_blind.py --runtime .local/m20/runtime \
  --out .local/m20/blind --mapping .local/m20/blind/anon-map.local.json \
  --scene-a evaluations/m20/A/SC001/scene.yaml --scene-b evaluations/m20/B/SC001/scene.yaml \
  --scene-c evaluations/m20/C/SC001/scene.yaml --source evaluations/m20/inputs/SC001.yaml
```

本报告随分支提交；完整证据路径见 `evaluations/m20/evidence/`。
