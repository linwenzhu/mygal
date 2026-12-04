# MyGal W12 Windows 构建与实机验收报告

2026-12-04 · 固定源码 `8abf49280db9fdff3378280174183cbe46b35faf`（`feature/s0-windows-assets` 的集成内容，验收在 detached worktree 中进行）· 版本 `0.1.0-s0`

**结论：从固定提交重建的 Windows 内部测试包构建成功，10 项素材哈希 10/10 一致；Ren'Py Lint、5 个原生用例（32 项断言）、解压包与包内 `MyGal.exe` 的实机三进程序列全部通过；两条路线、跨进程存读档、中文、BGM/SFX、快进/回滚与 ATL 显示均已在 Windows 本机实测。公开门禁仍被拦截，未上传、未公开发布、未提交或推送。**

## 固定源码

| 项目 | 值 |
| --- | --- |
| worktree | `F:\MyGal-AI\work\integrated-build`（detached HEAD） |
| HEAD | `8abf49280db9fdff3378280174183cbe46b35faf` |
| 提交说明 | `content: import approved Windows S0 assets and build internal packages` |
| 提交时间 | 2026-12-04 22:52:44 +0800 |
| worktree 状态 | 干净（`git status` 无输出；`.local/` 已在 `.gitignore`） |
| 关系 | Mac 集成证据中的 `371df0e` 为本提交的祖先（`git merge-base --is-ancestor` 成立） |

所有命令在 `F:\MyGal-AI\work\integrated-build` 下执行，构建产物只写入 `.local/build/`，不改动源码树。

## 素材哈希核对（10/10）

以 `assets/manifest.yaml` 的 `sha256` 对照 worktree 中 `game/` 实际导入文件（`Get-FileHash -Algorithm SHA256`），并复核 `test_only: true`：

| asset_id | 结果 |
| --- | --- |
| `BG_TEST_ROOM_DAY` | 一致 |
| `BG_TEST_ROOM_NIGHT` | 一致 |
| `SPR_TEST_A_CASUAL_NEUTRAL` | 一致 |
| `SPR_TEST_A_CASUAL_SMILE` | 一致 |
| `SPR_TEST_B_CASUAL_NEUTRAL` | 一致 |
| `SPR_TEST_B_CASUAL_UNEASY` | 一致 |
| `SPR_TEST_B_CASUAL_SMILE` | 一致 |
| `BGM_TEST_DAILY` | 一致 |
| `SFX_TEST_TAPE` | 一致 |
| `SFX_TEST_RAIN` | 一致 |

- 结果：**10/10 一致**，无缺失、无改动；10 条均标 `test_only: true`。
- 解压后的包内同名文件再次核对：**10/10 一致**（见 [18-package-verify.log](logs/build/18-package-verify.log)）。
- 集成证据核对：`docs/macos/deepseek/evidence/build-packages.txt` 记录同一批 10 项导入素材（imported media 10）与旧占位排除 10 项，和本轮构建结果一致。

## Python 门禁

| 命令 | 退出码 | 结果 |
| --- | --- | --- |
| `uv sync --locked` | 0 | 建立 `.venv`，Python 3.12.13，8 个依赖 |
| `uv run --locked python -m pytest -q` | 1 | **60 passed, 4 failed** |
| `uv run --locked python -m tools.validate_assets --probe-audio` | 0 | `Assets: 10 verified` |
| `uv run --locked python -m tools.check_dialogue --strict` | 0 | `Ren'Py dialogue and options: 48 verified` |

`pytest` 的 4 个失败全部是 Windows 本机环境/检出差异，不是被测代码逻辑回归：

1. `test_refuses_symlinked_output`、`test_cli_refuses_symlinked_output`、`test_rejects_symlink_escape` 共 3 项：测试需创建符号链接，本机非提权进程报 `OSError [WinError 1314] 客户端没有所需的特权`（无管理员/开发者模式符号链接权限）。
2. `test_reference_project` 1 项：本机 Git 全局 `core.autocrlf=true`，检出时把索引中的 LF 转成 CRLF；测试按字节比较 `game/generated/assets.rpy` 与按 LF 生成的内容，故差异只在 `\r`。索引 blob 本身为 LF（`cat-file -p` 940 字节、CRLF=0）。

补充验证：用 `git -c core.autocrlf=false archive HEAD` 复制出 LF 检出版本再跑同一套测试，结果为 **61 passed, 3 failed**，仅剩上述 3 项符号链接权限失败，`test_reference_project` 通过。原始日志：[01-pytest.log](logs/build/01-pytest.log)、[17-pytest-lf-checkout.log](logs/build/17-pytest-lf-checkout.log)、[02-validate-assets.log](logs/build/02-validate-assets.log)、[03-check-dialogue-strict.log](logs/build/03-check-dialogue-strict.log)。

