# M21-C 交接

本目录交付 M20-R1 共用演出层、M21 分镜编译器与校验器，以及供 DSH 独立调用的两套 Skill。用交接消息所给的完整提交 SHA 检出本目录。运行时间线、上游来源、验收和限制见 [固定版本](upstream-lock.json)、[复用记录](source-reuse.md) 与 [验收报告](../../docs/macos/M21_codex_toolchain_acceptance.md)。

## 固定输入

- 管理起点 f5636c9，旧 M20 固定 7eb7eb5，旧工具补交 434821b，DSH R1 初交接 d8de20c，最终复验以 33370b3 为准。旧工具以内容相同的源码保存在 evaluations/m20/tools 和 evaluations/m20/repair-r1/tools；新实现位于 evaluations/m21/tools。
- 内容 1dfc5c4，运行时 8abf492，Ren’Py 8.6.2.26112614。复用冻结源稿、角色清单、校验器、脚本 UI 和旧 10 项素材。P1 审查见 [写作适配审查](writing-skill-review.md)。
- 对照数据从 DSH 的 R1 固定提交导出。候选设计和语义修订由 DSH 维护。

## 准备工作区

以下命令使用已知的 MyGal 克隆与本分支固定提交。先把 M21_COMMIT 设置为交接中的完整提交。命令使用 Bash 或 Zsh，运行目录是此分支工作树根。已有工作树可直接进入固定提交，避免复用已运行过的样例输出。

~~~sh
git fetch origin main feature/m21-codex-toolchain feature/m20-r1 feature/m20-dsh-storyboard
git show --no-patch "$M21_COMMIT"
test "$(git rev-parse HEAD)" = "$M21_COMMIT"

m21="$PWD/evaluations/m21"
scratch="$m21/.local"
runtime="$scratch/runtime"
mkdir -p "$scratch/inputs"
git worktree add --detach "$runtime" 8abf49280db9fdff3378280174183cbe46b35faf
uv sync --locked --project "$runtime"
git archive 33370b3924b348cfb9857dfa4803f63fbaa354d8 evaluations/m20/repair-r1/state   | tar -xf - -C "$scratch/inputs"
git archive 7eb7eb5736dec34bfe41a88369221b48e010afea evaluations/m20/inputs/SC002.yaml   | tar -xf - -C "$scratch/inputs"
~~~

后续命令的 python 使用上述 uv 环境。可设 python 为 "$runtime/.venv/bin/python"（Windows 使用 Scripts/python.exe）。SDK 命令中的 renpy.sh 指向现成的固定 macOS SDK。

## Yaml→审查→测试

- 单个候选首选 schema_version 2。检查命令输出只读人读稿、逐事件 JSONL、review 用 CSV 和诊断。源稿作为冻结参照，候选 YAML 为唯一演出源。旧 V1 兼容，旧 R1 才使用 --legacy-safe 并检查 diagnostics。该模式在路径碰撞、已在场重复进场时可记录静态降级，非法角色、漏句、错跳仍拒绝。
- 输入 source_script 指向运行时注册路径。SC001 默认从固定运行时读取。对于运行时尚未登记的 SC002，YAML 写 story/fixtures/scripts/SC002.yaml，再显式传 --source 指定固定 SC002.yaml。构建仅接受 internal_test，并从拆出的冻结源稿做现有 strict 核对。
- 输出目录必须不存在。build 输出 project、review 证据。blind 只接受同一冻结剧本的多个候选，随机编号，真实映射位于 project 之外的 0600 文件。用户试玩只接触 project。每次 Start 清舞台、背景层与音频，匿名入口的手动存档槽位共用，运行器为每个编号创建独立工程和存档目录。
- 运行时引入显式 ATL 关键点和终态。逐路验证角色、素材归属、底锚、位移/缩放/透明度、可见 alpha 框、表情替换、不可见角色事件和分支合流。全局镜头、自由坐标、自定义 Python、素材外部路径及 Ren’Py 插值标签不在本实验契约。bbox 是可见 alpha 的保守外接矩形，边界相交即拒绝。音效轨迹记录已触发的频道，实际声道状态以引擎证据为准。

