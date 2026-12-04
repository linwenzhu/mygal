# 分镜 YAML

每个文件包含 scene_id、route_id、source_script 和 shots。每镜为 shot_id、segment、emotional_intent 和依执行顺序列出的 events。字段和素材类型见 capabilities.yaml。transition、position 与 animation 只取注册值，秒数是 0–10 的数字。

segment 指向源稿的一个场景段。最后一个事件可为 choice 或 jump。choice 的选项文本、顺序、目标和 ID 由源稿 line_id 唯一确定。无跳转的源稿结尾对应 Ren’Py return。逐段覆盖同一份源稿的所有对白、旁白和选择项。资产需求可声明缺少的替换素材，进游戏前演出必须引用有文件的资产 ID。
