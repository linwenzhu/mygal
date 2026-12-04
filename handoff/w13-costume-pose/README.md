# W13 · 最小服装/姿态一致性验证（test_only / 许可待核对）

本目录是 W13 的**脱敏**证据集：只包含工作流 JSON、运行记录、数值指标与轮廓图（silhouette），**不包含未批准的彩色全身立绘**。完整彩图与 RenPy 实机截图保留在本地工作区（路径见下），不经 public Git 传播。

结论与完整说明见 `docs/windows/W13_costume_pose.md`。

## 状态

| 子项 | 状态 |
|---|---|
| 原生 VNCCS Clothes 模块（Illustrious 环境） | **blocked**：节点图真实报错 `VNCCS Clothes Designer requires VNCCS Clothes Core LoRA from Control Center pipe`；模块仅支持 QI2/Klein/H3，最小下载 13.27–17.17 GiB > 本轮 10 GiB 预算 |
| 原生 VNCCS Additional Poses 模块（Illustrious 环境） | **blocked**：`VNCCS Pose Manager requires VNCCS-Utils Pose Studio`；下游 pose 生成同样仅 QI2/Klein |
| 原生 VNCCS CharacterCreator 替代（Illustrious，已跑通） | **completed（原生、非目标模块）**：日常服装/不同姿态 792×1408，整张重绘、漂移明显 |
| 普通 ComfyUI 局部服装编辑（固定底图） | **completed（partial 质量，非原生）**：服装区域外 0.0000% 变化、alpha 0、锚点 0；颜色未按提示、局部合成痕迹 |
| 普通 ComfyUI img2img 姿态替代 | **completed（非原生）**：姿态可见变化，bbox [-2,-10,5,0]、底部锚点 0、水平中心 +1.5 px、alpha 差异 59,731 px |
| Ren'Py 单场景实机展示 | **completed（本地截图）** |
| M20 Windows 匿名试玩 | **blocked（远端缺转换/构建脚本，依赖未就绪；未重建分镜设计）** |

## 文件

| 路径 | 内容 |
|---|---|
| `workflows/W13_native_clothes_illustrious.api.json` | 原生 Clothes 模块尝试节点图（真实执行，失败） |
| `workflows/W13_native_additional_poses_illustrious.api.json` | 原生 Additional Poses 模块尝试节点图（真实执行，失败） |
| `workflows/W13_native_creator_clothed.request.json`、`..._posed.request.json` | 原生 CharacterCreator 替代请求体（服装/姿态） |
| `workflows/W13_clothes_r2.api.json` | 普通 ComfyUI 局部服装编辑工作流（采用） |
| `workflows/W13_pose_img2img06.api.json` | 普通 ComfyUI img2img 姿态替代工作流（采用） |
| `logs/W13_native_*.record.json`、`..._modules_summary.json` | 原生模块原始错误/history 摘要（含完整 traceback） |
| `logs/W13_clothes_r2.*`、`W13_pose_img2img06.*` | 替代路线运行记录（耗时/GPU/RAM/seed/prompt） |
| `logs/W13_native_creator_summary.json` | 原生 CharacterCreator 两次出图日志 |
| `metrics/W13_metrics.csv`、`.json` | 4 条路线的 mask/alpha/bbox/锚点/轮廓指标 |
| `silhouettes/` | 底图/服装/姿态/原生替代的 alpha 轮廓图（脱敏；无颜色与五官细节） |

`checksums.sha256` 记录本目录全部文件哈希（LF 字节；根 `.gitattributes` 对本目录 `-text`）。

## 指标摘要（各自基准，详见 metrics/W13_metrics.csv）

- 服装替代（792×1408，vs 固定底图）：bbox `[108,76,685,1407]`、偏移 `[0,0,0,0]`、底部锚点 0、**alpha 差异 0**、mask 覆盖率 62.14%、**mask 外变化 0.0000%**、mask 内变化 99.43%。
- 姿态替代（792×1408，vs 服装替代）：bbox `[106,66,690,1407]`、偏移 `[-2,-10,5,0]`、底部锚点 0、水平中心 +1.5 px、alpha 差异 59,731 px。
- 原生 CharacterCreator clothed：bbox `[116,85,687,1364]`、底部锚点 **-43 px**；posed：bbox `[37,11,727,1407]`、偏移 `[-71,-65,+42,0]`、水平中心 **-14.5 px**（整张重绘漂移）。

## 本地未批准素材（不入库）

- `F:\MyGal-AI\work\w13-experiment\raw\W13_clothes_r2_792x1408_rgba.png`、`..._500x760.png`
- `F:\MyGal-AI\work\w13-experiment\raw\W13_pose_img2img06_792x1408_rgba.png`、`..._500x760.png`
- `F:\MyGal-AI\work\w13-experiment\raw\W13_native_creator_clothed.png`、`W13_native_creator_posed.png`
- `F:\MyGal-AI\work\w13-experiment\previews\W13_native_creator_three_way.png`、`w13_01_clothed_scene.png` … `w13_04_posed_dialogue.png`（RenPy 实机）
- 复现脚本：`F:\MyGal-AI\work\w13-experiment\scripts\`；请求体：`work/w13-experiment/requests/`

## 复现命令（摘要）

```powershell
# 原生模块尝试（Illustrious，预期失败，保留原始错误）
python work\w13-experiment\scripts\w13_native_attempts.py
# 原生 CharacterCreator 替代（服装/姿态）
python work\w13-experiment\scripts\w13_native_creator.py
# 普通 ComfyUI 替代：服装局部 inpaint（采用 r2）+ img2img 姿态
python work\w13-experiment\scripts\w13_fallback_r2.py
# 指标/轮廓图
python work\w13-experiment\scripts\w13_finalize.py
```

原生模块若要在本机真正跑通：需下载 QI2 最小组合（约 13.27 GiB）或 Klein（约 17.17 GiB）+ 对应 Clothes Core LoRA，并安装 VNCCS-Utils（Pose Studio），均超出本轮 10 GiB 免费下载预算，需作者决定。

## 许可与边界

- 全部条目 `test_only: true`、`quality_status: partial/generated`、`license_status: pending`；作者审美与公开发行审批未完成，不自行批准。
- VNCCS 素材仍受 VNCCS/模型许可约束；未上传未批准彩色全身图；未覆盖 `handoff/windows-s0/`、W11 实验目录、W01–W07/W12；未合并 main。
