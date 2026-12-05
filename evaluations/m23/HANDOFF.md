# M23 执行与盲评交接

先接入固定提交和同一个 Skill 条件。所有命令只处理本地文件，不启用 Router 或发出模型请求。macOS DSH 在管理方发布固定 SHA 后接入。未得到新的明确 M23 预算及调度前，只运行本页的离线流程。

## 固定来源与建立题包

从管理方发布的提交执行。MyGal 仓库应已包含来源锁中的 Git 对象。Oh Story 使用已有固定检出，或取回公开源码指定提交。题包从 blob 按 SHA 校验。不会读取旧 M19 候选和真实剧情。

```sh
MYGAL="$(pwd -P)"
M23="$MYGAL/evaluations/m23"
OH=/absolute/path/to/pinned/oh-story-claudecode
ROOT="$(mktemp -d)"
ROOT="$(cd "$ROOT" && pwd -P)"
chmod 700 "$ROOT"
mkdir -m 700 "$ROOT/workspaces" "$ROOT/raw"
m23() { python3 "$M23/tools/m23.py" "$@"; }

m23 freeze "$ROOT/bundle" "$ROOT/vault" "$MYGAL" "$OH" --skill-mode native
m23 plan "$ROOT/bundle" "$M23/fixtures/candidates.json" "$ROOT/manual-plan.json" --mode manual-dsh
m23 init "$ROOT/bundle" "$ROOT/manual-plan.json" "$ROOT/manual-db"
```

用 [源锁](locks/source.json) 核对 MyGal `mygal-avg` 的真实固定路径，以及 Oh Story `story-short-write` 的固定版本。题包也内联相同文风规范和技术设计中的剧本流程节，排除其他技术设计和生产剧情。两个 Skill 都可从本地 Git 对象核对，无需安装新的全局 Skill。各题各模式 SHA 见 [题包锁](locks/fixture-outputs.json)。

M22 账本的真实 R1 试次另有同账本 R0 前置。这里保留这一限制，并冻结本轮 `prepare` 为零授权状态。未来批准需要审阅后的执行调度与接入方案，明确怎样提供合格的 R0 证据或另列获批的前置成本。当前禁止为绕过门禁伪填 R0、修改计划或传旧专项批准。M23 局部工具不承担自动点击或 Provider 硬拦截。

## 本地零请求复现

```sh
m23 plan "$ROOT/bundle" "$M23/fixtures/mock-models.json" "$ROOT/mock-plan.json" --mode mock
m23 init "$ROOT/bundle" "$ROOT/mock-plan.json" "$ROOT/mock-db"
m23 mock "$ROOT/bundle" "$ROOT/mock-db" "$ROOT/workspaces" "$ROOT/raw"
m23 metrics "$ROOT/bundle" "$ROOT/mock-db" "$ROOT/vault" "$ROOT/vault/mock-metrics.json"
m23 blind "$ROOT/bundle" "$ROOT/mock-db" "$ROOT/author" "$ROOT/vault/blind-map.json" "$ROOT/vault/exclusions.json"
python3 "$M23/tests/test_m23.py" "$OH"
python3 -m unittest discover -s "$MYGAL/evaluations/m22/tests" -v
sh "$M23/tests/run-rc5-skill.sh" '/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh' "$ROOT/bundle"
```

最后一条只运行一次性空白 Host，使用本地内存 adapter。它实际观察两个完整原生指令事件及一次内存流，实际模型请求为零。若只准备离线题包，不要求在日常 Desktop 安装任何东西。

## DSH 逐模型执行流程（仅限后续已新审批的阶段）

