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

## 8. 作者批准后的原生升级尝试（2026-12-05，网络受限，下载进行中）

作者批准超出本轮 10 GiB 预算的模型下载后，执行端立即推进原生 Clothes/Additional Poses 所需的 QI2 模型族：

| 动作 | 结果 |
|---|---|
| 安装 VNCCS-Utils（Pose Studio 依赖） | **完成**：`AHEKOT/ComfyUI_VNCCS_Utils` @`fffc6ed4be5ee4e221f0cc2bce1dedcc062e0c89`（MIT，0.7.10，76.7 MiB），安装 11 个免费 pip 依赖（未替换 torch）；ComfyUI 重启后 `VNCCS_PoseStudio`/`VNCCS_PositionControl` 已注册（总节点 1345） |
| QI2 模型下载（Turbo INT8 6.76 GiB + Qwen3-VL 8B INT8 8.71 GiB + VAE 0.63 GiB + Clothes/Pose LoRA 各 0.148 GiB，共 ≈16.4 GiB） | **进行中/网络受限**：`hf_hub_download` 两次停在 0 字节（xet 与禁用 xet 均如此）；实测 Hugging Face 直连 Range 仅 **0.24–1.28 MiB/s**、hf-mirror 0.56 MiB/s（证书过期未用）。已改用**可续传纯 HTTP Range 下载器**（约 0.7 MiB/s，实测稳定增长），detached 后台运行，ETA ≈6.7 h；部分文件在 `ComfyUI/models/*.part`，**不入库** |
| 原生 Clothes/Additional Poses 复跑 | **pending**：模型未齐，未执行；已准备 Control Center QI2 node_state 与两条工作流计划（`workflows/W13_qi2_pending_control_center_state.json`），下载完成后可直接跑 |
| W13 既有 fallback 结果 | 不受影响，仍为 completed（见 §3/§4） |

- 网络测量与目标文件清单：`handoff/w13-costume-pose/logs/W13_qi2_network_measurements.json`；VNCCS-Utils 安装证据：`logs/W13_vnccs_utils_install.json`。
- 下载进度本地日志：`F:\MyGal-AI\work\w13-experiment\logs\W13_qi2_http_progress.log`；detached PID 18320。下载完成前不再重复尝试（避免无限重试），技术结论保持「原生模块 blocked-by-network、替代路线完成」。
- 若作者希望本轮内看到原生模块结果，需等待下载完成（约 6–7 h 或更快的网络/离线模型）；否则可接受 W13 现有替代结论。

## QI2 原生升级尝试证据（2026-12-05）
- `logs/W13_qi2_http_report.json`：QI2 五件套下载完成记录（size + sha256，与 HF LFS 一致）。
- `logs/W13_qi2_native_clothes_attempt.json`：原生 QI2 Clothes 真实运行失败记录（最终阻塞：VNCCS-Utils Pose Studio 需浏览器前端 live capture；此前已绕过 flash KV 与 int8 attention 的 CUDA 驱动不匹配）。
- 结论：原生 QI2 Clothes/Additional Poses blocked（headless 无法满足前端捕获）；本地补丁已全部回滚，QI2 权重不入库。

## 原生 QI2 headless 成功记录（2026-12-05）
- `workflows/W13_qi2_headless_clothes.api.json`、`W13_qi2_headless_pose.api.json`：绕过 Pose Studio、静态姿态参考的原生 QI2 图。
- `logs/W13_qi2_native_clothes.record.json`、`W13_qi2_native_additional_pose.record.json`：两次成功运行记录（耗时 195.07 s / 186.98 s）。
- `logs/W13_qi2_native_metrics.json`：对中性底图的 alpha 差异与锚点/中心偏移。
- `silhouettes/W13_qi2_clothes_native_alpha_500x760.png`、`native_qi2_additional_pose_alpha_500x760.png`：脱敏 alpha 轮廓。
- 彩色成品与 QI2 权重只留本地不入库；Clothes=completed，Additional Poses=partial（姿态参考为静态图）。
