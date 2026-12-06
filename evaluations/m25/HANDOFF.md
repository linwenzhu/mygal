# M25-C · 从审稿到 Ren’Py 的最小流水线

本轮固定《闭馆前》合成初稿，验证两种独立审稿进入同一修订与分镜流程。两条链的正式模型任务各三次逻辑任务，总计最多六份产物。DSH 单独负责真实执行。当前 M25 预算未批准，Codex 所有验收均为离线控制，实际模型请求 0。

| 链 | 独立审稿 | 独立修订 | 独立分镜 |
| --- | --- | --- | --- |
| S | Kimi K3.1 Pro | Kimi K3.1 Pro | Kimi K3.1 Pro |
| M | GLM 5.4 | Kimi K3.1 Pro | Kimi K3.1 Pro |

每个单元创建独立新会话。相同阶段使用同一个 Skill 模式和工作区内容规则。修订者只见共同稿、共同事实与本链的报告。分镜者只见本链冻结终稿、共同事实和素材。模型无从作者正式项目、旧候选或验收真值读取材料。分镜审查仅在本地验证使用；没有额外获批模型任务时由 DSH 人工复核证据。

## 环境与本地零请求验收

```sh
git fetch origin main feature/m21-codex-toolchain feature/m22-codex-eval feature/m22-dsh-eval feature/m21-storyboard-v2
M25_SHA='<ChatGPT 审阅批准的完整提交 SHA>'
OH='/绝对路径/oh-story-claudecode'
SDK='/绝对路径/renpy-8.6.2-sdk/renpy.sh'
LAB=$(mktemp -d)
LAB=$(cd "$LAB" && pwd -P)
chmod 700 "$LAB"
git worktree add --detach "$LAB/code" "$M25_SHA"
git worktree add --detach "$LAB/deps" 8abf49280db9fdff3378280174183cbe46b35faf
uv sync --project "$LAB/deps" --locked --offline
PY="$LAB/deps/.venv/bin/python"
TOOL="$LAB/code/evaluations/m25/tools/m25.py"
M25_OH="$OH" M21_RUNTIME="$LAB/deps" "$PY" -m pytest -q \
  "$LAB/code/evaluations/m25/tests" "$LAB/code/evaluations/m24/tests" "$LAB/code/evaluations/m21/tests"
"$PY" "$LAB/code/evaluations/m25/tests/control.py" \
  --root "$LAB/zero" --oh "$OH" --sdk "$SDK"
```

Oh Story 对象固定为 `545d022adfe00484d98d415747db7210c8a787aa`。SDK 固定为 Ren’Py 8.6.2.26112614。已有同一锁定依赖的 Python 3.12 环境时可直接指定解释器。历史 M24 失败首稿现成且获准时，可给控制命令加 `--historical-board "$AUTHORIZED_M24_FIRST_YAML"`，只从本地读取。默认复现使用公开测试参照，历史原件缺失如实记 partial，单元测试仍覆盖合成的同类失败与合法修复。需要图形会话才能通过实机门槛。交付分支无需合并管理主线。

## 冻结测试和隔离工作区

```sh
RUN="$LAB/run"
m25() { "$PY" "$TOOL" "$@" --root "$RUN"; }
m25 init --skill-mode read
S_REVIEW=$(m25 workspace --chain S --phase review --oh "$OH")
M_REVIEW=$(m25 workspace --chain M --phase review --oh "$OH")
cmp "$S_REVIEW/input-lock.json" "$M_REVIEW/input-lock.json"
```

原始合法 SC001 保留在 `vault/original-baseline.yaml`。本机用新私有随机种子从控制缺陷生成 4 处可证实矛盾，再冻结共同稿和私有 `truth.json`。两条链的题包相同。另有正确原文对照。导入时核对工作区逐文件和聚合 SHA。给宿主的路径是随机阶段目录，另一链和 `vault` 从不作为模型上下文。使用只读的阶段输入及无委派的隔离会话。确认证据不能通过工具或父目录读到私有答案。会话日志、仓库副本、脚本与生成工具均放在模型可见范围之外。若宿主套入额外上下文或写入阶段目录，记录偏差与原始首份输出，勿把改过的工作区标为同条件。