1. 确认直接使用 DSH 的官方模型选择界面。每个候选每题创建一次独立新 Session。按排程种子 `231205` 的冻结顺序逐个选 Provider/Model，核对回执与本机非敏感目录。用独立评测 workspace 和单模型 preset 关闭 Router、委派、审稿、自动续写及补写工具。可控时统一推理档和温度，无法统一则记录实际值与差异。旧会话不作为新会话。
2. 选择单一 Skill 条件。原生模式下把工作目录设在冻结票据的物理 workspace，不放在自己 Git 仓库或作者项目树里。核对同名文件未被 `.dsh/skills` 或 preset 另一份覆盖。把 `task.md` 原样作为一条消息提交，首行有两个 rc.5 原生指令。取得本 Session 的两个完整 `skill-invocation` 指令事件。只看到 Skill 名单或 prompt 中的名称不算。当前实际 Host smoke 已实证这个入口，但作者账号可用性另核实。
3. 若原生路径在实际部署不可用，给所有纳入对照的候选统一换成独立 `--skill-mode read` 冻结题包。执行者按锁读取同一套文件，题包已按字节内联，发送完整 `task.md`。在这个 preset 停用原生 Skill 手势/工具，防止内联引用被再次当作激活请求。记录实际使用 `read`、两个文件 SHA 和完整内联消息 SHA。无法保证同一读取条件时标阻塞。原生与回退分别建计划、账本和作者评分，不混合。
4. 每个票据只提交一次。只保存第一个完整 assistant 文本，不做改写、JSON 清洗、删围栏、重试或重抽。原始请求是否被接受不明，先挂未决。作者素材、聊天和 Provider 账单保留在受限目录。试次记录用 [操作表](templates/operation-record.md)。
5. 记录真实 Provider 身份、请求 ID、使用量、耗时、价格和实际账单。遥测步骤数与 Provider 请求数分别记录。若账单不可获，不填 0。附加标题、模型目录、重试和工具循环需单独查。出现工具、跨模型、人工润色、不能证明 Skill 注入或无法阻断额外请求时，保留记录并排除其可比性。

原生证明可将官方宿主呈现的同一 Session 事件以 JSON 数组在本地留证，保持 `seq/type/data` 字段和完整 Skill instruction 块。工具只验证两个指令正文并输出文件哈希和事件号。它不把这个步骤假定为任何特定 Desktop 导出按钮。缺少事件就标未验证。

```sh
m23 skill-proof "$WORKSPACE" "$ROOT/vault/local-session-events.json" "$ROOT/vault/skill-proof.json"
m23 import "$ROOT/bundle" "$APPROVED_LEDGER" "$TICKET_JSON" \
  "$ROOT/vault/receipt.json" "$ROOT/vault/provenance.json" "$ROOT/raw" --raw "$FIRST_ASSISTANT_FILE"
```

账单回执与执行凭证分别依模板填写。原生字段使用 `mygal-avg:native` 和 `story-short-write:native`，事件引用来自 `skill-proof`。显式读取用 `:read` 及 `inline:<task.md 的 SHA256>`。失败没有原文时省略 `--raw`。导入保存第一份原始字节和回执摘要，重复导入相同回执幂等。

## 匿名和分开揭盲

只向作者交 `author` 目录。它含匿名阅读页、匿名 ID、仅总分和可选备注的 `scores.csv`，以及按原字节复制的合格稿。作者按每题打开统一题面和候选稿。映射、原执行文件名、账本、排除记录和真实费用留在 vault。正文出自曝模式、身份标识或者结构/字数错误的稿件按同一规则私下隔离，完整原稿和其 SHA 保留。每题少于两份合格样本时暂停该匿名包，不补稿。不会偷偷删除文字制造合格稿。

作者交回原表。各篇只填分数，允许 0–100 数值（两位小数以内）及可选备注。交付导入后先锁定，再独立执行揭盲。两题全员有分才按均分排列，缺稿时只显示已有样本和可用均分，不做跨题排名。

```sh
m23 score-import "$ROOT/vault/blind-map.json" "$AUTHOR_RETURNED_CSV" \
  "$ROOT/vault/scores.json" "$ROOT/vault/score-lock.json"
m23 reveal "$ROOT/bundle" "$REVIEW_LEDGER" "$ROOT/vault/blind-map.json" \
  "$ROOT/vault/scores.json" "$ROOT/vault/score-lock.json" "$ROOT/vault/reveal.json"
```

## 真实成本与阻塞

用 [成本审批模板](templates/cost-plan.json) 单列正文、标题、目录、错误后重试、工具及其他路径。先证明写作请求的硬 token 上限和所有计费调用上界。用各模型官方费率、输入缓存/输出推理定义、币种与保守汇率证明最坏成本。M22 先在同币种按请求上限乘以各类最贵费率做保守整数预留，跨币种与额外风险必须另外核算。题包 cap 是拟定目标。模型上下文窗口、精简提示或可见输出长度无法证明可强制 cap。

GLM `glm-5.4` 当前只是 R4 待确认的候选。DeepSeek Pro 需要独立批准。原 USD 5.00 Router 专项不用于此轮。Provider 账单用于实际扣费，usage 只作估算。新增审批及真实调度之前不启动任何正式创作样本。
