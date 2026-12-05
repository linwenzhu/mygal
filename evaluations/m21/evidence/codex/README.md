# Codex 机器验收证据

- pytest.log 为本任务的 Python 回归，skill-and-source-check.json 是安装内容及来源哈希验证。
- r1 下为固定 DSH 33370b3 的匿名回放日志。不包含作者评分、源稿正文或身份对应表。路径测试的每个 M21_STAGE 记录由真正引擎阶段取得。几何、图像身份、alpha、底锚、缩放、背景及可见性为断言。含音乐取样值便于复查，声道实测见 control-motion.log。
- control 下为合成样例的同引擎回放，sc002-interface.log 为外部冻结稿连接检查。原始工作目录里的 motion 试跑曾因写 PNG 耗时超过采样窗口，最终脚本独立重放同一入场以取得早期和中间时点。最初匿名测试曾共享 game/saves，最终按物理项目目录分开。
- 原始 PNG 在运行器每个版本输出目录的 frames 目录；frame-sha256.tsv 记录本机输出的哈希供审计。控制图像可按 [HANDOFF](../../HANDOFF.md) 的两个运行器命令重建。本机本轮证据位于同一 Codex 工作区的 work/m21-run/native-r1-latest 和 work/m21-run/native-control-final；自动推进使用 work/m21-run/control-autoplay。
- asset-diff.json 由 tools/asset_diff.py 计算。比较同角色 source baseline，alpha>0 区域统计 RGB 改变，alpha 蒙版单独比对。程序没有调用外部图像服务。

GitHub 证据目录保存日志和哈希，日志仅去除行尾空格与 BOM。带内部美术的逐帧 PNG 和存档留在本地。