## Ren'Py Lint 与原生测试（临时工程）

Windows 等效 `tools/test_renpy.sh`：把 worktree 的 `game/` 复制到全新临时工程（排除 `saves/`、`cache/`、`*.rpyc`），设置 `RENPY_PATH_TO_SAVES` 为全新空目录，用 SDK 8.6.2.26112614 运行。

说明：`renpy.exe` 是 Windows GUI 子系统可执行文件，非交互 PowerShell 宿主下会立即返回、无法捕获输出与退出码。因此使用 SDK 自带控制台 Python 运行同一 `renpy.py`（`lib\py3-windows-x86_64\python.exe renpy.py <project> ...`），与 `renpy.sh` 在 macOS/Linux 上的调用方式等价，引擎相同（Ren'Py 8.6.2.26112614）。

```text
<sdk>\lib\py3-windows-x86_64\python.exe <sdk>\renpy.py <project> lint --error-code
  -> exit 0，48 dialogue blocks / 828 characters / 1 menu / 7 images / 11 screens
  -> save_and_stay                                 exit 0  PASSED  11 assertions
  -> reload_and_return                             exit 0  PASSED   8 assertions（跨进程读 1-1 存档）
  -> rollback_reselect preferences_and_skip atl_registry  exit 0  PASSED  13 assertions
```

断言口径与 Mac 验收一致：**5 用例 / 32 断言全过**。日志：[04-renpy-lint-temp.log](logs/build/04-renpy-lint-temp.log)、[05](logs/build/05-test-save-and-stay-temp.log)、[06](logs/build/06-test-reload-and-return-temp.log)、[07](logs/build/07-test-rollback-atl-temp.log)。

## 内部包构建

```powershell
uv run --locked python -m tools.build_entry --channel internal `
  --sdk F:\MyGal-AI\RenPy\renpy-8.6.2-sdk --packages win `
  --out F:\MyGal-AI\work\integrated-build\.local\build\deliver-win-20261204
```

| 项目 | 结果 |
| --- | --- |
| 门禁 | `Build gate: passed (internal)`，严格台词检查在门禁内通过 |
| 暂存 | 全新目录、非 symlink；`Copied media: 10` |
| 排除 | `Excluded media: 10`（旧未索引占位：`game/images/s0/*` 7 个、`game/audio/s0/*` 3 个） |
| 暂存标记 | `source commit: 8abf492`，`channel: internal`，staged at 2026-12-04T23:04:43+08:00 |
| 分发 | SDK 的 `renpy.exe launcher distribute ... --no-update --package win`；退出码 0，耗时 25.8 s |
| 产物 | [`MyGal-S0-win.zip`](<F:/MyGal-AI/work/integrated-build/.local/build/deliver-win-20261204/dist/MyGal-S0-win.zip>)，37,980,492 字节 |
| SHA-256 | `9bf9027df07612a21ff9ef559c350bf3d99acfe72c61e15b92dff466fdff3a7c` |

`--packages win` 与 `_distribute_argv`/`_distribute_confirmed` 的 Windows 形式兼容：`_distribute_confirmed` 在 SDK 的 `launcher/game/distribute.rpy` 中确认了 `distribute`/`--package`/`--no-update`，实际命令即上述 `renpy.exe launcher distribute`，未绕过门禁。日志：[08-build-dryrun.log](logs/build/08-build-dryrun.log)、[09-build-internal-win.log](logs/build/09-build-internal-win.log)。

## 解压内容检查

ZIP 解压到全新目录 `F:\MyGal-AI\work\integrated-build\.local\build\qa-pkg-20261204-230524\MyGal-S0-win`：

| 检查项 | 结果 |
| --- | --- |
| 顶层 | 单一目录 `MyGal-S0-win/` |
| 条目 | 1509（文件 1378、目录 131） |
| 可执行文件 | `MyGal.exe`，107,520 字节，PE `machine=0x8664`（x86-64）、subsystem=2（Windows GUI） |
| 引擎目录 | `lib/`（`py3-windows-x86_64`、`python3.12`）、`renpy/`、`MyGal.py` |
| 游戏目录 | `game/`：脚本 `*.rpyc` 72 个、保留 `*.rpy` 59 个 |
| 导入素材 | 图像 7、音频 3，共 10，SHA-256 与 manifest 10/10 一致 |
| 旧占位 | `game/images/s0/`、`game/audio/s0/` 条目 **0** |
| 存档残留 | 包内 `game/saves/` 条目 **0**（干净构建） |
| 构建信息 | `game/cache/build_info.json`：`MyGal · 闭馆前` / `0.1.0-s0` |

