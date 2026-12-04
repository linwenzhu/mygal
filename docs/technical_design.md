# 技术设计

Ren’Py 8.6.2 只运行随包提交的脚本和素材。Python 3.12、uv、Codex 和生成软件用于制作端。游戏的 `default` 保存分支变量，角色图片和音乐通过 Ren’Py 原生声明、回滚和存档机制管理。

## 剧本流程

1. 作者填写 `story/templates/`，确认人物、视角、路线当下状态和必经事件。
2. 用 Oh Story 或 `$mygal-avg` 根据细纲起草。状态由 draft 进入 reviewing。用 `$story-review` 的 solo 模式和 `$story-deslop` 诊断。发现实质问题进入 revision_required，默认最多两轮自动修改。
3. 作者确认后才归档到 `story/approved/`，状态为 approved。确认前，夹具放在 `story/fixtures/`，技术冻结用 use=internal_test。
4. 使用 Oh Story 现有世界、人设、大纲和 `追踪/_tracking-state.json` 机制。每个路线在单独的 Oh Story 工作空间维护作者真相、人物知识及读者已知状态，公共事实通过锁定的入口快照共享。作者批准的事件才写回追踪。项目模板用于提供输入。
5. 供游戏使用的规范稿按 segment 保存对白、旁白和选项，每条持有固定 ID。分镜可安排声画，内容修订回到规范稿。

## 分镜及游戏

调用原版 `$renpy-storyboard` 获取完整镜头设计，再用 `$mygal-storyboard` 同步 Markdown、YAML 和需求单。各轨道允许的能力以 YAML 注册表为准。S0 按分镜写出 Ren’Py，再逐句比对引擎文本和源稿。场景入口和每个选择的跳转显式声明。

## Windows 导入

先用 manifest 和 licenses 核验交付文件、格式、尺寸/时长、摘要、质量和授权。实际生产文件使用稳定素材 ID。S0 使用同类型的占位图和音频验证演出。正式模式要求质量和授权都已确认。排他导入锁防止两个进程同时覆盖索引。工作流、预览和原始生成副本保留在 Windows 交付目录。
