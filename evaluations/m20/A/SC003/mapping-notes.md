# A/SC003 mapping notes

- 原生设计：`final-design.md`；冻结源稿：`../../inputs/SC003.yaml`
- 机械转换：`tools/convert_native_a.py` + 共用 `tools/render_scene.py`；不增加设计。
- 校验：`validate_storyboard` 通过（冻结临时工程，见 `../../evidence/validation.txt`）。
- 规则：覆盖 line_id/台词/说话人/选项取自源稿；段末按源稿 `next` 补 jump，最后一段渲染为 return。A 组由事件序列提取；B 组由上游模板字段机械提取，文字描述无法无损映射的效果不进入 YAML；C 组仅规范化事件编码与 source_script。
- 统计：segment 3、shot 26、event 61、line 覆盖 38/38；expression 1、position 1、animation 4、transition 1、pause 8（4.8s）、music 1、sound 0。

## 未无损映射
- 1 个镜头级 animation（无 character_id）保留在 scene.yaml，共享 renderer 只实现角色级动画/转场，未进入 Ren'Py 实机。