详细清单与哈希见 [18-package-verify.log](logs/build/18-package-verify.log)。

## 实机运行（Windows 11 10.0.26200，i7-11800H + RTX 3060 Laptop）

对解压后的包根目录，用 SDK 引擎和包内 `MyGal.exe` 各跑一遍完整三进程序列；存档目录均为全新空目录，`save_and_stay` 与 `reload_and_return` 使用同一存档目录以验证跨进程存读档。

**A. 解压包根目录 + SDK 引擎（输出与断言可捕获）**

```text
lint --error-code                      exit 0
s0.save_and_stay                       exit 0  PASSED  11 assertions
s0.reload_and_return                   exit 0  PASSED   8 assertions
s0.rollback_reselect + s0.preferences_and_skip + s0.atl_registry
                                       exit 0  PASSED  13 assertions
```

**B. 包内 `MyGal.exe` 本体（真实可执行文件，退出码判定）**

```text
MyGal.exe <pkg> test s0.save_and_stay                    exit 0
MyGal.exe <pkg> test s0.reload_and_return                exit 0  （新进程读到前进程的 1-1 存档）
MyGal.exe <pkg> test s0.rollback_reselect ...            exit 0
```

日志：[11](logs/build/11-test-save-and-stay-package.log)、[12](logs/build/12-test-reload-and-return-package.log)、[13](logs/build/13-test-rollback-atl-package.log)、[14](logs/build/14-exe-save_and_stay-exe.log)、[15](logs/build/15-exe-reload_and_return-exe.log)、[16](logs/build/16-exe-rollback_atl-exe.log)。

实测覆盖：

- **两条路线**：`save_and_stay` 选「留下来」后 `s0_route == "stay"`；`reload_and_return` 从存档进入选择并选「先把磁带交还给她。」后 `s0_route == "return"`，均断言 `s0_finished` 并回到主菜单。
- **跨进程存读档**：进程 1 存 1-1 并断言 `renpy.can_load("1-1")`；进程 2 断言 `can_load("1-1")`、打开读档界面并加载成功，随后完成 return 路线。包内实跑存档目录未出现旧存档混用。
- **中文与排版**：Lint 统计 828 个字符；`03-zh-dialogue.png` 为 1920×1080 中文对白（含长句、引号）。`01-title`、`02-choice`、`04-save` 同为 1920×1080。
- **BGM/SFX**：断言 `renpy.music.get_playing(channel="music") == BGM_TEST_DAILY`；选「留下来」后断言 `sound` 通道正在播放 `SFX_TEST_RAIN`；回滚改选 return 后断言雨声不再播放。
- **快进/自动/回滚**：`preferences_and_skip` 断言自动播放开关、快进到选择菜单；`rollback_reselect` 回滚重选并确认 `s0_route` 清空、日景恢复。
- **ATL**：`atl_registry` 执行 `s0_test_atl` 中登记的原生 ATL 变换（`slow_zoom`、`enter_left/right`、`shake`、`bounce`、`move_center`、`fade_in/out`、`close_up`、`step_back` 等）并在 1920×1080 下渲染。
- **显示**：GL2 渲染器，`virtual=(1920,1080) drawable=(1920,1080)`，NVIDIA GeForce RTX 3060 Laptop GPU。

截图证据（均为本轮实机产物）：[标题](logs/build/evidence-package-exe/01-title.png)、[选项](logs/build/evidence-package-exe/02-choice.png)、[中文对白](logs/build/evidence-package-exe/03-zh-dialogue.png)、[存档](logs/build/evidence-package-exe/04-save.png)。临时工程与 SDK 包根目录的对应截图分别在 `logs/build/evidence-source-tests/`、`logs/build/evidence-package/`。

> 如实记录：包内 `MyGal.exe` 首次三连跑时，解压树里残留了此前 SDK 测试写入的 `game/saves/`，`reload_and_return` 曾出现一次 exit 1，该次日志随后续运行覆盖未保留。隔离旧 `game/saves/`、改用全新存档目录后，重复完整三进程序列全部 exit 0（11+8+13 断言）。交付 ZIP 本身不含 `game/saves/`，不影响交付包。

## 与 Mac ZIP 的差异说明

任务给出的 Mac ZIP SHA-256 `ac7868ce657600feea4745532a34ba100aa1249cf12bdd4e18b561e4d0c7f472` **在本机检出代码、文档与磁盘中均未找到**；本机可核对到的 Mac 侧记录为：

