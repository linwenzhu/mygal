# M24-C · SC001 同题分镜工具交接

M24-C 固定了《闭馆前》的剧本、选择分支、素材和演出规则。用同一套 M21 工具把模型首稿编译成 Mac 上能点选的匿名 Ren’Py 工程。Codex 本轮真实模型请求 0。旧 V2 只作为本地正例。真实三稿由 DSH 在预算获批后单次生成，每个模型一稿。

## 准备本机环境

在完整克隆中获取两条来源分支和任务书。将 `DELIVERY_SHA` 填为评审批准的完整 M24-C 提交，`SDK` 填为本机现有 Ren’Py 8.6.2.26112614 SDK 的绝对路径。交付分支为 `feature/m21-codex-toolchain`。

```sh
git fetch origin main feature/m21-codex-toolchain feature/m21-storyboard-v2
git cat-file -e '4bbae38a31cee13ffd2483cb5bb8e6ce5f783804^{commit}'
git cat-file -e '290c2a34fa12d096b3b41b6d8bcdefd764312adc^{commit}'
git cat-file -e '8abf49280db9fdff3378280174183cbe46b35faf^{commit}'
git cat-file -e 'b379fb7e07acc1bf68686071749b81969a1cd38e^{commit}'

DELIVERY_SHA='<批准的完整提交 SHA>'
SDK='/绝对路径/renpy-8.6.2-sdk/renpy.sh'
LAB=$(mktemp -d)
LAB=$(cd "$LAB" && pwd -P)
chmod 700 "$LAB"
git worktree add --detach "$LAB/codex" "$DELIVERY_SHA"
git worktree add --detach "$LAB/deps" 8abf49280db9fdff3378280174183cbe46b35faf
uv sync --project "$LAB/deps" --locked --offline
PY="$LAB/deps/.venv/bin/python"
M24="$LAB/codex/evaluations/m24/tools/m24.py"

M21_RUNTIME="$LAB/deps" "$PY" -m pytest -q "$LAB/codex/evaluations/m24/tests" "$LAB/codex/evaluations/m21/tests"
"$PY" "$M24" selftest --sdk "$SDK" --out "$LAB/reference"
```

已有同一锁定运行时的 Python 3.12 环境时，可直接将 `PY` 指到其解释器。依赖为锁定 PyYAML、Pillow，测试使用 pytest。`--offline` 依赖本机缓存，缺包时用已准备好的锁定环境或从批准的软件依赖源补齐缓存。无需安装新 SDK 或升级现有 DSH。实机步骤需要 macOS 图形会话。只读或无图形沙箱无法完成时保留日志，报告 `native_partial`。如果路径使用 macOS 的 `/tmp` 或 `/var` 别名，先用 `pwd -P` 得到真实路径；输出父目录必须存在，且在 Git 工作树之外。

`freeze-lock.json` 记录 Git 对象和各文件 SHA256。脚本比对两份冻结源 YAML、能力表、M21 工具、原始 Skill、契约、已获内部测试许可的素材、程序入口和 SDK 文件。实际运行再从 lint 日志核对 SDK 版本。题包包含 47 个 line ID，严格验收包含 46 段对白/旁白与 2 个选项。两条路线都走到 `sc001_end` 并返回标题。

## 给 DSH 的同题工作区

在各候选运行前让 DSH 确认 Skill 的加载方式和预算。候选为 DeepSeek Flash、Kimi K3.1 Pro、GLM 5.4，输出各一份原始 V2 YAML。统一使用下面一种模式。每个候选只读取对应目录，`codex`、`reference`、其他候选和外层工作区均不作为模型上下文。隔离会话并禁用无关 Skill，不给 review Skill 做预审或改稿。

```sh
MODE=read
for slot in 1 2 3; do
  "$PY" "$M24" prepare --skill-mode "$MODE" --out "$LAB/input-$slot" || break
done
cmp "$LAB/input-1/input-lock.json" "$LAB/input-2/input-lock.json"
cmp "$LAB/input-2/input-lock.json" "$LAB/input-3/input-lock.json"
```

