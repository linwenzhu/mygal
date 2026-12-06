# M26-R1 · 私有仓库与已完成代码推送

2026-12-06 · 作者明确授权：将 linwenzhu/mygal-generator 和 linwenzhu/mygal-game 改为 Private，继续 M26 远端交付。仅限这两个目标仓库；原 linwenzhu/mygal 保持当前可见性，不改名、不删除、不重写历史。

Codex 已交本地独立引擎（Generator beb7bb437a5f77a09df3e9a222469403341196b7，Game bb7abbde4cec557997a32c5ccd423043a92fb341）；旧迁移报告 168503d469a5f56e34b6ff5ba0d3f20dea80cb60，DSH 复验 7c372af7f59e6c85aa8d955847f2bbd3daa3c026。当前管理连接核查两目标为 public、空仓库、admin/push 权限 true；实际本机 gh 认证需独立核验。M26 总任务不变，无新增模型请求，不重做迁移。

1. 核对当前 GitHub 登录身份和两个精确目标的权限、visibility、refs、已有内容。已有未确认提交/冲突时停下报告，不覆盖、不 force push。仅对这两个仓库执行作者批准的可见性变更。使用本机已登录 GitHub CLI（先检查 gh repo edit --help）或等效已授权官方 API：
```sh
gh repo edit linwenzhu/mygal-generator --visibility private --accept-visibility-change-consequences
gh repo edit linwenzhu/mygal-game --visibility private --accept-visibility-change-consequences
gh repo view linwenzhu/mygal-generator --json nameWithOwner,visibility
gh repo view linwenzhu/mygal-game --json nameWithOwner,visibility
```
不得公开 token、索要已配置凭据、扩大第三方权限或更改原 mygal。命令/权限不可用时，报告准确错误并给作者手动 Settings → Danger Zone → Change repository visibility 的两个链接；不要尝试绕过。确认两者均 PRIVATE 后才开始推送。

2. 检查两个本地独立仓库与 bundle 固定提交、干净工作树、远端 URL、源代码/历史中密钥、私有剧情/审批/模型日志、未授权素材、权重和构建物；许可边界按 M26，私有不代表可无条件上传任何数据。已有提交若不安全，保留本地历史，不直接推送，报告并形成安全修订的固定 SHA。禁止把旧 MyGal 仓库历史或整个本机工作目录直接推入新仓库。
3. 使用正常非强制首次推送，将各自经检查的固定代码发布到相应 private 仓库 main（已有 refs 冲突则停止）。从 GitHub 认证读回 visibility、default branch/main SHA；与本地固定提交对应核验。可使用 git ls-remote、gh repo view；报告实际远端 commit、代码是否完全交付、是否发生必要安全修订。不要把 local commit 当 remote commit。
4. 更新旧 repo feature/m26-decouple 的 docs/macos/M26_remote_delivery.md，记录两目标私有状态、固定远端 SHA、可复验 clone/安装入口、权限阻塞/剩余工作。只提交脱敏报告，原 M26 历史验收保留。
5. macOS DSH 在固定远端可访问后只需认证 clone/检查 SHA/协议/测试包，独立复验必要入口，不重跑已通过的模型实验，不重复大规模测试。Windows W15 优先，完成后按 M26-E 固定 Game 私有远端及合法 Beacon 包验收；不公开仓库或素材来解决访问问题。若私有仓库对 ChatGPT 或 Windows connector 不可见，报告需要用户授权该仓库访问，不扩大权限。


## 最新执行确认（2026-12-06，覆盖第1步中的可见性修改操作）
作者已经亲自修改两个仓库为 Private；管理端通过认证 GitHub 接口核实两目标均为 private、size=0、admin/push=true，原 mygal 仍 public。Codex 不需要再次改可见性，只在本机复核 PRIVATE 与空 refs 后直接执行第2–4步安全检查、正常首次推送、远端SHA验证与报告。若发现状态变化则停止。无需重做 M26 或请求作者重复修改。


## 最新执行分工（覆盖此前 Codex 推送安排）
作者要求简单任务交 DSH。M26-R1 远端交付由 **macOS DSH** 全权执行：只读核查 Codex 已完成的两个独立本地 Git 仓库/bundle、固定 SHA、敏感文件及许可、远端 PRIVATE 和空 refs；满足门禁后正常推送并核验两个远端 main SHA。不得修改引擎代码、重写历史、强推、再次改仓库可见性或重新生成。若源码/bundle 缺失、固定提交不符、安全扫描失败、权限/冲突等实际工程阻塞，停下报告；仅需要代码修改时才另派 Codex。交付报告写入旧 repo 自己的 feature/m22-dsh-eval：docs/macos/deepseek/M26_remote_delivery.md（覆盖此前第4步的 Codex 分支及报告路径），记录实际远端状态与 SHA。无需重复独立验收。Windows W15 不变。