| 包 | 记录位置 | SHA-256 |
| --- | --- | --- |
| `MyGal-S0-mac.zip`（Mac 本机构建） | `docs/macos/deepseek/evidence/build-packages.txt` | `5a5688b97262d24a6003e36fd887371ce5d2c3228b25792d21283665b822bbe1` |
| `MyGal-S0-win.zip`（Mac 端交叉构建，37,980,352 字节） | 同上 | `de4a8d2790316d2e6cc1c3e5d6b9d797aebbb4a77d88dc60baebca3d096dd112` |
| `MyGal-S0-win.zip`（更早一轮验收文档） | `docs/macos/S0_macos_acceptance.md` | `5d5fd9d09fadd5b48cf31333b912d8bb9a664ec8e3ebf969f4764665c69911e9` |

> 按最新审阅（2026-12-04-s0-w11-w12-m19）：正式 Mac 包证据以 `1dfc5c4` / `8abf492` 的记录为准 —— Mac 本机构建 `MyGal-S0-mac.zip` = `56680c69…`，Mac 端构建的 `MyGal-S0-win.zip` = `ac7868ce…`。上表列出的其它 Mac 侧哈希来自不同阶段或更早文档，仅作对照；本报告重建的 Windows 包与它们均不宣称字节同一，同源对照应比较包内 `game/` 素材哈希而非 ZIP 哈希。

本机重建的 `MyGal-S0-win.zip` 为 **37,980,492 字节 / `9bf9027d…`**，与上述任何哈希都不同，与 Mac 端交叉构建的 Windows 包体积只差 140 字节：

- **不宣称字节同一**。ZIP 的构建时间、条目顺序、压缩结果以及 `game/cache/` 内编译产物会随构建机与构建时刻变化；即使同一提交，两台机器独立重建也不会得到相同哈希。
- 本轮构建基于固定提交 `8abf492`；Mac 端集成包记录为 `371df0e`（本提交祖先）。素材集合、10 项导入素材哈希、用例断言数一致，但包字节不同属预期。
- 若需同源对照，应在拿到 Mac 端 `ac7868ce…` 对应文件后比对其内部 `game/` 内容（尤其是 10 项素材哈希与 `*.rpyc`），而不是比较 ZIP 哈希。

## 公开门禁与发布状态

- `uv run --locked python -m tools.build_entry --channel public --dry-run` **被拦截（exit 1）**：`test_only` 素材、fixture 剧本未 approved、旧未索引占位媒体均在阻断项中；未创建任何输出目录。日志：[20-public-gate-blocked.log](logs/build/20-public-gate-blocked.log)。
- 本 ZIP 仅为**内部测试包**，**未上传**至 Releases、网盘、Git LFS 或 Git；**未提交、未 push、未合并 main、未改仓库可见性**，也未调用 Codex。
- 未做代码签名/公证，未验证 SmartScreen 与分发体验；游戏关闭 Ren'Py Save Sync。

## 限制

- `pytest` 在本机受 3 项符号链接权限限制；另 1 项为 `core.autocrlf=true` 检出差异。LF 检出版本复测后仅剩 3 项权限失败，未改动仓库或测试。
- 音频验收只到“进入播放状态/回滚后停止”的断言级，未做主观听音与设备输出核验。
- 截图来自测试模式自动截图（1920×1080），未覆盖其他分辨率；中文排版仅由截图与 Lint 字符统计佐证。
- 内部包仍含 `test_only` 素材与 fixture 剧本，公开发行前必须替换正式素材、冻结正式剧本并通过公开门禁。
- 本轮未验证跨机器拷贝、杀毒/系统策略拦截及长时间稳定性。

## 证据与日志

原始日志与截图位于 [`docs/windows/logs/build/`](logs/build/)：

- 环境与依赖：`00-uv-sync.log`
- 门禁：`01-pytest.log`、`02-validate-assets.log`、`03-check-dialogue-strict.log`、`17-pytest-lf-checkout.log`、`20-public-gate-blocked.log`
- Lint/临时工程测试：`04`–`07`
- 构建：`08-build-dryrun.log`、`09-build-internal-win.log`
- 解压包 SDK 测试：`10`–`13`
- 包内 `MyGal.exe` 实测：`14`–`16`
- 汇总与清单：`18-package-verify.log`、`19-results-summary.txt`
- 截图：`evidence-source-tests/`、`evidence-package/`、`evidence-package-exe/`

本报告只描述本机实测；未代表已上传或公开发布。

