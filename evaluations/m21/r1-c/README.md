# R1-C 最小导演语义修订（独立数据，不动核心工具）

基准：M20 C 组 SC001 固定 `scene.yaml`（feature/m20-dsh-storyboard 7eb7eb5）。
修订：只做使 R1 硬门槛可安全表达的确定性修改，不重写导演意图；由 `feature/m20-r1` 的 `repair_scene_v2.py` 生成。

- 每个 segment 首镜显式建立双人状态（A left neutral / B right neutral），不依赖跨段隐式继承。
- 镜头级/绝对动画（slow_zoom、move_center、close_up、step_back、无 character_id 的 animation）降级为静态并记录，不改变站位。
- expression 只对已可见角色生效且不改变 slot/scale；重复 show 合并。
- 背景事件前置；scene 后由显式状态恢复角色。
- 双 center 冲突消解为默认站位；共同 end 段首显式统一状态，两支路一致。

未完成：编译器级终态复位、运行时 branch/rollback 状态断言、逐句全帧；本文件仅为独立数据修订，供 Codex 核心工具接手后复用/对照。
