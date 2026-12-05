# W13 · 最小服装/姿态一致性验证（非正式生产）

2026-12-05（Asia/Shanghai）。执行端：Windows DeepSeek Harness。依据最新 [Windows 自主执行规则](../tasks/windows_autonomous_execution.md) 与 [Windows 任务书](../tasks/windows_deepseek.md) 的「下一项：W13 最小服装/姿态一致性验证（非正式生产）」。W11 结果（`0319eb7`）冻结不覆盖；W12 不重复；未合并 main。

## 结论先行（技术口径，作者审视为独立队列）

| 子项 | 状态 | 验收证据 |
|---|---|---|
| 原生 VNCCS Clothes 模块（Illustrious 环境） | **blocked** | 节点图真实执行报错：`VNCCS Clothes Designer requires VNCCS Clothes Core LoRA from Control Center pipe.`；模块源码仅实现 QI2 / Flux-Klein / MiniMax H3 三族；最小模型组合下载 13.27–17.17 GiB，**超出本轮 10 GiB 自主预算**，未下载 |
| 原生 VNCCS Additional Poses 模块（Illustrious 环境） | **blocked** | 节点图真实执行报错：`VNCCS Pose Manager requires VNCCS-Utils Pose Studio`；且下游 pose 生成同样仅支持 QI2/Klein（同预算阻塞） |
| 原生 VNCCS CharacterCreator 替代（Illustrious，已跑通） | **completed（原生但非 Clothes/Poses 模块）** | 用固定角色档案+Illustrious 生成「白衬衫+藏青裙+乐福鞋」日常服装立绘与一张不同姿态立绘，792×1408；服装提示生效；但为整张重绘，身份/体型/构图漂移明显（见指标） |
| 普通 ComfyUI 局部编辑替代：日常服装 | **completed（partial 质量，非原生）** | 固定底图 + 预定义服装区域 mask 局部 inpaint + 固定底图合成；服装区域外 RGB 变化 **0.0000%**、alpha 差异 **0**、bbox/底部锚点偏移 **0**；服装覆盖内衣（解决原生底图衣着不符），但颜色未按提示（生成绿色毛衣+深色裙），局部肢体/发丝有合成痕迹 → 质量待作者判断 |
| 普通 ComfyUI img2img 替代：不同姿态透明立绘 | **completed（非原生）** | 从服装替代结果 img2img（denoise 0.6）+ u2net 重算 alpha；姿态可见变化（手部/身体角度/发丝），bbox 偏移 `[-2,-10,5,0]`、底部锚点 0、水平中心 +1.5 px、alpha 差异 59,731 px；身份/画质部分漂移 |
| Ren'Py 实机单场景展示 | **completed（本地证据）** | 1920×1080 房间背景 + 固定站位角色，服装/姿态两张透明立绘同场景显示，中文对白正常；本地截图 4 张（不入库，路径见 §5） |
| M20 Windows 匿名试玩构建 | **blocked（依赖未就绪）** | origin/main 仅有 M20 任务书/审阅文档，**缺转换/构建脚本**（`evaluations/m20/tools/` 不存在）；按任务「脚本仍缺则记为依赖未就绪、继续 W13、不重建分镜设计」处理 |

**判定：W13 技术验证完成（原生模块受预算阻塞、替代路线完成；质量与公开许可待作者审核）。** 未自行批准美术质量，未上传未批准全身彩图到 public Git。

## 1. 原生 Clothes / Additional Poses 尝试（真实执行，保留原始错误）

- 环境复用 W11 已装：ComfyUI 0.47.0、VNCCS 3.4.4、Illustrious-XL-v0.1、Impact Pack 9.4/Subpack 1.3.6/ultralytics 8.4.226。
- 实际节点图（`handoff/w13-costume-pose/workflows/`）：
  - `W13_native_clothes_illustrious.api.json`：CheckpointLoader→VNCCS_Pipe→ClothesDesigner→VNCCS_ClothesGenerator；
  - `W13_native_additional_poses_illustrious.api.json`：CheckpointLoader→VNCCS_Pipe→VNCCS_AdditionalPoses→VNCCS_PoseManager→VNCCS_AdditionalPosesGenerator。
