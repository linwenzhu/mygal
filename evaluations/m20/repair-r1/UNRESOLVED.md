# R1 未解决问题（交给 Codex 核心工具链）

1. **slot 几何语义错误（已实测）**：旧 staging 假定 slot x 中心=0.2/0.8*1920；真实 Ren'Py 为 xalign 作用于 (1920-500)，left/right bounds x=284/1136，center x=710，center 与 right 重叠。需要编译器/校验器按真实 transform 语义计算，而不是 slot 字符串比较。
2. **旧渲染器 expression 隐式默认 slot_center**：`render_scene.py` 对无状态角色 expression 会补 `slot_center`；修复版本改为拒绝，但核心编译器应显式要求先 show。
3. **绝对动画**：`slow_zoom`(xalign .5,yalign .5)、`move_center`(xalign .5)、`close_up/step_back`(绝对 zoom 1.12/.88) 会改变几何/底锚；数据层已禁用，但需编译器级 safe 替代/终态复位。
4. **背景 scene 后状态恢复**：旧 renderer 用可见角色状态重显，但 B 组原 YAML 中 reveal 顺序错误（expression 先于 show）需在编译器/校验器拒绝，而非靠修数据。
5. **分支汇合状态**：静态模拟只按两路线文本状态比较，尚未接运行时 branch/rollback/load 状态断言。
6. **逐句真实帧**：仅 A 组 stay 跑出 35 帧；B/C、return 路线、动作前中后采样未完成。
7. **素材自身跳变**：旧 10 素材同 seed 表情替换的身体/锚点差异未量化（Windows 0319eb7 原生 C 路线可作对照，见 M21-D 素材报告）。
8. **匿名入口**：已生成三版本入口但未做两路线+跨进程读档复测，未交作者。