- `native` 将相同 Skill 放进候选工作区的 `.agents/skills/mygal-storyboard-v2/`，`task.md` 首行是 Skill 命令。以 DSH 实际注册和调用事件、加载内容、引用读取记录证明成功。若宿主只把命令当文本或未加载契约，记录事实。当前 M24-C 仅实际验证两种题包，DSH native load 仍待 DSH 在生成前验证。
- `read` 在 `task.md` 附上同一 Skill 和契约全文，保留可独立核验的 `skill-source/` 副本。保存发给模型的完整 prompt、文件哈希和读取或注入证据。三组尽量都用同一方式。若预算内已经发出请求，保留首稿与执行偏差。
- 固定题包内含文字描述、素材注册和实测 alpha 几何。默认预览为空。只有确认授权后才能把与锁一致的同一份文件给所有候选，并记录每个实际可见的素材 ID 和 SHA256。二进制供本机引擎使用，模型题包和公开交付不携带预览。
- 两种题包的逐文件 SHA256 在 [evidence/input-bundles.json](evidence/input-bundles.json)。聚合值是排序后路径与 SHA256 的 UTF-8 JSON（固定缩进与换行）的 SHA256。提交未经人工、review Skill 或重试改动的第一份 `scene.yaml`。如有外层接口封装，单独留存其原始回复，只抽出模型此次提交的 YAML 字节。

## 编译、回放与匿名交给作者

DSH 在 `$LAB` 下保存三个不同文件名的 YAML 首稿和私有 `conditions.json`。从 [templates/conditions.json](templates/conditions.json) 为每份复制一行，键名是文件名。用 `shasum -a 256` 计算实际首稿和实际提交的 prompt SHA256，题包字段取各 `input-lock.json` 的聚合值。Skill 证据字段写本地生成日志的引用，模式未知时填 `unverified`。默认 `preview_sha256` 是空对象。写明加载模式、附加上下文或预览差异。模型身份、费用及原始会话证据保留在 DSH 的私有运行记录。

```sh
"$PY" "$M24" compare --sdk "$SDK" --out "$LAB/compare-01" \
  --conditions "$LAB/conditions.json" \
  --candidate "$LAB/first-1.yaml" --candidate "$LAB/first-2.yaml" --candidate "$LAB/first-3.yaml"
```

工具接受一至三份首稿，用系统随机源分配 A/B/C。在返回非零、有首稿无法运行或证据不足时，交付目录及原始 SHA 仍可用于复核。重跑请换一个输出目录，保留旧结果。按条件报告检查每份题包哈希和同批偏差。`conditions_match` 是报告字段与题包的匹配结果，DSH 再核对实际会话证据。

- `private/anonymous-map.json` 是随机映射。每个编号有 `original.yaml`、`report.json`。可编译稿还有 `build/review/SC001/` 下的分镜和状态轨迹。实机记录见 `native-summary.json` 和 `native/v1/`。在 `frames/` 找逐句和关键帧。具体文件可由 `native-summary.json` 的帧清单定位。作者评分锁定前，映射只由 DSH 管理。
- 共用门槛包含严格台词/选项校验、原始编译工程 lint、两路线精确逐句、回标题、存档读档、自动/快进偏好与回滚。单独的实机测试副本安装采样探针，避免改动作者体验工程。编译器检查路径和动画扫掠框，实机记录结算状态的实际立绘图、坐标、缩放和可见框。下部文本框擦边是人工复核提示。中间帧漏抓会留在覆盖报告。审美、表情动机、音频实听用 [templates/review.md](templates/review.md) 在本机逐项补审。
- 作者只接收 `author/`。打开「开始试玩.md」，双击相应 `.command` 后点「开始游戏」。也可用 `sh "$LAB/compare-01/author/试玩-A.command"` 启动 A。两次从标题独立选择「留下来，听完这十秒。」和「先把磁带交还给她。」。Esc 可开菜单，退出后换一个入口。每个编号保存自己的存档和偏好。入口使用本机绝对 SDK 路径，跨机时在体验 Mac 上重新组包。
- 失败编号在说明中标记无法体验。作者把 `scores.csv` 复制到另一个文件，只为可玩编号填 0–100 总分，备注可空。只收到序数偏好时单独原样记录，保留数字表未填状态。完整数字评分可按以下命令锁定。

```sh
"$PY" "$M24" lock-scores --author "$LAB/compare-01/author" \
  --filled "$LAB/author-filled.csv" --out "$LAB/compare-01/private/locked-scores.json"
```

录像可作为本地辅助，本轮未录屏。截图、工程、原始候选、评分和映射仅留本机；公开仓库只包含工具、模板、固定哈希及脱敏实机摘要。结束后可先保留所需私有证据，再从克隆中分别 `git worktree remove "$LAB/deps"` 和 `git worktree remove "$LAB/codex"`，两者均为临时工作树。

## 验收记录

见 [M24-C 实机与交接报告](../../docs/macos/M24_codex_storyboard_handoff.md)。旧美术差分、雨声短于剧情时长、无注册道具/钟声、未实听、部分转场未采样以及 R1-C 遗留断言仍标为开放。W14 资产有不同角色和画风，仍独立于本轮。旧 V2 无作者分数，写作暂定排名也不能用于推定分镜结果。