- 原始错误（完整 history/traceback 在 `logs/`）：
  1. Clothes：`ValueError: VNCCS Clothes Designer requires VNCCS Clothes Core LoRA from Control Center pipe.`（节点 ClothesDesigner，1.05 s）；
  2. Additional Poses：`RuntimeError: VNCCS Pose Manager requires VNCCS-Utils Pose Studio. Install or enable VNCCS-Utils.`（节点 VNCCS_PoseManager，1.02 s）。
- 代码核对（`clothes_designer.py` / `character_generator.py`）：Clothes Designer 只接受 `qi2`、`klein9b`、`minimaxh3` 三种模型族，且非 QI2 必须带 Clothes Core LoRA；Additional Poses 的 `_encoder_call` 同样只支持 QI2/Klein。**Illustrious pipe 无法走通这两个原生模块**，这不是缺少几个轻量节点即可修复的问题。
- 所需最小免费模型下载（HF 实测）：
  - QI2 最小组合：`qwen_image_2.1_int8_convrot` 6.76 GiB + `qwen3vl_8b_w4a8` 5.88 GiB + VAE 0.63 GiB ≈ **13.27 GiB**（另需模型中心 Clothes Core QI2 LoRA）；
  - Flux-Klein 最小组合：`flux-2-klein-9b-fp8` 8.79 GiB + `qwen_3_8b_fp8mixed` 8.07 GiB + VAE 0.31 GiB ≈ **17.17 GiB**（另需 Clothes Core Klein LoRA）；
  - 均**超过本轮 10 GiB/任务累计预算**，且磁盘预检后仅需保留 20 GiB（当前 F: 空余 68.3 GiB）。按规则「超预算先选现有或轻量替代并继续其它任务」，未下载，改用 §2/§3 替代。

## 2. 原生替代：VNCCS CharacterCreator（Illustrious，已完成）

服装/姿态模块不可用，但 VNCCS CharacterCreator 原生支持 Illustrious（W11 已证）。用同一角色档案、同 seed 12042026、同采样设置（26 steps、CFG 5.5、euler_ancestral/normal、target 614）生成两张 792×1408：

| 运行 | 提示/结果 | 耗时 |
|---|---|---|
| `W13_native_creator_clothed` | 白色长袖衬衫+藏青百褶裙+棕色乐福鞋 + 避免内衣/裸露负向词；**服装提示生效** | 35.72 s |
| `W13_native_creator_posed` | 同服装 + 左手叉腰、身体微转、一腿前伸；**姿态明显改变** | 29.68 s |

- 指标（对原生底图，u2net 轮廓对比）：clothed bbox 偏移 `[+8,+9,+2,-43]`、底部锚点 **-43 px**；posed bbox 偏移 `[-71,-65,+42,0]`、水平中心 -14.5 px；alpha 差异 194,379 / 227,280 px。
- 结论：**原生能产出正确日常服装与不同姿态，但整张重绘导致身份/体型/构图/锚点漂移，不能作为「同一底图上的服装/姿态编辑」通过**；只能作为原生可行性替代参考。
- 原始请求体与日志：`workflows/W13_native_creator_*.request.json`、`logs/W13_native_creator_summary.json`。

## 3. 普通 ComfyUI 局部编辑替代（非原生）

### 3.1 日常服装（局部 inpaint + 固定底图合成）

- 底图：W11 原生 792×1408 透明底图（S0_TEST_B），固定不变；预定义服装 mask = 下巴以下身体区域 `(140,470)-(700,1408)`、羽化 σ26（生成前定义，未事后扩大）。
- 方法：底图合成到中性浅灰板 → 蒙版 `VAEEncodeForInpaint`（denoise 1.0）→ 固定底图按预定义羽化 mask 合成 → 保留底图 alpha。工作流 `workflows/W13_clothes_r2.api.json`。
- 结果：**服装外可见像素 RGB 变化 0.0000%、alpha 差异 0、bbox/底部锚点偏移 0**；mask 覆盖率 62.14%，mask 内变化 99.43%。服装覆盖了原底图的内衣（解决「原生底图衣着与预设不符」），生成绿色毛衣+深色百褶裙的日常装。
- 质量限制：颜色未按提示（期望白衬衫/藏青裙），局部肢体/发丝/衣褶有合成痕迹，领口与手臂边缘较粗糙。轮次记录：r1（全身体 inpaint，颜色/结构更差）、**r2（采用）**、r3（crop 采样失败，生成缩小人物，未采用）；每轮均保留记录，最多 2 轮规则内以 r2 收束。
- 耗时 30.41 s、GPU 整卡峰值 5,564 MiB、RAM 14,435 MiB。

