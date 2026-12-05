# W15 · GAL 音乐生成、循环与 Ren'Py 实机试听（Windows DSH 执行报告）

2026-12-05 · 分支 `feature/s0-windows-assets` · 基线读取 `origin/main` W15 任务书（`docs/tasks/w15_music_generation.md`，main 6722d8e）。非正式配乐定稿；只生成六首原创纯器乐测试曲并做循环/实机试听，不改生产游戏、不插入 SC001/M24 素材。

## 结论总览

| 项 | 状态 | 说明 |
|---|---|---|
| A 冻结风格 + 六首测试曲 | **completed** | 六首各一次首次有效生成，无降级、无重试；60/60/60/60/90/90s 全部达成 |
| B 后处理/循环/客观验证 | **completed** | 五首循环母带 + 高潮自然结束；3 轮解码、接缝、LUFS/true peak、ffprobe 全部记录 |
| C Ren'Py 实机试听 | **completed（技术）/ pending_author_review（听感）** | 独立工程真实播放/暂停/停止/切歌/重播/音效共存/自然结束均验证；无音频捕获，听感留作者 |
| 作者试听与评分 | pending（不阻塞技术结项） | 每首只需 0–100 总分 + 可选备注 |

## A · 固定音乐档案与六首曲目

统一风格档案 `W15_GAL_CHAMBER_V1`：温暖室内乐（soft felt piano + acoustic guitar + small warm strings），近距离房间空间，低存在感混音；情绪靠速度/调性/和声/配器强度区分，不混入人声、歌词、雨声/机械音等音效。

| ID | 功能 | 目标 | 实际原始 | 循环母带 | BPM/调 | Seed |
|---|---|---|---|---|---|---|
| W15_BGM_DAILY | 日常轻松 | 60s | 60.0s | 57.90s | 76 / C Major | 1500601 |
| W15_BGM_ROMANCE | 浪漫暧昧 | 60s | 60.0s | 58.09s | 70 / F Major | 1500602 |
| W15_BGM_SAD | 悲伤抒情 | 60s | 60.0s | 57.97s | 66 / A Minor | 1500603 |
| W15_BGM_TENSION | 紧张悬疑 | 60s | 60.0s | 53.21s | 84 / D Minor | 1500604 |
| W15_BGM_CLIMAX | 情感高潮 | 90s | 90.0s | 90.0s（自然结束） | 72 / D Major | 1500605 |
| W15_BGM_TITLE | 主菜单主题 | 90s | 90.0s | 86.77s | 80 / G Major | 1500606 |

- 模型：`ACE-Music/Ace-Step1.5` rev `19671f406d603126926c1b7e2adc169acbcade22`；`ace_step 1.5.0`；torch 2.7.1+cu128；int8 weight-only；CPU/DiT offload；bf16；SDPA；不 compile；不初始化语言模型。
- 一次进程内初始化模型后串行生成六首（模型加载 **15.955s**，OS 缓存热加载；历史首载 1108s 仅作参考），单首生成 **11.06–19.42s**；90s 两首无需降级。
- 资源峰值（torch）：allocated **3201–3418 MiB**、reserved **3316–3580 MiB**；无 OOM、无重试、无并行抢 GPU。
- 原始 WAV：48kHz stereo PCM，精确 60/90s，finite，无削波。

## B · 后处理与客观验证

- 循环方法：固定共同方法 **0.75s 等功率交叉淡化**；循环前裁剪模型尾部近静音 fade-out（DAILY 1.35s / ROMANCE 1.16s / SAD 1.28s / TENSION 6.04s / TITLE 2.48s），避免循环空洞；高潮保留原始完整起落（不裁剪、不循环）。
- 响度：六首统一对齐到 **-20.0 LUFS**；true peak **-2.8 ～ -5.5 dBFS**（满足 ≥2dB headroom）。
- 编码：Opus（Ogg container）48kHz stereo 128kbps；ffprobe 解码时长与母带一致。
- 循环验证：每首解码 **3 轮**，长度 = 3×单轮；循环接缝样本跃变 **0.0003–0.0021**；循环母带内最长近静音 **≤0.074s**；无 NaN/Inf。
- **CLIMAX 自然结束行为**：Ren'Py 实机播放 92s 后 `get_playing = null`（自然结束，不循环）。
- 指标文件：`handoff/w15-music/metrics/W15_audio_metrics.csv`、`W15_audio_finalize.json`。

## C · Ren'Py 实机试听（独立临时工程）

- 工程：`work/w15-music/renpy/w15_audition`（Ren'Py 8.6.2，独立临时工程，正式游戏未改动）。交互菜单：六首 + 旧 S0 日常 45s 对照；播放/暂停/继续/停止/重播/淡出淡入切歌/雨声开关/退出。
- 实机自动测试（`logs/W15_renpy_autotest_log.jsonl`，29 条状态事件）：
  - 六首均真实进入 music 声道播放（`renpy.music.get_playing` 返回对应 opus）；
  - 暂停/继续、停止、重播、淡出淡入切歌均被引擎实际执行；
  - 雨声音效在 `sound` 声道与 BGM **同时播放**（BGM 不被覆盖）；
  - 8 张实机截图留存本机。
- **高潮自然结束**：`logs/W15_renpy_endtest_log.jsonl` 记录播放后 92s `get_playing=null`。
- **未验证（如实标注）**：本机无音频捕获，未做真实听感判断 → 标 `pending_author_review`；单场景试听菜单**未**测试存读档/rollback 的音乐持久化 → 记为缺项，不以状态日志代替主观验证。

## 环境与资源

- 无新增模型下载、无驱动/CUDA/torch 变更、无付费/第三方音乐服务；ACE-Step 1.5 DiT-only 环境沿用既有 `ace-env`（torch 2.7.1+cu128）。
- 磁盘：F: 约 48 GiB 空余（W15 本地产物约 0.32 GiB）；完整产物在本机受限目录 `F:\MyGal-AI\work\w15-music`（raw / final/audio / loop_masters / renpy / previews）。
- 未捕获失败、无重试、无降级；TENSION 尾部 6.04s 静音为生成 fade-out，用固定后处理裁剪，已如实记录。

## 交付与本地试听入口

- 报告：本文件。
- 脱敏交付：`handoff/w15-music/`（README、manifest、design/prompts/seeds、metrics CSV/JSON、sanitized 生成与实机日志、可复现脚本、checksums）。
- 作者试听入口（本机）：
  1. 六个音频：`F:\MyGal-AI\work\w15-music\final\audio\W15_BGM_*.opus`
  2. Ren'Py 工程：双击/命令行运行 `F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\lib\py3-windows-x86_64\python.exe F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\renpy.py F:\MyGal-AI\work\w15-music\renpy\w15_audition`（进入试听菜单）。
  3. 预览拼版：`F:\MyGal-AI\work\w15-music\previews\W15_renpy_audition_contact_sheet.png`
- 每首作者只需一个 0–100 总分 + 可选备注（是否适合 GAL 剧情、循环是否突兀、是否抢对白、统一风格是否成立）。

## 边界与待办

- 音频、循环母带、试听工程与实机截图**未上传 public Git**；仓库只放脱敏清单、脚本与技术证据。
- 审美、风格一致性、正式发行授权由作者决定；本报告不宣布音乐合格。
- 不修改生产游戏、SC001 固定素材或 M24 对照；不合并 main；只推送 `feature/s0-windows-assets`。
- 后续若需继续，可基于同一设计档案逐首加强（作者指定哪首/哪个方向），或补存读档/rollback 音乐状态专项场景。
