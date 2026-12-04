# 技术与管理决策日志
2026-12-04

| ID | 决策 | 状态/依据 |
|---|---|---|
| D001 | Ren'Py 8.x，固定剧本离线 AVG | 已定；8.6.2 为历史候选，实际锁定待实测 |
| D002 | Oh Story 为创作基础；优先 oh-story-dsh | 已定方向；DSH 插件、hooks、审稿和状态机制待验证；Codex 版本作备选 |
| D003 | 直接复用 renpy-storyboard，不部署完整 renpy-agent | 用户已确认获得 Skill 复用授权；授权证据和修改/公开分发范围仍需登记，不扩展到整个上游 |
| D004 | Windows RTX 3060 负责 ComfyUI/VNCCS/ACE-Step，Mac M3 16GB 负责剧本及集成 | 已定；Windows 显存待测，Mac 历史约26GiB剩余磁盘需复测 |
| D005 | DeepSeek Harness 主执行，Codex 核心工程，ChatGPT 指挥/审阅，作者最终批准 | 已定；Harness 兼容性及产出质量待实测 |
| D006 | 单一数据源、Markdown/YAML、Python+uv、Git，无运行时 AI/数据库/前后端框架 | 已定；数据协议待冻结 |
| D007 | 模型与服务逐项核查授权、版本、真实运行 | 已定；所有付费和大规模下载须作者确认；代码许可不等于模型/输出许可 |
| D008 | 管理文档由 ChatGPT 写入，执行端独立分支、验收后再合并 | 已定；main 只放已确认管理基线及审阅后代码，不强推 |
| D009 | 1500 字 PoC → 3000 字切片 → 12000 字 Demo | 已定方向；预算/工期/素材量是估算 |
| D010 | 暂不决定正式题材和人物 | 等待作者 |

历史研究保留于 ../dependency_research.md，不将后来获得的授权伪写为当时已知事实。
