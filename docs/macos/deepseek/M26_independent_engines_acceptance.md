# M26-D · macOS 双引擎独立验收

> **2026-12-06 M26-R1 后续**：两个目标仓库已由作者改为 Private，Codex 固定提交已正常推送至远端 `main`（Generator `beb7bb43…`、Game `bb7abbde…`）；远端 SHA/可见性/克隆复验见 [M26 远端交付](M26_remote_delivery.md)。本报告“远端 pending”条目已由该交付关闭，Windows 仍 pending。

2026-12-06 · 任务书 [M26-D](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m26_dsh_independent_acceptance.md) · 旧仓库 `feature/m22-dsh-eval` · 真实模型请求 **0** · 费用 **0** · Windows 未验收

## 结论

**macOS 端独立运行通过；M26-R1 私有远端已推送；Windows 仍 pending。** Generator `beb7bb4` 与 Game `bb7abbd` 已在互不依赖的独立物理目录复验；协议/schema/profile 与黄金包 hash 一致；两个不同项目的内容包分别导入、编译、原生 Ren’Py 双路线、存读档/回滚、GUI/音频触发和内部 Mac 构建通过。目标 GitHub 仓库当时为 public/空；M26-R1 已改为 Private 并推送固定提交，详见 M26_remote_delivery.md。没有新增模型调用，没有切换正式生产。

## 1. 固定交付与远端状态

