# M21 分镜契约

沿用 MyGal 的 scene_id、route_id、source_script、shots 和注册事件。新版加 schema_version: 2。每个 shot_id 稳定且以本场 ID 开头，segment 来自冻结源。按源顺序分段，段内事件顺序就是演出顺序。choice 在段末引用源选项的行 ID，jump 只能用源稿已有的 next；最后一段由引擎返回。

- expression、position、animation 以及含 animation 的事件需 anchor_line_id 和 reason。锚点必须属于当前段。理由简述文本里的触发和人物反应。
- show_character 显式指定角色、素材及 left、center 或 right。expression 只替换已在场角色自己的素材。dialogue 对画外人物加 offstage: true。在场人物留空。画外说话不触发进场。
- position 只处理已在场角色。move_center 仅用于合法中心移动。演出包括真实 alpha 轮廓的安全范围，中心并非双人场景默认值。
- enter_left、enter_right、fade_in 作为进场动画。close_up、step_back、slow_zoom、shake、bounce 是人物级可回到基准的短动作，默认使用静态。fade_out 最终移除角色。缺少字符目标的镜头级效果写为需求。
- 原有 V1 文件可原样进入验证。仅复查旧实验时可以显式开启 --legacy-safe，查阅每条降级诊断。新版创作使用 V2 严格检查。
- 编译通过属于机械检查。素材身体连戏、表情动机、听感、遮挡对白框及实际可读性仍需看图、听声音及逐路线核对。

## 短例

周宁在右边看见标签后神色放松，原句 ID 为 SC001_L008。已在场时可以安排如下动作，随后引用原台词。

~~~yaml
- type: expression
  character_id: CHR_TEST_B
  asset_id: SPR_TEST_B_CASUAL_NEUTRAL
  anchor_line_id: SC001_L008
  reason: 她确认物件归属，戒备放下，仍站在右侧。
- type: dialogue
  line_id: SC001_L008
~~~

反例是在人物隐藏时直接用上面的表情事件叫回角色。检查应报错。应根据源稿决定继续画外发言，或安排明确且有动机的进场。也不可用另一个角色的笑脸，或用 slow_zoom 把两人吸到画面中心。