~~~sh
python="$runtime/.venv/bin/python"
sdk="/path/to/renpy-8.6.2-sdk/renpy.sh"
r1="$scratch/inputs/evaluations/m20/repair-r1/state"
"$python" "$m21/tools/m21.py" check --runtime "$runtime"   --board "$m21/fixtures/scene.yaml" --source "$m21/fixtures/STG001.yaml" --out "$scratch/control-review"
"$python" "$m21/tools/m21.py" build --runtime "$runtime"   --board "$r1/C-SC001-r1.yaml" --legacy-safe --out "$scratch/r1-c"
RENPY_PATH_TO_SAVES="$scratch/r1-c-saves" "$sdk" "$scratch/r1-c/project" run
"$python" "$m21/tools/m21.py" blind --runtime "$runtime" --legacy-safe --native-tests   --board "$r1/A-SC001-r1.yaml" --board "$r1/B-SC001-r1.yaml" --board "$r1/C-SC001-r1.yaml"   --out "$scratch/r1-probe"
"$python" "$m21/tools/run_native.py" --sdk "$sdk" --project "$scratch/r1-probe/project"   --out "$scratch/r1-native-evidence" --variants 3
"$python" "$m21/tools/m21.py" build --runtime "$runtime" --native-tests   --board "$m21/fixtures/scene.yaml" --source "$m21/fixtures/STG001.yaml" --out "$scratch/control"
"$python" "$m21/tools/run_native.py" --sdk "$sdk" --project "$scratch/control/project"   --out "$scratch/control-native-evidence" --control
M21_RUNTIME="$runtime" "$python" -m pytest -q "$m21/tests"
~~~

引擎回放输出每个交互的实际状态日志和帧。干净重跑时换新的 --out，存档与签名不会串进旧原型。生成的分组对应表、内部运行目录、原图和存档属于本地交付边界。

## DSH 安装与两种调用

安装器只复制审核过的项目 Skill。它按字节验证内容，拒绝覆盖修改过的安装目录。把目标限定在专用项目的本地 .agents/skills。项目以外已有 Skill 无需清理。

~~~sh
profile="$scratch/dsh-profile"
"$python" "$m21/tools/skills_check.py" install --skills-dir "$profile/.agents/skills"
"$python" "$m21/tools/skills_check.py" verify --skills-dir "$profile/.agents/skills"
# 完成后可在保证文件仍和固定提交相同的前提下移除实验副本
"$python" "$m21/tools/skills_check.py" remove --skills-dir "$profile/.agents/skills"
~~~

- 可发现方式：从隔离项目根启动 DSH，确认 mygal-storyboard-v2 和 mygal-storyboard-review 可见。创作会话点名 mygal-storyboard-v2，只给冻结输入清单，记录实际 loads、源码 SHA、模型和可见用量。随后在独立新会话调用 mygal-storyboard-review，并提交轨迹与实际帧的路径。问题单提示在 [report.md](skills/mygal-storyboard-review/references/report.md)。
- 显式读取方式：宿主未发现条目时，在独立会话显式读取对应 SKILL.md 及其相对路径引用。记录为 read fallback，附实际读取文件和 SHA。先排除 cwd、软链接、文件名和 UTF-8 问题。两种方式都只使用文件读取和可选本项目验证命令。
- 冻结旧脚本、目录与证据，创作和审查都使用 DSH 自己的分支。技术问题附最小输入、运行时版本和复现命令；导演语义和稿件按 DSH 审查处理。Codex 单独完成本地安装验证和合成回归，真实 DSH 会话由 DSH 记载。

## 核对上游

用 upstream-lock.json 的 git_url、commit 和 checkout 在本地目录检出每个固定提交，再执行本地 SHA 核对。此命令不会安装或修改上游项目。

~~~sh
"$python" "$m21/tools/skills_check.py" check --upstream-dir "$scratch/upstream" --mygal-repo "$PWD"
~~~

## 素材差分与盲评限制

固定的表情图虽然共用 alpha 轮廓，衣服、身体与发丝仍可能发生大量像素变化。Windows 补图要求分角色对齐原 neutral，提供同衣服、同姿势、同锚点的 RGBA，只在脸部范围改变像素；A 需 smile 与设计需要时的 uneasy，B 需与 neutral 完全同底的 smile 和 uneasy，保留 SHA、alpha bbox 及脸外差分结果。所有对照须同用合格素材。DSH 结合实际画面、表情和音频完成独立验收，再由作者决定是否恢复盲评。
