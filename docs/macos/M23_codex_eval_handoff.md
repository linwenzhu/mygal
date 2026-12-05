# M23-C 写作评测交付

2026-12-05 · 本轮完成零预算评测准备。冻结 W01/W02、固定写作 Skill、最多六稿的排程、原稿导入、匿名总分和单独揭盲。没有生成真实评测稿，真实模型请求 **0**，实际费用 **USD 0.00**。

- W01 保留 M22 T02《未盖章的地图》的人物、场景、选项和跳转，锁定日常关系推进。W02 从 T02B《花房清单》保留原人物及分支结构，补上值班卡伏笔、揭露顺序和罗珂的知识边界。两题均限 650–850 汉字。 [题包文件和 SHA](../../evaluations/m23/locks/fixture-outputs.json)
- 复用 M21 审过的 MyGal `1dfc5c4` 下 `.agents/skills/mygal-avg/SKILL.md` 与 Oh Story `545d022` 下 `skills/story-short-write/SKILL.md`。固定原文、文风规范和剧本流程的适用部分。M19 仅参考方法记录并保留原盲评。 [M21 写作审查](https://github.com/linwenzhu/mygal/blob/b379fb7e07acc1bf68686071749b81969a1cd38e/evaluations/m21/writing-skill-review.md) · [版本锁](../../evaluations/m23/locks/source.json)
- 实际 rc.5 临时 Host 从冻结 workspace 发现两个 Skill，一条消息在首个内存流前注入了两份完整指令，零工具调用。只有模型响应使用模拟器。显式读取回退生成独立哈希，给同组每个模型相同文本。 [Host 验证](../../evaluations/m23/evidence/rc5-skill.log) · [官方 Skill 支持](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/tool-skill/README.md)
- 复用固定 M22 的 plan、prepare/settle、SQLite 预留、SHA、成本、统计、匿名原稿与私有映射。给原匿名/导入函数增加可选的总分模式和排除钩子，旧 M22 默认保持前序兼容。合成流程验证缺费率、未授权、预算不足、重复、未决保留、自曝、跨模型串稿及原稿不可覆写。作者只见匿名稿、总分（0–100）和可选备注。 [测试摘要](../../evaluations/m23/evidence/summary.json)
- 待 DSH 完成准确模型目录、当前费率及所有收费路径的硬上限验证，GLM 先等 R4。M23 真实票据因零审批封闭。原 M22 的 R0 前置也保留，后续接入仍须明确合格 R0 证据或独立批准的前置成本。当前只跑离线，不成立代替性的 API 或 Router 入口。 [审批模板](../../evaluations/m23/templates/cost-plan.json)

[固定检出、离线命令与真实阶段手动流程](../../evaluations/m23/HANDOFF.md)
