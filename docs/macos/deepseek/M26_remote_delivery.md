# M26-R1 · 私有远端交付

2026-12-06 · 任务书 [M26-R1](https://github.com/linwenzhu/mygal/blob/main/docs/tasks/m26_r1_private_remote.md) · 旧仓库 `feature/m22-dsh-eval` · 引擎代码未修改 · 真实模型请求 **0** · 费用 **0**

## 结论

**两个私有远端已完成首次正常推送，远端 `main` SHA 与 Codex 固定本地提交逐字一致。** Generator `beb7bb43…`、Game `bb7abbde…` 已发布；没有改代码、改历史、force push 或再次改 visibility。远端 clone 重新跑 6/19 测试、协议 hash、包 validate/import 通过。Windows M26-E 仍 pending。

## 1. 认证、可见性与空仓库门禁

- GitHub 登录身份：`linwenzhu`。
- 本机未安装 `gh` CLI；使用已登录的 `git credential` + GitHub 官方 REST API 核查，未打印/保存 token。没有执行可见性修改；两仓库由作者本人改为 Private。
- 推送前核查：

| 仓库 | visibility | private | default | admin/push | refs |
| --- | --- | --- | --- | --- | --- |
| `linwenzhu/mygal-generator` | private | true | main | true/true | 空 |
| `linwenzhu/mygal-game` | private | true | main | true/true | 空 |

- 原 `linwenzhu/mygal` 未改；未改第三方权限。

## 2. 本地安全审计（推送前）

- 两个独立本地仓库固定提交/干净工作树：
  - Generator `beb7bb437a5f77a09df3e9a222469403341196b7`；独立历史 3 commits；tracked 62 files。
  - Game `bb7abbde4cec557997a32c5ccd423043a92fb341`；独立历史 1 commit；tracked 40 files。
- 未包含旧 MyGal 仓库历史、`.venv`、build、zip、bundle、模型日志、session、真实审批/truth/密钥或权重；最大文件为 Game OFL 字体约 2.3 MB。
- 扫描 `ghp_`/`github_pat_`/`sk-`/AKIA/private key/password/secret 等无命中；绝对旧路径无命中。
- 一个迁移的 `mygal-storyboard-v2` Skill 参考含极短 SC001 测试示例（`SC001_L008`/`CHR_TEST_B`），属于技术文档示例，不是完整私有剧本、审批或 truth；`PROTOCOL.md` 明确说明历史 SC001 媒体不在 Beacon fixture。
- 许可：Oh Story MIT/来源锁、Ren’Py 字体 OFL、Beacon fixture CC0；无未授权媒体。
- 结论：可推送；未修改任何引擎代码/历史。

## 3. 首次推送与远端 SHA

使用非强制 `git push origin main`，从各自独立 clone 推送；目标原为空：

| 仓库 | 本地/远端 main SHA | 推送 |
| --- | --- | --- |
| `mygal-generator` | `beb7bb437a5f77a09df3e9a222469403341196b7` | new branch main |
| `mygal-game` | `bb7abbde4cec557997a32c5ccd423043a92fb341` | new branch main |

- `git ls-remote` 读回：两仓库 `HEAD` 与 `refs/heads/main` 均为上述 SHA；无额外 refs。
- GitHub API 认证读回：两仓库 `private=true`、`default_branch=main`、`admin/push=true`；`pushed_at` 已更新。
- 没有 local commit 与 remote commit 混淆：远端 SHA 即固定 SHA。

## 4. 远端 clone 复验

- 从私有远端重新 clone 到 `/private/tmp/m26-remote-verify/{generator,game}`；HEAD 与上述固定 SHA 一致。
- 独立 `.venv`（Python 3.12.14，离线 locked）：
  - Generator tests **6 passed**；
  - Game tests **19 passed**。
- 协议 hash（两端/远端一致）：schema `3a019c…`、profile `0eb26ff5…`、contract `bf8ec4…`。
- Generator `validate` Beacon/Reading 均 exit 0；Game `import` Beacon exit 0（2 scenes/13 strict）；未重跑已通过的 native/build（M26-D 7c372af 已验，避免重复大规模测试）。
- 无新增模型请求；无费用。

## 5. 可复验入口

```sh
git clone https://github.com/linwenzhu/mygal-generator.git
git -C mygal-generator checkout beb7bb437a5f77a09df3e9a222469403341196b7
git clone https://github.com/linwenzhu/mygal-game.git
git -C mygal-game checkout bb7abbde4cec557997a32c5ccd423043a92fb341
```

私有仓库需要 `linwenzhu` 账号或获授权访问；ChatGPT/Windows connector 若不可见，需作者单独授予该仓库访问，不通过公开仓库解决。

## 6. 剩余

- Windows W15 优先；M26-E 的 Windows 私有 Game 原生/build 验收仍 pending。
- 作者入口仍为 `.local/m26/author/开始试玩.md`（Beacon 内部 Mac 包）；本次不改构建/内容包。
- 不启动 M27、不公开仓库/素材、不修改引擎代码。

## 7. 判定

**M26-R1 macOS 远端交付：完成。** 两目标 Private、空仓库门禁通过、首次推送非强制、远端 main SHA 精确匹配、远端 clone 测试/协议/包入口通过；引擎未改；Windows pending。
