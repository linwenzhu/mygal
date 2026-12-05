# MyGal M22-C 交接

M22-C 基于 origin/main 4ee3676，由独立分支 feature/m22-codex-eval 交付。从交接消息给出的完整提交启动 DSH 独立分支。M21 的固定工具与内容工作树持续各自运行。本目录保存合成模板、锁、工具、测试与脱敏证据。

## 快速验证

在 M22 固定提交的仓库根运行。uv 使用本目录锁文件，运行路径使用新的输出目录。Python 3.11+，本轮用 3.12.14。下面的 dry-run 不连接 API。

~~~sh
m22="$PWD/evaluations/m22"
uv run --locked --offline --project "$m22" python -m unittest discover -s "$m22/tests" -v
uv run --locked --offline --project "$m22" python "$m22/tools/offline_demo.py" --out "$m22/.local/demo"
~~~

可选核对 M21。以 b379fb7 固定检出 M21 工具，以 8abf492 固定检出原运行时，执行该运行时的 uv sync --locked。在上面的 demo 命令增加 --m21 指向固定工作树中 evaluations/m21/tools/m21.py，以及 --runtime 指向固定 Ren’Py 工程。得到 T05 的结构检查。M21 独立视觉验收依照原任务推进。

## 冻结和预览计划

以下 m22 命令定义为本地函数。把 work 设置为仓库和所有 Agent 工作区之外的**私有目录**，用 mkdir -m 700 创建。执行工作区选另一独立路径。真实 DSH 的模型可读位置只授予单个 W-… 目录，避免共享其父目录的读取授权。

~~~sh
m22() { uv run --locked --offline --project "$m22" python "$m22/tools/m22.py" "$@"; }
m22 freeze --bundle "$work/bundle" --vault "$work/vault"
m22 workspace --out "$dsh_workspaces"
m22 models --models "$work/profiles.json"
m22 preview --bundle "$work/bundle" --models "$work/profiles.json" --mode manual-dsh
m22 plan --bundle "$work/bundle" --models "$work/profiles.json" --mode manual-dsh   --schedule-seed 22 --out "$work/plan.json"
~~~

profiles.json 从 [provider-template.json](fixtures/provider-template.json) 建立。作者只在官方 DSH 本机配置凭据。当前尚未通过真实 R0 的候选保持 pending。逐项 model_id、可用端点、模型返回 ID、视觉、工具、输出限制、effort 和计价，均以作者账号所见的官方资料或实际回执为准。配置和输出中的价格只是估算，直到有服务账单回执才能入实际费用栏。

- 默认 R0 与 R1。通过 --model 与 --task 逐项选择，参数可重复。R0 入口先核对中文结构、真实文件工具和模型实际支持时一张合成图。真实 R1/R2 各模型先在同一账本完成 R0 文本，对应工具或图像再完成本类 R0。
- R1 为 T01 大纲、T02 中文首稿与 T03 独立审稿。冻结 R1 原稿，后测选 T01B/T02B/T03B。R2 另有 T04 连续性、T05 分镜结构、T06 画面与 T07 工具恢复。分镜真实对照由 M21 独立验收先行。结构验证可离线跑，满足作者批准的 M21 接入后才在 manual-dsh 计划传 --m21-reviewed。
- 冻结后，本地 truth vault 包含 seed 和合成真值，工作区只复制经过哈希核对的单个任务文件。复用同一 bundle 给新增模型建新计划，维持同题同输入；更改模型档、Skill 或输入则生成新计划。试验 seed 自动在本地生成；只有合成回归可以用公开的示例 seed。
- 默认 R1 使用锁定提示及 prompt-only 条件。若批准加载已有 Skill，可通过 --skills-manifest 为指定任务加入某个目录下经过审阅的标准 Markdown Skill。其 JSON 形状为 {"T05":{"mygal-storyboard-v2":{"SKILL.md":"<sha256>","references/contract.md":"<sha256>"}}}，文件从清单同目录下对应技能子目录读取。M21/Oh Story 固定版本参见 [skills-lock](locks/skills-lock.json)。Skill 加载必须在该题已核实的最坏请求数内，且每模型条件一致。真实 native load 与显式读取分别记录。
- R3 在质量与预算证据出现后由 DSH 组织。单模型和多模型方案均在独立会话中做创作、审稿、最多一次修订；每阶段保存明确 profile、固定输入和上阶段产物 SHA。用同一账务与匿名口径评估整链，当前评测脚本不自动派发子代理。

## 当前零实际预算

先调用 init，不传 --approval 时手动评测额度为 0，prepare 不会发出票据。预览会分别输出试次预留、各币种总额、每 provider 的最坏请求数与成本，含允许的一次重试。

~~~sh
m22 init --db "$work/ledger-no-approval" --plan "$work/plan.json"
m22 status --db "$work/ledger-no-approval"
~~~

