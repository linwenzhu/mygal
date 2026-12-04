# M07–M09 · 原版分镜 Skill 与 MyGal 适配

作者在 S0-macOS 任务书确认已获 `renpy-storyboard` Skill 的复用与适配授权。范围为 MyGal 中的 Skill、模板与引用知识库。完整 `renpy-agent` 项目是 UNLICENSED，其完整流水线、外部服务及运行环境独立于本项目。

基线为 `9664c1af2d9e2920dcf1d00134e37417770984be`，在 `.agents/skills/renpy-storyboard/` 安装 5 个与原版一致的文件。原件按固定提交在本地恢复。适配文件纳入项目 Git。 [原版文件](https://github.com/little-KaoKao/renpy-agent/tree/9664c1af2d9e2920dcf1d00134e37417770984be/resources/renpy-storyboard) · [授权决策记录](../decisions.md)

```sh
bash tools/install_skills.sh
diff -qr .local/renpy-agent/resources/renpy-storyboard .agents/skills/renpy-storyboard
```

原版保留镜头、情绪与音画设计。适配版增加清单引用、能力白名单、稳定台词 ID 与双格式输出。full-inventory 用于决定基础 ATL、音频和普通菜单，effects-catalog 用于压低日常演出密度和安排室内昼夜变化，renpy-mapping 用于核对动作、音轨与分支实现。分镜结果使用已有占位资源，替换需求写入独立 YAML。

[原版实测输出](../../storyboard/comparison/SC001-B-original.md) · [适配版 Markdown](../../storyboard/scenes/SC001.md) · [适配版 YAML](../../storyboard/scenes/SC001.yaml) · [素材需求](../../storyboard/asset_requests/SC001.yaml)

另用官方 skill-installer 的本地安装脚本、固定 ref、`--method download` 与工作目录 `--dest` 成功恢复副本。与 MyGal 的安装目录逐文件比对一致。运行时对 A、B、C 分别创建只读 Codex CLI 会话。原版 B 和适配 C 都实际读取了对应 Skill 与上游知识库。C 的逐句检查通过后补了一处靠近门口的站位与交付路径说明，Markdown 和 YAML 同步更新。 [CLI 证据](evidence/codex-invocations.md)
