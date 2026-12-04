# S0 Windows 素材 · 作者批准记录

批准时间：2026-12-04（Asia/Shanghai），经 DSH 会话向作者确认。
批准方式：作者在会话中选择「批准全部 10 项（质量 + 仅 S0 内部测试使用），按现状导入并构建内部包」。

## 批准对象

来源分支 `feature/s0-windows-assets`，来源 commit `6e76047cb12f4f025e4b7bd656835a6ebc1ffe81`。
原始 pending 清单快照：[evidence/windows-original/](evidence/windows-original/)。

| asset_id | type | sha256 |
| --- | --- | --- |
| SPR_TEST_A_CASUAL_NEUTRAL | sprite | `b7e7fc254c401e32b087d8b7ea151a52243d44b23c0022fc8cb8a52342b6f713` |
| SPR_TEST_A_CASUAL_SMILE | sprite | `02d18ff70236e74a02c91c45cb3238a3a4b32b2fd472f196883673b462e3acc9` |
| SPR_TEST_B_CASUAL_NEUTRAL | sprite | `ad6845cdb8a93934941184ceda80d4c17cd6e8a34ebfb80d909dcbdd24113331` |
| SPR_TEST_B_CASUAL_UNEASY | sprite | `59fec24150232c5f17b219eeb1071b63b4e6dd2ef3309e9dd7bf1453db04816d` |
| SPR_TEST_B_CASUAL_SMILE | sprite | `3fff3f0deaf30b313172927282f7a828ac78df0baac8c9562f00d568b73b6a3f` |
| BG_TEST_ROOM_DAY | background | `8e8ad4cfbaebee99c88798300e11b824be84013aeb319180304d765d0bcf3426` |
| BG_TEST_ROOM_NIGHT | background | `53da360312ceb1752a928672f6ee69e20bf80c17f1000f7f6e45fa493596a0ff` |
| BGM_TEST_DAILY | bgm | `899d148c7fd2ae5274302375bd559cae580ba257278091c464fe11c341853d81` |
| SFX_TEST_TAPE | sfx | `edba7085c57f7fdde3a1163a52398e4961890ece20e1854e0a4d645aa2e809e5` |
| SFX_TEST_RAIN | sfx | `f675c335c56b60baa0b304dc18c89d8f061158100ea6c96ee523131c1a000019` |

## 批准范围

- **质量**：作者接受这 10 项作为 S0 内部测试素材（generated 级技术夹具，不确立正式人物设计或美术风格）。
- **内部测试使用**：作者批准随 S0 内部构建包与开发期试玩使用。
- **公开发行**：**未批准**。公开发行权保持 pending，需将来另行复核；`test_only` 在导入后永远保持 true。
- **已知并在批准时接受**：夜景为日景 img2img 派生、与日景构图不完全一致；立绘表情为同种子 txt2img + 共用 alpha，非冻结身体后的局部重绘。

## 后续处理

- 导入用 `handoff/windows-s0/manifest.yaml` 的质量状态按本批准记为 approved，`test_only` 保持 true。
- 导入用 `handoff/windows-s0/licenses.yaml` 的许可状态按「仅内部测试使用」记为 approved，并写明范围与证据；原始 pending 清单不修改，另行快照保留。
- 导入后运行全部校验、Ren'Py Lint 与 5 项原生测试，再用 internal 构建入口实际构建 Mac/Windows 包；公开构建入口仍必须阻断。

批准记录文件生成时间：2026-12-04T22:50:01+08:00。