| 端 | 固定提交 | 获取方式 | 远端 |
| --- | --- | --- | --- |
| Generator | `beb7bb437a5f77a09df3e9a222469403341196b7` | 本机独立 Git 仓库 clone；M26-R1 已从远端重新 clone 验证 | [mygal-generator](https://github.com/linwenzhu/mygal-generator) private；main 已推送 |
| Game | `bb7abbde4cec557997a32c5ccd423043a92fb341` | 本机独立 Git 仓库 clone；M26-R1 已从远端重新 clone 验证 | [mygal-game](https://github.com/linwenzhu/mygal-game) private；main 已推送 |

- 两个 clone 均移除 `origin`，不与旧 MyGal 仓库或 Codex 工作目录保持引用；固定提交、干净工作树。
- M26-R1 已私有化并推送；本报告的本地验收保留，远端 clone 复验见 M26_remote_delivery.md。

## 2. 独立环境与隔离

- Python **3.12.14**；uv **0.12.7**；两端各自 `.venv`，`uv sync --locked --offline`，分别 7 / 6 个包；清洁 `env -i`、独立 `HOME`/`TMPDIR`、无 `PYTHONPATH`。
- Generator 测试 6 项通过；Game 测试 19 项通过（合计 25）。
- 源码扫描无 `mygal_generator`/`mygal_game`/Ren’Py SDK 跨端 import；Generator 测试显式断言未加载 `renpy`/`mygal_game`。
- **限制**：这是进程/目录/环境隔离，不是内核级网络 sandbox；测试未发起网络请求，但未对系统调用做强制网络封锁。远端 `ls-remote` 是在运行时之外单独核查。

## 3. Generator 验收

- 两个独立项目初始化：`MyStory/SceneOne` 与 `OtherStory/SceneTwo`，各自 `project.json`、author 目录、状态目录；ID/路径未串。
- `examples.lighthouse` 离线合成审稿/审批/冻结/分镜/素材/导出：输出包 SHA256 **`135b72c0297060222949ee27f1332fc578a5956f09070c2cad53a6597060fb1d`**，与固定 Beacon 包逐字节一致。
- `mygal_generator validate` 通过 Beacon 与 Reading 两个包；schema `3a019c…`；未加载 Game/SDK；无模型请求。
- 未公开私有正文/审批/truth；示例与包均为合成/内部测试。

## 4. Game 验收

| 项目 | 导入 | 场景/路线 | 严格文本/选项 | 原生结果 |
| --- | --- | --- | --- | --- |
| Beacon / Lampwatch | `install-beacon` | 2 / 2 | 13 | lint/path1/path2/save/load/rollback 全 0；10 帧、9 行、1 动作/路径；bell 音频触发 |
| ReadingRoom / ClosingTime | `install-reading` | 1 / 2 | 48 | 全 0；路径 36/37 帧、35/36 行、1 动作；rain/tape 音频在试听路线触发，归还路线无 |

- 命名空间分别为 `mygal-beacon--lampwatch-r1-787d1fcd3bc1` 与 `mygal-readingroom--closingtime-r1-d536dcbc522a`；安装根/存档隔离。
- 坏包导入：exit **1**，诊断 `branch state leaks into a shared interaction`；旧 `current` 指针 SHA 前后一致，不污染已安装版本。
- `repair` 仅产出 proposal/diff，`installed=false`，operation_count 1；不自动覆盖。
- 内部 Mac 构建：`MyGal-mac.zip` SHA **`592e2fd6e8b0d8ac3732af506f4ea4f39320ac32a99340971a3570ae7f8a9449`**；manifest `787d1fcd…`；channel internal；包内只有 Ren’Py 运行时/受管脚本，无 Generator/private/approval。
- 独立目录启动 `MyGal.app`：进程存活、无 stderr；**屏幕截图/GL2 视觉未捕获成功**（capture 权限限制）；原生 harness 的逐句/动作探针作为实际运行证据，作者入口另行提供。

## 5. 协议与包 hash

- schema `3a019c82412e822736a9accd3fa99a2783bd65e4cdc84256e1aec1714597f317`
- profile `0eb26ff5cb36c982d82a9e5f445629f60a59a1743cd69e4c5bec472977809256`
- contract `bf8ec474b79d52ced215aa7d3534bb3e8416b28f15bf529a892913ed0e7166bb`
- Beacon `135b72c0…`；Reading `656fe35263ec74f57d00ad3f56018b915f07d4072780968505561413fa3d29bf`
- 两端 vendor 快照与迁移桥协议逐文件一致；Game 只读。

## 5.1 交接输入（非敏感）

- Oh Story 固定 `545d022adfe00484d98d415747db7210c8a787aa`；DSH 实际 `0.2.2-rc.5`；Ren'Py `8.6.2.26112614`。
- 制作 Skill 锁：mygal-avg `f48bfd5e…`、story-short-write `0e417848…`、story-review `b3fda663…`、story-deslop `fc65fb43…`、mygal-storyboard-v2 `b3988a5b…`、mygal-storyboard-review `918b8bf9…`；完整引用在旧 M25 skill-lock。
- 模型路由：Kimi K3.1 Pro（主笔/审稿/修订/分镜）、GLM-5.4（可选第二意见）、DeepSeek Flash（编排）；无 key/凭据进入包或报告。
- 测试内容包：Beacon `135b72c0…`（双场景）、SC001 Reading `656fe352…`（单场景双路线）；未使用 SC002，不公开私有正文/审批。
- 旧 S 可玩入口仍为 `.local/m25/author/试玩-B.command`；M26 新增 Beacon 独立 app 入口，二者不混为同一包。

## 5.2 正式使用的最简步骤

1. 用固定 Generator checkout 新建独立项目：`mygal_generator init PROJECT <game_id> <project_id>`；作者事实/人物/路线写入项目 author/；不与旧 mygal 目录共享状态。
2. DSH 新会话按阶段准备只读工作区；Kimi 默认审稿/修订/分镜，GLM 仅按需第二意见；额外修订按 M25-R1 申请/独立作者批准，不自动批准。
3. `mygal_generator validate`/`export` 生成 Content Package v1；只在包内带批准内容与必要状态，不带 secret/草稿/审批。
4. 固定 Game checkout `mygal_game import` → `compile`/`native` → `build --channel internal`；正式发布另走 public gate 和作者/许可确认。Game 不导入 Generator/SDK 以外的制作依赖。
5. 目标仓库私有化/推送完成前，只用本机固定 commits；不要把 public 空仓库当已交付，也不要让 Game 从 Generator 工作区直接取文件。

## 6. 作者入口

- `.local/m26/author/开始试玩.md`；双击 `试玩-Beacon.command` 解压并启动内部 `MyGal.app`。
- 这是 M26 独立 Game 引擎的 Beacon 双场景内部测试包，不是公开发行；无评分要求，不重做 M23/M24/M25 盲评。
- 构建包自带 Ren’Py 运行时，不需要 Generator、SDK、Python 或 DSH。

## 7. 限制与剩余 blockers

1. ~~远端未推送~~：M26-R1 已私有化并推送固定提交；远端 SHA/可见性见 M26_remote_delivery.md。
2. **Windows 未验收**：W15 优先；Windows 原生/SDK/build 仍 pending。
3. **无内核网络 sandbox**：环境隔离已做，未做 OS 级网络拒绝；运行测试未发现网络依赖。
4. **视觉/音频**：独立 app 进程能启动但未取得 GL2 截图；音频未实听；动作中间帧/旧素材债沿用历史 unknown，不宣称审美通过。
5. 没有新模型请求；没有证明真实 LLM 在 Generator 新工作区完成生产，只证明离线固定包/合成 fixture/引擎独立。

## 8. 判定

**macOS 独立运行：通过（带上述限制）；M26-R1 私有远端：已交付；Windows：pending；正式生产切换：未执行。** 旧 MyGal 仓库继续作为管理与历史；不启动 M27、不公开内部包、不合并他人分支。
