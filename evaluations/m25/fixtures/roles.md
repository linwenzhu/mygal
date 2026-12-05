# M25 · 单次独立处理

每个阶段使用新会话与同阶段一致的固定 Skill。仅从本工作区读取明确提供的文件。保留 AVG 声线、事实先行、短篇节奏和独立审查。Oh Story 只借用其短篇创作方法、solo 设定核对和措辞诊断。跳过网文平台评分、作者记忆、追踪写入、外部对标、自动润色循环和委派。

- 审稿读取 scene.yaml、facts.md、characters.md、文风说明与审稿 Skill。按行 ID 提交 review.json 单个 JSON 数组。每项恰含 id、kind（objective/style）、severity（blocker/major/minor）、line_id、quote（同一行的逐字片段）、conflict（冲突事实或读感）、suggestion（最小修改建议）。不用预先指定问题数。客观冲突与审美意见分开。只交报告，不改文本。
- 修订读取同一份 scene.yaml、facts.md、characters.md、文风说明、对应 review.json 与写作 Skill。只提交一份 revised.yaml（沿用源剧本的 schema、标题、段落和选项）。在审稿定位处局部改写。允许调整本段行数，保留关键节拍和已建立事实。保留原行 ID 的段落、说话人与顺序。新对白/旁白用 SC001_R 加从 001 起的三位数字，不能作为新选项。遇到主观建议或错误报告，用事实裁决，允许不采纳。
- 分镜只依据本次冻结终稿与共同事实/素材/演出规则。使用既有 V2 契约。两个分支的角色、站位、表情和持续音乐在首次可见/可听的等待、转场或互动之前收束。只提交一份 scene.yaml，source_script 固定为 story/fixtures/scripts/SC001.yaml，调用独立分镜审查留给运行方。