### 3.2 不同姿态透明立绘（img2img 替代）

- 从服装替代结果出发，普通 ComfyUI img2img（denoise 0.6，26 steps/CFG 5.5）提示「左手叉腰、身体微转、一腿前伸」；轮廓改变后用现有 `u2net.onnx` 重算 alpha（不再沿用固定底图 alpha）。工作流 `workflows/W13_pose_img2img06.api.json`。
- 结果：姿态可见变化（手部出现、身体角度与发丝改变），输出 792×1408 RGBA → 500×760 bottom-center；bbox 偏移 `[-2,-10,5,0]`、底部锚点 **0**、水平中心 **+1.5 px**、alpha 差异 **59,731 px**、全图绝大部分像素变化（整张重绘式 img2img）。
- 质量限制：身份/脸型/画风有漂移，发丝与背景边缘有 img2img 痕迹；**非原生、非严格姿态编辑**。
- 耗时 31.22 s、GPU 5,403 MiB、RAM 14,123 MiB。

## 4. 实机单场景展示（本地证据）

- 独立临时 Ren'Py 8.6.2 工程（复制示例工程 + simhei 中文字体，**不改正式游戏**）：1920×1080 房间背景（`handoff/windows-s0/backgrounds/room-day.webp`）+ 500×760 透明立绘固定 bottom-center 站位（zoom 0.90）。
- 依次显示服装替代立绘与姿态替代立绘，各附中文对白；截图 4 张，透明区域正常、文字换行正常、站位不跳动。
- **本地截图（未入库，未批准素材不上 public Git）**：`F:\MyGal-AI\work\w13-experiment\previews\w13_01_clothed_scene.png`、`w13_02_clothed_dialogue.png`、`w13_03_posed_scene.png`、`w13_04_posed_dialogue.png`；RenPy 运行日志 `work/w13-experiment/logs/renpy_w13.log`。

## 5. 资源、下载与复现

- 本轮新增下载：**0 GiB**（10 GiB 预算内未使用；原生模块所需 13.27–17.17 GiB 模型因超预算未下载）；磁盘 F: 空余 68.3 GiB，满足 20 GiB 保留要求。
- GPU/RAM：三张替代/原生生成 21.5–35.7 s/张，GPU 整卡峰值 5,403–5,564 MiB，RAM 14.1–14.4 GiB；ComfyUI 模型常驻后的热跑。
- 复现脚本：`work/w13-experiment/scripts/`（`w13_native_attempts.py`、`w13_native_creator.py`、`w13_fallback_clothes.py`、`w13_fallback_r2.py`、`w13_fallback_r3.py`、`w13_finalize.py`），命令与输入记录在 `handoff/w13-costume-pose/README.md`。
- 环境：ComfyUI 0.47.0 / VNCCS 3.4.4 @425ecd9 / Impact Pack 9.4 @7185cc8 / Subpack 1.3.6 @b4bf952 / ultralytics 8.4.226 / torch 2.14.1+cu126（未替换）/ Ren'Py 8.6.2 SDK。

## 6. 已知限制与风险

