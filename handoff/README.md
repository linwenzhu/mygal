# Windows 素材交付

将清单和文件放入 `handoff/windows-s0/`。两本清单分别使用 **assets** 和 **licenses** 数组，按 asset_id 关联。正式交付使用 Windows 分支。

```yaml
assets:
  - asset_id: SPR_TEST_A_CASUAL_NEUTRAL
    type: sprite
    relative_path: characters/lin-neutral.png
    dimensions: [500, 760]
    source: 制作方式或参考来源
    model_version: 模型版本或 manual
    character_id: CHR_TEST_A
    quality_status: approved
    license_status: approved
    sha256: 替换为实际的64位摘要
```

```yaml
licenses:
  - asset_id: SPR_TEST_A_CASUAL_NEUTRAL
    status: approved
    terms: 写明游戏发行授权范围
    evidence: 授权证据链接或工作区相对路径
```

背景和 CG 用 1920×1080。立绘要求透明 PNG 或 WebP，同角色保持画布、底部锚点和比例。音频用 WAV 或 Opus 等，填写以秒为单位的 duration。工作流和预览随包另存。

先运行 `uv run python -m tools.import_assets` 预检。用 `--apply` 将通过质量和授权的条目复制到游戏目录并更新索引。待审条目只能在授权允许的内部测试路径单独处理。原始交付文件保留。导入后运行全体验证和 Ren’Py 测试。