- `read` 把同阶段 Skill 和引用内联进 `task.md`，另有逐字参考副本。操作员显式提供当前目录所列的源稿、事实、相应报告或最终剧本，记录实际 prompt 和哈希。若无可靠宿主文件隔离，可由操作员把清单中的文件内容附入一条消息，关闭所有模型工具；两条链使用同一规则并记录实际报文，避免泄漏路径和测试答案。
- `native` 把相同 Skill 放在阶段目录 `.agents/skills/`，以真实 DSH 指令加载/内容和引用读取证明生效。审稿用 `story-review solo`，修订用 `mygal-avg` 与 `story-short-write`，分镜用 `mygal-storyboard-v2`。项目对 stage 的精简规则在 `roles.md`。不启用上游的全审代理、平台评分或自动去味改写。核对实际加载和传入的参考，而不是工具名单或模型自述。M25 的原生文本目录已生成并校验，实际 DSH 加载仍由 DSH 核实。记不住的条件写 `unverified`。
- 审稿每条给客观/风格、严重性、精确行 ID、逐字引文、冲突点和最小建议。格式校验会拒绝错引。用 [adjudication.json 模板](templates/adjudication.json) 逐条裁定已知命中、误报、独立证实新增、风格或未验证。precision 为命中除以命中加客观误报，未知与真值外新增单列。重复命中只计一次。recall 分母为冻结的四个缺陷。
- 费用按 [usage.json 模板](templates/usage.json) 私下记录业务请求、标题等附带请求、父编排、输入输出/推理/缓存、估算与账单。拟定 token cap、可见正文长度与逻辑任务数不能证明费用上限。先由 DSH 验证并申请保守硬上界，经独立批准后再发实际请求。旧 M22/M23/M24 预算不沿用。无法保证本次上界则保留准备状态。

## 每条链逐阶段导入

以下以 S 为例。M 将 `CHAIN=M`，换成另一份独立生成的本地文件。这里的 JSON/YAML 都在模型工作区外，提交原样的第一份响应文件。不要补抽、展开模型委派或重写原稿。临时链执行完一步可关闭会话，稍后从下一个命令继续。

```sh
CHAIN=S
RAW="$LAB/local-firsts"
# 以下文件按对应阶段生成与审阅后再使用。
m25 ingest --chain "$CHAIN" --phase review --file "$RAW/$CHAIN-review.json" \
  --usage "$RAW/$CHAIN-review-usage.json"
m25 adjudicate --chain "$CHAIN" --file "$RAW/$CHAIN-adjudication.json"

m25 workspace --chain "$CHAIN" --phase revision --oh "$OH"
m25 ingest --chain "$CHAIN" --phase revision --file "$RAW/$CHAIN-revised.yaml" \
  --usage "$RAW/$CHAIN-revision-usage.json"
m25 facts --chain "$CHAIN" --file "$RAW/$CHAIN-fact-check.json"

m25 workspace --chain "$CHAIN" --phase board
m25 ingest --chain "$CHAIN" --phase board --file "$RAW/$CHAIN-board.yaml" \
  --usage "$RAW/$CHAIN-board-usage.json"
m25 validate --chain "$CHAIN" --sdk "$SDK" --allow-repair
```

`--usage` 无记录时可省略，机器报告记 unknown。导入后，语义失败也留原文与 SHA。后续阶段依赖合格的前序工件。修订容许在问题定位附近局部改写和增删普通句，保护角色、选择、分支、核心节拍和既有 ID。以各链终稿动态计算严格内容和路径数量。工具从固定源执行字面证据检查，改写过的矛盾和新引入的事实仍需人工逐路线核对。按 [fact-check 模板](templates/fact-check.json) 逐问题记录 fixed/open/new/unverified/style，事实未解决可标 partial，经记录的技术探索仍可继续实机。阻断性质的事实问题标 blocked。真实流程中保留语义不合格的稿与证据，作为作者方案时说明质量结论。

实机保留首次状态、准确诊断、原稿哈希及 M21/M24 报告。仅在指定的 SC001 共享段首个 dissolve 之前漏收束，且后面紧跟两次静态表情、两次静态站位、stop_music 与首句旁白，才可按 `--allow-repair` 移一次事件。编译对两条来路的统一舞台做验证。其余结构、跨越音效或互动、不确定语义继续 blocked。修复成功时 `playtest/repair/` 内单独存 hash、原始诊断、最小 diff 与修复 YAML。该分镜原稿仍 blocked。只有实机失败或中断时，用下面命令重跑相同字节，新增日志目录。已有修复文件核对哈希后复用。

```sh
m25 retry-native --chain "$CHAIN" --sdk "$SDK"
```

## 作者包和复盘

```sh
m25 packet --sdk "$SDK"
# 保持 scores.csv 模板，作者完成副本后再锁定。
m25 lock-scores --file "$LAB/filled-scores.csv"
```

