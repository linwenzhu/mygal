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

替换已收录的立绘或背景时，清单中的 `dimensions` 必须与占位条目一致（立绘 500×760、背景 1920×1080），`type` 与 `character_id` 不得改变。`anchor` 可省略，默认语义为 `bottom_center`；一旦声明就必须与占位条目一致。`test_only: true` 的测试素材导入后仍保留该标记，作者批准前不会进入公开发布。

先运行 `uv run python -m tools.import_assets` 做**结构预检**：清单、许可记录、文件存在、SHA256、图像尺寸/透明度、音频时长与路径约束都会校验；尚未取得质量或授权批准的条目会列为 `Pending approval`，预检本身不因此失败，但**不能导入**。

用 `--apply` 导入时，每一项都必须同时具备质量批准（`quality_status` 为 `approved`/`integrated`）和许可批准（`license_status`/许可记录为 `approved`），缺一不可；未审批素材只能停留在结构预检。内部测试允许 `test_only: true`（仅用于内部包，导入仍需双批准）。S0 通过本工具导入的素材一律写入 `test_only: true`：替换既有占位与全新 asset_id 都一样，交接清单遗漏或写成 `false` 都不会改变这一点。正式转正与公开发行另需作者批准，不能由导入命令隐式完成。原始交付文件保留，不覆盖。导入后运行全体验证、`check_dialogue --strict` 与 Ren’Py 测试；公开包还必须通过 `tools.build_entry --channel public` 的门禁入口。
