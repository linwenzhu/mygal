---
name: mygal-storyboard
description: 使用已授权的 renpy-storyboard 为 MyGal 转换测试稿或正式剧本，生成对应的 Markdown 分镜、YAML 演出及素材需求。
---

# MyGal 分镜

读取相邻 `renpy-storyboard/SKILL.md` 和其 `assets/storyboard-template.md`。使用 `full-inventory.md` 了解选择，按 `effects-catalog.md` 的情绪索引选效果，用 `renpy-mapping.md` 核对 Ren’Py 映射。可用功能来自 `storyboard/schema/capabilities.yaml`。超出注册表的能力写成需求。

读取 `storyboard/schema/README.md`、`assets/manifest.yaml` 和指定源稿。从同一镜头设计输出 Markdown 与 YAML。Markdown 保留剧情节拍、角色、情绪、演出意图、音画和实现备注。YAML 保留 shot_id、segment、素材 ID、line_id 和控制流。逐行对应源稿，保留每句对白、旁白、全部选项和跳转。发现剧情与实现冲突时提交作者问题。

优先使用已登记素材。缺少资源写入 `storyboard/asset_requests/<scene_id>.yaml`，提供规格、场景和角色、情绪、优先级和参考。占位资产与替换需求可以共享稳定 ID。日常对话允许维持同一镜头。优先用站位、表情、常规转场、ATL、声音和基础选项。检查快进、自动播放、读档和回滚的连贯性。
