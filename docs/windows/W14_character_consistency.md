# W14 · QI2 角色一致性与可生产立绘联合验证（Windows DSH 执行报告）

2026-12-05 · 分支 `feature/s0-windows-assets` · 基线读取 `origin/main` W14 任务书（`docs/tasks/w14_character_consistency.md`，main 8316527/1a95959）。非正式生产；固定测试角色 `S0_TEST_B`；不重做 W11/W12/W13。

## 结论总览

| 项 | 状态 | 说明 |
|---|---|---|
| W14-A 固定档案与最小素材包 | **completed** | 全部复用 W13 已有原生成果，未重复生成；4 张（同服装 neutral + smile + angry + 不同姿态 neutral） |
| W14-B 一致性与标准化 | **completed** | 统一 500×760 RGBA、冻结 mask 记录 hash、mask 外 0.0000%、alpha 0、锚点 0；姿态对齐残余 0 / -0.5px |
| W14-C Ren'Py 单场景验收 | **completed** | 独立临时工程，neutral→smile→angry→neutral→pose→neutral；帧 bbox 一致、返回基准逐像素一致；截图本机 |
| 作者审美评分 | pending（不阻塞技术结项） | 作者已指示「先这样，实际开发再细调」 |

## W14-A · 素材包（复用，不重做）

| Asset ID | 来源 | 说明 | 质量 |
|---|---|---|---|
| W14_B_NEUTRAL_500x760 | W13 `B_clothed` natural | VNCCS 原生 Emotions 在穿着完整底图上的中性立绘 | generated |
| W14_B_SMILE_500x760 | W13 `B_clothed` smile | 同底图/同姿态/同服装 | generated |
| W14_B_ANGRY_500x760 | W13 `B_clothed` angry | 同底图/同姿态/同服装（紧张/生气位） | generated |
| W14_B_POSE_HIP_500x760 | W13 QI2 Additional Poses | 单手叉腰；静态姿态参考（非 Pose Studio） | partial |

- 复用前已核验文件存在与 SHA256（见 `handoff/w14-character-consistency/manifest.yaml`）。
- 未重复生成：W13 成果已满足「同服装 neutral + 两表情差分 + 一不同姿态」的最小 4 张要求，符合任务书「若满足测试条件，不重复生成」。
- 未创作正式角色、未替换 W11 原始素材。

## W14-B · 标准化与一致性指标

- 画布：500×760 RGBA，底部/中心锚定；原始输出保留在本机（`work/w14-experiment/export/raw/`）。
- 冻结面部编辑 mask：`handoff/w14-character-consistency/masks/W14_frozen_face_edit_mask_500x760.png`，sha256 `e2bcee42f0d7dc7840b1fd068e6d0314331495999ca13e9f9039610abd74236e`，覆盖率 0.1291。
- 表情组（neutral base 对比 smile / angry）：
  - 冻结 mask 外可见区域 RGB 变化：**0.0000%**（目标 ≤0.1%）
  - alpha 差异：**0**
  - bbox 偏移：**[0,0,0,0]**
  - 底部/水平中心偏移：**0 / 0.0 px**
- 姿态组（对齐后）：
  - 平移 (20, -4)；残余底部偏移 **0 px**、水平中心 **-0.5 px**（目标 ≤2 px）
  - 姿态来源为静态参考图，标 **partial**；与 neutral 的像素差不可比（不同生成管线/取景），不冒充表情指标。
- 换装/换姿一致性：服装、发型、可见轮廓由作者审美审核（客观位置指标不等于身份一致性证明）。未虚构视觉评分。

## W14-C · Ren'Py 单场景实机验收

- 独立临时工程：`work/w14-experiment/renpy/w14_scene`（Ren'Py 8.6.2 SDK 运行，正式游戏未修改）。
- 固定房间背景与站位，序列：neutral → smile → angry → neutral → 不同姿态 → neutral。
- 实机帧分析（`handoff/w14-character-consistency/logs/W14_renpy_frames.json`）：
  - neutral/smile/angry 及两次返回 neutral 的精灵 bbox 均为 `[631,99,975,871]` → **无整身跳动**；
  - 起始 neutral 与表情后/姿态后返回的 neutral **逐像素一致（0 差异像素）**；
  - pose 帧 bbox `[695,86,911,871]`，底部 871 与 horizontal center 803 均与 neutral 对齐；
  - 无头部/脚部裁切（bbox 在 1600×900 画布内）。
- 截图与预览留在本机：
  - 截图：`work/w14-experiment/renpy/w14_scene/screenshots/`（10 张）
  - 对照：`work/w14-experiment/previews/W14_renpy_switch_contact_sheet.png`、`W14_renpy_full_sequence_sheet.png`、`W14_switch.gif`

## 资源与环境

- 本轮**无新增下载**、未升级驱动/CUDA/torch、未改全局设置；未使用 W13 的临时内核回退（导出/指标/Ren'Py 步骤不需要）。
- 使用 GPU：Ren'Py 软件渲染截图；指标计算 CPU。W13 已记录的原生生成耗时：Clothes 195.07s、Additional Poses 186.98s。
- 磁盘：F: 约 48 GiB 空余（W13 QI2 权重保留本地）。

## 证据与产物

- 报告：本文件。
- 脱敏交付：`handoff/w14-character-consistency/`（manifest、metrics CSV/JSON、Ren'Py 帧日志、冻结 mask、alpha 轮廓、可复现脚本、checksums）。
- 本地彩色产物（不入 public Git）：`work/w14-experiment/export/`、`work/w14-experiment/renpy/w14_scene/`、`work/w14-experiment/previews/`。

## 待作者 / 限制

- 美术审美与身份一致性由作者最终判定；作者已指示「先这样，实际开发再细调」，故不阻塞技术结项。
- 姿态组为 partial（静态姿态参考，非 Pose Studio 原生 3D）；表情强度/质感可在实际开发阶段逐张微调。
- 不公开发行、不覆盖 W11/W13、不合并 main、不调用 Codex；仅推送 `feature/s0-windows-assets`。
