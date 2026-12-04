# DSH 内容候选

本目录存放 DeepSeek Harness 端产出的内容候选与证据，**不是**正式剧情，也不覆盖 Codex 已冻结的 SC001 基准稿和 `storyboard/comparison/` 的 A/B/C 对照。

## 目录约定

- `SC002/`：用现有测试夹具细纲 `story/fixtures/scenes/SC002.md` 完成的真实 DSH 创作候选。
  - `DSH-SC002-draft.md`：修订后的创作稿（686 汉字，35 行稳定 ID）。
  - `DSH-SC002-review.md`：solo 直审 + 插件 `oh_story_role` 独立复审记录与处理。
  - `SC002.yaml`：结构化源稿（状态 reviewing，用途 internal_test，未进入 `story/`）。
  - `SC002-storyboard-B-original.md`：原版 `renpy-storyboard` 分镜。
  - `SC002-storyboard-C.md` / `SC002-storyboard-C.yaml`：MyGal 适配版分镜与执行数据。
  - `SC002-validation.md`：schema 校验、负例与三份产物一致性记录。
- 新的 DSH 候选请按同样结构放到 `evaluations/dsh/<scene_id>/`，使用稳定 line_id，并在报告里写明输入与技能版本。

## 边界

- 候选不进入 `story/approved/`，不写正式剧情追踪；作者确认后才归档。
- 分镜只使用已登记素材与 `storyboard/schema/capabilities.yaml` 中的能力；缺素材时提交 `storyboard/asset_requests/`。
- 不预填 `evaluations/blind_scores.csv`；正式评分由作者/评审在 S1 完成。
- 证据文件在 `docs/macos/deepseek/evidence/`，验收报告为 `docs/macos/deepseek/S0_content_acceptance.md`。
