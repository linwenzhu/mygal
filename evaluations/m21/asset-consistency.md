# M21-D 素材一致性检查（旧 M20 固定素材 vs Windows 已交素材）

检查对象：M20 固定 10 素材（runtime 8abf492 的 7 个图片 + 音频）与 Windows `0319eb7` / `origin/feature/s0-windows-assets` 的 `handoff/vnccs-s0-experiment/` 素材。哈希与尺寸见 `asset-hashes.csv`；原图未复制入库，仅记录固定路径/哈希。

## 结论（先给行动结论）

1. **旧 M20 表情差分本身存在大幅身体变化**：同角色 neutral→smile / neutral→uneasy 的 diff 覆盖 **195,331–231,700 px**（500×760 = 380,000 px，约 51%–61%），虽 alpha bbox 相同（A: (65,2,470,760)，B: (80,0,419,760)），但大部分身体/服饰像素都变了。这不是 slot/缩放逻辑能修的问题；换表情会真实闪烁/换身体。因此 R1 的几何修复只能解决重叠/位移，不能解决表情外观跳动；M21 视觉验收必须用同一 base 的表情差分，或只使用 neutral 并标记表情视觉复验未就绪。
2. **Windows A_same_seed 与旧 B 角色同源**：`A_natural.png` sha256=`ad6845cdb8a93934`、`A_smile.png`=`3fff3f0deaf30b31`，与旧 M20 `spr_test_b_casual_neutral-ad6845cdb8a93934`、`spr_test_b_casual_smile-3fff3f0deaf30b31` 完全一致；A_same_seed 的 6 表情同为 500×760、bbox (80,0,419,760)，是可直接作为 B 角色表情基准的候选集。
3. **但旧 B 的 uneasy 不在该同源集内**：旧 `spr_test_b_casual_uneasy-59fec24150232c5f` 的哈希不在 A_same_seed 六张中；直接替换会变成另一种“身体/表情来源”。需要同源 uneasy，或由作者明确同意用同源 sad/angry 近似 uneasy（语义不等价，不擅自替换）。
4. **Windows B_vnccs 是不同角色**：full-body 792×1408、face 792×823，与旧 A/B 的 500×760、bbox 均不匹配；不能与旧 sprite 混用，也不应为了凑表情改人物/服装。旧 A（500×760，bbox (65,2,470,760)）在 Windows 现有素材中没有同源完整表情集。
5. **旧 A 与旧 B 的 base 也不同**（bbox 65..470 vs 80..419，尺寸同 500×760），不能互相代替。

## 给 Windows 的精确最小需求（不要求作者手传）

- 对旧 A（bbox 65,2,470,760）：提供 **neutral / smile / uneasy** 三张同 base 差分，500×760 RGBA、底部锚定不变、alpha bbox 均为 (65,2,470,760)、可见身体/服饰/姿势像素差为 0（只允许脸部/眉眼/嘴部区域变化）。
- 对旧 B（bbox 80,0,419,760）：保留 neutral/smile 现有同源图；补 **uneasy** 同 base 差分（若不能补，明确批准“用同源 sad/angry 代替 uneasy”的语义降级，不接受静默替换）。
- 所有差分需附来源/seed/生成参数与 alpha bbox 校验记录；不要混入不同底图或不同角色。
- 若无法及时提供：M21 V2 只能使用 neutral 或同源已有表情，并在报告标记“表情视觉复验未就绪”，不用坏差分冒充通过。

## 与 R1/M21 的关系

- R1 几何/状态修复与素材跳变是两层问题：前者由 Codex 核心工具修，后者由素材差分解决/标记。
- 本报告不使用 Windows 未批准公开素材，不改正式素材清单，不改 S0 素材许可。