只交 `$RUN/author`。作者打开「阅读指南.md」，读 A/B 终稿并用同编号 `.command` 启动 Mac 试玩，走完两个选择再评分。只为可完整体验的版本给一个 0–100 总分和可选备注。不可玩版本可以保留文字阅读，数值不补。若只给序数偏好，原样存私有记录。评分锁定前 A/B 映射留在 `vault`。统一存档、窗口、音量、字体和文本速度，剧情措辞允许不同。实机画面、声音、构建、原稿、真值和映射留本地。

复盘分别列审稿命中/误报与严重漏报、修订确实修了什么、分镜原始状态与修复后的状态、作者单项分数、实际请求与总成本、人工返工。没有较强证据时可选择单模型，或按审稿缺陷类型选独立备选。正式生产前由作者确认企划、剧本定稿、追加修复额度和任何新资产发布。本对照只有一个场景，不另起生产或扩展模型。

## M25-R1 额外修订申请

现有 `m25.py ingest` 默认规则不变。问题单外的改文仍保存原始字节和旧拒绝诊断，不能进入分镜。R1 提供独立、无模型调用的补录与验收入口。以下 `ARCHIVE` 指既有的私有 `RUN/vault` 或 DSH 历史 `.local/m25/private`，其中有 `config.json`、`common-draft.yaml` 及所选链的 review/revision 原始材料。无需重新导入或迁移。

```sh
umask 077
R1="$LAB/code/evaluations/m25/tools/m25_r1.py"
CASE="$LAB/r1-case"
"$PY" "$R1" inspect --archive "$ARCHIVE" --chain M > "$LAB/observed-delta.json"
# 从真实 diff 与共同事实填写 extra-requests.json，独立指定 extra-roles.json。
"$PY" "$R1" prepare --archive "$ARCHIVE" --chain M --case "$CASE" \
  --requests "$LAB/extra-requests.json" --roles "$LAB/extra-roles.json"
"$PY" "$R1" revalidate --case "$CASE"
```

- 在私有工作区用 [申请模板](templates/extra-requests.json) 和 [角色模板](templates/extra-roles.json)。模型已经随同一份候选提出的申请记 `model_proposed`。由操作员从历史字节和证据整理的申请记 `operator_backfill`。摘要列出待批行；`delta.json` 有精确前后文字，`revision.diff` 有完整原始差异。仅将相关短句、理由和影响给作者确认。旧审稿原件、命中率、失败报告和原始运行摘要维持原样。
- 初稿与候选的 SHA 均绑定逐行 before/after。引用只能来自冻结剧本（有效于所有涉及路径）、固定共同事实或人物档案。一项只改一条既有普通对白或旁白的正文。原审稿单的增删行和邻接规则不受申请影响。案例出现其它硬错误时，报告同时记录待复核申请与整体 blocked。
- `CASE` 必须位于 Git 和所有模型可见目录之外，由可信操作员控制。模型产物只作为申请输入。可信操作员核对独立复核者对事实、路线和修改必要性的结论，并确认作者在会话外明确授权后，填写 [决定模板](templates/extra-decision.json)。`request_sha256` 取本案状态报告。拒绝用 `reject`。主笔不得充当复核者或批准者，作者可以亲自复核。决定记录以本案独立 0600 密钥封存、只增不覆写，防止未经可信入口写入或跨案重用。该封存证明本地记录完整性，人的身份和同意仍由可信操作员在会话外核对。默认七天有效，过期或稿件发生变化时重新开案和独立确认。

```sh
# 收到作者针对该精确申请的明确决定后才运行。
"$PY" "$R1" decide --case "$CASE" --file "$LAB/extra-decision.json"
"$PY" "$R1" revalidate --case "$CASE"
# 仅在结构通过并完成对同一候选两条路线的事实复核后运行。
"$PY" "$R1" finalize --case "$CASE" --file "$LAB/extra-fact-check.json"
```

待批准退出码 2，待事实复核退出码 3，阻塞或输入无效退出码 1。已通过事实复核并且每条额外纠正都有明确结论时，才生成独立 `CASE/final/frozen.yaml` 和 `reading.txt`，终稿字节与原候选完全一致。每次重验写入 `CASE/checks/`，旧运行目录保持可用。事实复核用 [R1 模板](templates/extra-fact-check.json)。审批、私有原稿、truth、映射、完整 diff 与会话证据均留在本机。流程不补生成 M 链分镜。
