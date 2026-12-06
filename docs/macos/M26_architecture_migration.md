# M26-A/B/C · MyGal 制作与运行分离

2026-12-06 · 管理任务固定读取自 `da29ec85c476aee7fdbb62f8a80187cd04ac68a9`。已实际创建两个本地 Git 仓库，分别提交、干净检出并隔离运行。旧仓库用于管理、历史与本次公开安全迁移桥。没有合并 main、改写实验分支或发起新模型请求。

| 独立工程 | 本地固定提交 | GitHub 核查 |
| --- | --- | --- |
| mygal-generator | `beb7bb437a5f77a09df3e9a222469403341196b7` | [已有同名仓库](https://github.com/linwenzhu/mygal-generator)，GitHub 返回 public，代码推送待私有目的地 |
| mygal-game | `bb7abbde4cec557997a32c5ccd423043a92fb341` | [已有同名仓库](https://github.com/linwenzhu/mygal-game)，GitHub 返回 public，代码推送待私有目的地 |

管理员及推送权限存在，目标在执行首尾两次核查均是 public。本轮按任务书停在远端隐私门禁，两个目标的已有内容、可见性和权限保持原状。旧仓库仅提交脱敏报告、协议快照、安全打包脚本及原创合成夹具。本机两个 Git bundle 是完整、独立历史，已用 `git bundle verify` 核对。生产切换待独立验收。

## 迁移台账

| 固定源 | 提取路径与去向 | 依赖、授权与当前证明 |
| --- | --- | --- |
| 旧 main `e1b9080` 及 M26 管理提交 `da29ec8` | 旧仓库管理，M26 仅追加迁移桥 | 保留所有历史 |
| `8abf492`，参考 `0feddb9` | `game/{gui,screens,options,transforms}.rpy` 与 OFL 字体进 Game；角色声明、入口、状态和保存目录由包动态生成。旧发行门禁和已确认的 SDK distribute 用法迁入构建器 | 字体许可随包，旧 S0 资产依旧仅内部许可，本机另行取用。原项目生产媒体与原测试包未复制到新源码 |
| `1dfc5c4` | `mygal-avg`、文风、剧情模板进 Generator。批准的 Oh Story 声明与追踪事实作为独立项目输入 | 追踪仍由上游原格式维护，项目的作者真相、知识和读者信息独立隔离 |
| `b379fb7` | M21 编译器、舞台状态和 ATL 进 Game。静态能力表、创作/审查 Skill 进 Generator | Game 用包内图、资产 ID 和角色，释放原 runtime root 依赖 |
| `290c2a3` | M21 V2 的 SC001 本机正例 | 实际兼容，全量素材来自原内部许可。SC002 旧历史保留，第二个工程验收改用原创跨场景 Beacon |
| `e098f90` 与 Oh Story `545d022` | 写作、solo 审稿、去味的锁定文字/引用、来源证据与 MIT 许可 | 旧评测账本、真实合成首稿及会话不迁。DSH 独立加载验收待 DSH 端 |
| `436eb8d`、`f50fae1` | 原 M24 的逐句/姿态观察及隔离实机方法进 Game；历史分支错误只以本机原件做故障复验 | 两个项目逐句和动作中间帧通过。叠化中间态未单独量测，音频实际听感未知 |
| `e2cbf70`、`bfd6afc` | Generator 泛化 M25/M25-R1 引文校验、受保护节拍、精确额外申请、独立批准、精确哈希、事实确认。Game 保留共享段有限修复 | 合成批准链成功，测试拒绝自批、换稿、伪造批复和越权范围。私有 truth、稿件、审批与试验状态留原地。历史 M25 M 分镜仍未运行 |
| `6cf18c7` | 生产 Router 作为现有 DSH 的可选入口 | 两端无运行依赖或主动模型调用 |
| `d6f41fb` | Windows 交接兼容检查、原 S0 已授权清单导入、W14 仅元数据与标准 | W14 彩图状态待授权复核，W15 新音乐不在本次交付。Windows 原生验收待 DSH |

## 冻结契约

[Content Package v1](../../handoff/m26/protocol/PROTOCOL.md) 是唯一业务交付边界。Generator 保存 canonical 模块，Game 只读 vendor 同一 hash，双方测试核对黄金包。v1 支持完整项目、多场景、有界可达图、分支选择、合流、显式跳转及布尔状态。不给包内脚本执行权限，禁止路径穿越和非登记媒体。Game 只发布通过校验的受管 runtime snapshot，原子更新每项目指针，保持旧版本与存档。实际 Windows 编译能力通过同一数据验证，Windows 引擎与发行包等待原生执行证据。

- schema SHA256 `3a019c82412e822736a9accd3fa99a2783bd65e4cdc84256e1aec1714597f317`
- `renpy-v2` profile v1 SHA256 `0eb26ff5cb36c982d82a9e5f445629f60a59a1743cd69e4c5bec472977809256`
- 可分享的 Beacon 内容包 SHA256 `135b72c0297060222949ee27f1332fc578a5956f09070c2cad53a6597060fb1d`

固定项目和证据见 [独立验收手册](M26_independent_engines_handoff.md)。