作者明确确认范围后，按 [授权契约](schemas/contracts.md) 填写本地 approval.json。用固定 plan 指纹在批准范围内创建新账本，然后依排程准备一个试次。整个评测只用一份活动账本，其 Provider 限额另由官方控制台设定。request caps 须实际可控，特别是推理 token、工具循环和服务端重试。

~~~sh
m22 init --db "$work/approved-ledger" --plan "$work/plan.json" --approval "$work/approval.json"
m22 prepare --db "$work/approved-ledger" --bundle "$work/bundle" --workspaces "$dsh_workspaces"   --job R0-TEXT__approved-profile-id
~~~

## DSH 实际入口与回执流程

1. 在独立、访问范围已限制的 DSH 项目使用票据的物理 cwd。用模型界面或已核对的隔离 profile 选择票据指定 provider/model。建立新会话。写作和独立审查分别开会话。路由器与跨模型委派保持关闭。
2. 使用工作区的 task.md。文本固定材料已内联，文本题尽量单轮。视觉题附上真实 PNG，回执记录图片哈希。工具题采用允许的文件工具和该题固定请求限额。确认 API 审批后才允许任何实际发送。
3. 如选择已经核实的本机 headless，实际支持 dsh headless --json、--permission-mode、--approval-policy、从 stdin 读任务。不使用 --session-id。headless 使用该 profile 的默认模型，模型要在 GUI 或官方本地配置中先确认。若无法核对模型或 caps，则暂停该项。原始事件只在私有目录临时保存，避免把 thinking、内容、路径、命令和工具参数带入仓库。文本题的最终输出必须原样落盘。
4. 可选运行 m22 dsh-summary --events RAW --out PRIVATE，并将提取的实际用量、调用名和独立会话 ID放入回执。它不把 DSH step 数当成 Provider 账单请求数，也不从 CLI 输出推断模型精确身份。用 Provider 实际账单确认请求标识、金额与币种，再运行 settle。
5. 如果请求是否接收不明，用 uncertain 继续保留预算。对账后用 settle 导入完整累计回执。状态已结算才创建下一试次。只有已确认瞬态且未达到一次重试上限的任务可以再次准备。超长、拒答和格式失败保留首轮证据，不作为重新抽样理由。

~~~sh
m22 settle --db "$work/approved-ledger" --attempt "$attempt_id" --workspace "$ticket_dir"   --receipt "$work/local-receipt.json"
m22 status --db "$work/approved-ledger"
m22 metrics --db "$work/approved-ledger" --bundle "$work/bundle" --vault "$work/vault"   --out "$work/metrics.csv" --totals "$work/totals.json"
~~~

具有模型身份、费用详情、审稿位置的指标用于评测端。聚合发布走 export-safe。SQLite 库、全量明细、真值、评分以及原稿按作者的数据批准范围留在本地。

## 匿名、评分与揭盲

一题所有计划候选终态后产生匿名包。包内有该题统一输入、随机编号、原始字节、按相同文字生成的本地阅读页和空白 CSV。匿名映射放在作者无法打开的本地 vault。发现 provider 或模型标识时拒绝导出该比较，留给本地裁决；保留原文字节。

~~~sh
m22 blind --db "$work/approved-ledger" --bundle "$work/bundle" --task T01 --task T02   --out "$work/author-packet" --map "$work/vault/blind-map.json"
m22 score-import --map "$work/vault/blind-map.json" --sheet "$work/filled-scores.csv"   --out "$work/vault/scored.json"
m22 reveal --db "$work/approved-ledger" --map "$work/vault/blind-map.json"   --scores "$work/vault/scored.json" --out "$work/vault/revealed.json"
m22 export-safe --db "$work/approved-ledger" --out "$work/sanitized-summary.json"
~~~

新增模型可在同一冻结 bundle 下单独建立计划。和历史结果做新一轮盲评时，blind 与 reveal 都可以追加 --compare-db LEGACY_LEDGER。历史库以只读方式打开，任务包指纹和执行模式必须一致，同题同模型 profile 只能出现一次。已有历史原稿无需再请求。

## 退出与恢复

命令成功为 0。输入不合规、价格或预算不足、重复跨试次收费、票据或哈希不匹配等受控错误为 1；非法 CLI 参数为 2。simulate 可以返回部分任务 blocked 的 JSON，供自动化判断哪些用例已执行。settle 返回的业务状态需另检查。private directories 使用系统访问权限；Windows 可使用等效 ACL。

上游复核命令以 [routers-lock.json](locks/routers-lock.json) 的两个固定检出为输入，运行 node tools/probe_routes.mjs LOCAL_CHECKOUTS。当前 DSH 版本和源码差异见 [router-study.md](router-study.md)。作者完成 API 准备后，DSH 按原 M22-D 分工接入，不改 M22-C 核心文件。