1. 原生 Clothes/Additional Poses **未通过**：受模型族限制 + 免费下载预算（13.27–17.17 GiB > 10 GiB）阻塞；如需真正原生模块通过，需作者批准超出本轮预算的下载（QI2 最小组合约 13.3 GiB + Clothes Core LoRA，或 Klein 约 17.2 GiB），并补装 VNCCS-Utils（Pose Studio）。这是唯一需要作者决定的资源问题；不阻塞 W13 其余结论。
2. 替代服装颜色未按提示、局部合成痕迹明显；替代姿态为 img2img 整图编辑，身份/画质漂移。二者只证明「技术可行」，不代表质量通过。
3. 原生 CharacterCreator 替代是整张重绘，身份/体型/构图/锚点漂移（底部锚点 -43 px 等），不可当作「换装/换姿」成果。
4. 全部实验素材仍为 `test_only: true`、`license_status: pending`；作者审美/公开发行审批未完成，不自行批准。
5. M20 Windows 匿名试玩：远端缺转换/构建脚本，按任务记为依赖未就绪，未重建分镜设计、未读取 M19、未揭盲。
6. W11 结果冻结未改动；`handoff/windows-s0/`、W01–W07/W12 未覆盖；未合并 main。

## 7. 交付物

- 本报告：`docs/windows/W13_costume_pose.md`
- 仓库内脱敏证据：`handoff/w13-costume-pose/`（README、workflows、logs、metrics、轮廓图；**不含彩色全身图**，全部文件 SHA256 见 `checksums.sha256`）
- 本地未批准素材（不上传）：`F:\MyGal-AI\work\w13-experiment\raw\`（原生/替代立绘 792×1408 与 500×760）、`previews/`（对照图与 RenPy 截图）、`requests/`
- 分支：`feature/s0-windows-assets` 提交并 push（自有分支，不合并 main）

## 8. 作者批准后的原生升级尝试（网络受限，下载进行中）

作者批准超预算下载后立即执行：

| 动作 | 结果 |
|---|---|
| 安装 VNCCS-Utils（Pose Studio） | **完成**：`AHEKOT/ComfyUI_VNCCS_Utils` @`fffc6ed4be5ee4e221f0cc2bce1dedcc062e0c89`（MIT 0.7.10，76.7 MiB）+ 11 个免费 pip 依赖（torch 未替换）；ComfyUI 重启后 `VNCCS_PoseStudio` 已注册（总节点 1345），Additional Poses 的「缺 Pose Studio」阻塞已消除 |
| QI2 最小模型集下载 | **进行中（网络受限）**：需 ≈16.4 GiB（Turbo INT8 6.76 GiB + Qwen3-VL 8B INT8 8.71 GiB + VAE 0.63 GiB + Clothes/Pose LoRA 各 0.148 GiB）。`hf_hub_download` 两次停在 0 字节（xet 开关无效）；HF 直连 Range 实测 **0.24–1.28 MiB/s**、hf-mirror 0.56 MiB/s（证书过期未用）。已改用**可续传纯 HTTP Range 下载器**（约 0.7 MiB/s，实测稳定增长），detached 后台运行，PID 18320，ETA ≈6.7 h；`.part` 文件仅本地、不入库 |
| 原生 Clothes / Additional Poses 复跑 | **pending（模型未齐，未执行）**：已准备 Control Center QI2 node_state 与两条工作流计划（`handoff/w13-costume-pose/workflows/W13_qi2_pending_control_center_state.json`），模型就绪后可直接跑；下载完成前不无限重试 |
| W13 既有 fallback | **不受影响，保持 completed**（见 §3/§4） |

- 证据：`handoff/w13-costume-pose/logs/W13_qi2_network_measurements.json`、`logs/W13_vnccs_utils_install.json`、`workflows/W13_qi2_pending_control_center_state.json`；本地进度 `F:\MyGal-AI\work\w13-experiment\logs\W13_qi2_http_progress.log`。
- 结论口径：**W13 技术验证仍按 §0（fallback 完成、原生模块网络/预算阻塞）**；原生模块复跑只等模型下载，无新增代码/设计工作。

## 10. 作者批准后的 QI2 原生升级尝试（2026-12-05，headless）

- **模型下载完成**：QI2 五件套共 16,788.6 MiB，逐一校验 size + sha256（与 HF LFS oid 一致），报告 `handoff/w13-costume-pose/logs/W13_qi2_http_report.json`；VNCCS 另自动拉取 SAM-3D-body（Pose Studio 依赖）。权重只留本地，不入 Git。
- **原生尝试与三层发现**：
  1. `comfy_kitchen` 的 flash KV decode 需 cu130，而本机驱动 561.09 只到 CUDA 12.6 → `RuntimeError: CUDA driver version is insufficient for CUDA runtime version`（文本编码器阶段）。本地临时禁 flash KV 后可通过（已回滚）。
  2. QI2 int8 attention（`sage_sdpa_quantize` / `detect_k_anchor`）同属 cu130 扩展，同样驱动不匹配。临时禁用 `_C.abi3.pyd` + `COMFY_KITCHEN_FORCE_INT4_INT8_FALLBACK=1` 可绕过该内核（已恢复）。
  3. 到达 `VNCCS_PoseManager` 时，VNCCS-Utils Pose Studio 要求**浏览器前端实时捕获**：`Pose image frontend sync timed out` → `Pose Studio frontend sync failed: Live capture timed out; old captures cannot be used. Keep the executing workflow open in the browser and hard-reload ComfyUI before retrying`。该模块是前端 3D 姿态工作台，纯 API/headless 无法回传 capture → **架构性阻塞**。
- **环境处理**：三处本地补丁全部回滚（`llama.py`、`pose_studio.py`、`comfy_kitchen/_C.abi3.pyd` 均已恢复），ComfyUI 已停止；QI2 权重保留本地供后续交互式复测。
- **结论**：原生 QI2 **Clothes / Additional Poses = blocked（需交互式浏览器前端）**；W13 既有「原生 CharacterCreator 替代 + 普通局部编辑服装/姿态替代 + RenPy 单场景」结论不变（非 QI2 原生、质量待作者审）。
- **若要完成原生 QI2**：需要交互式会话——打开 ComfyUI 网页、载入 VNCCS 工作流并保持前端连接，再执行；且需驱动支持 CUDA 13（或换 cu126 兼容的 comfy_kitchen 构建，本机 torch 为 cu126，当前 int8 内核不可用）。这两项均超出本轮 headless 自动范围，交作者决定。
- **预算/资源**：本轮新增下载 16.4 GiB（QI2）+ SAM-3D-body 依赖；磁盘 F: 约 50.9 GiB 空余。

## 11. 原生 QI2 模块最终结果（2026-12-05，headless 变体成功）

- **关键突破**：绕过 `VNCCS_PoseManager`/Pose Studio（其 live capture 需浏览器前端），改用「静态姿态参考图 → 原生 ClothesGenerator / AdditionalPosesGenerator」的 headless 变体；同时为规避 cu130 扩展在 cu126 驱动上的内核报错，本次运行临时禁用 `comfy_kitchen` CUDA 扩展并启用 int8 回退（运行后已恢复原状）。
- **原生 QI2 Clothes（completed）**：白衬衫 + 藏青百褶裙 + 棕色乐福鞋，透明 500×760 RGBA；耗时 195.07 s；对中性底图 alpha 差异 77,630 px、底部锚点 -6 px、水平中心 -5 px（整张生成，非局部编辑）。
- **原生 QI2 Additional Poses（partial）**：同服装 + 单手叉腰/身体侧转，透明 500×760 RGBA；耗时 186.98 s；alpha 差异 99,239 px、底部锚点 -19 px、水平中心 -17.5 px。**姿态来源为静态参考图（非 Pose Studio 原生 3D 渲染）**，生成器本身是 VNCCS 原生节点。
- **性质边界**：生成器原生；Clothes 服装提示真实生效；Additional Poses 的「不同姿态」由静态参考引导，姿态渲染本身仍未经 Pose Studio（该模块需交互式浏览器前端，保持 blocked）。
- **环境**：临时补丁全部回滚、扩展已恢复、ComfyUI 已停止；QI2 权重与彩色成品保留本地（不入 Git），公开仓库只含脱敏证据（workflow / 日志 / 指标 / alpha 轮廓）。
- **证据**：`handoff/w13-costume-pose/workflows/W13_qi2_headless_*.api.json`、`logs/W13_qi2_native_*.record.json`、`logs/W13_qi2_native_metrics.json`、`silhouettes/*_alpha_500x760.png`。
