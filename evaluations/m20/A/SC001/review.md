# SC001《闭馆前》native 分镜 · 独立结构/语义审查

> 只审不改。核对基准：冻结源稿 `SC001.yaml`、`shared-context.md` 公共事实、`characters.yaml`、`writing_style.md`、storyboard schema README／capabilities、assets manifest／assets.md。细纲不在本轮允许读取范围内，事实校验以冻结源稿与共享公共事实为准。

## 一、覆盖统计

- **segment**：4（sc001_intro / sc001_stay / sc001_return / sc001_end；行数 16 / 11 / 12 / 8）
- **line_id**：47（SC001_L001–SC001_L047；对白 27、旁白 19、choice 1）
- **镜头**：25（intro 9 / stay 5 / return 6 / end 5）
- **事件**：95（dialogue 27、narration 19、pause 13 共 9.8s、expression 15、animation 7、sound 4、background 2、show_character 2、jump 2、music 1、stop_music 1、transition 1、choice 1）；单次游玩路径事件数 72（stay）／71（return）。

逐项核对通过项：

- 47 个 line_id 各出现一次，顺序与源稿一致；4 个分镜段落与其中 line_id 所属源段一一对应，无跨段误挂。
- 46 条台词／旁白引用文本与源稿逐字一致（含标点）；27 条对白说话人全部与源稿 character_id 一致，旁白无说话人。
- 选项 2 条的 option_id、文字、顺序、target 与源稿完全一致；分支互斥（choice 后只进入其一），两段均 `jump sc001_end` 汇合，sc001_end 无 next 对应 return。
- 共同段文本全部来自源稿，未出现「是否听过录音」「是否补写标签」等支路事实；共享事实（磁带已归还、窗外天黑、周宁同意下次再见）未被改动。
- 素材 10/10 均为 manifest 已登记，类型与 character_id 匹配；只使用注册事件／转场／动画／站位，无新增素材或能力；6 类缺口只列为需求且未进入演出。
- 演出克制：25 镜承载 47 行，无逐句机械切镜；13 次 pause 与 7 个动画均为静场与关系推进服务，无特效堆叠。

## 二、必须改（1 条）

### M1 镜 21「镜首状态」的 B 表情与 sc001_return 支路不符

- **位置**：镜 21 镜首状态（L263）；关联镜 20 事件 1 `expression CHR_TEST_B SPR_TEST_B_CASUAL_NEUTRAL`（L252）、§一.9。
- **问题**：镜 21 写「A＝left／SMILE；B＝right／SMILE（分支残留表情）」。但 return 支路在镜 20 事件 1 已把 B 归为 NEUTRAL，进入镜 21 时 B＝NEUTRAL；SMILE 残留只存在于 stay 支路。sc001_end 自称「两条支路共用、镜头完全相同」，其段首前置状态却按单支路书写，与自身事件序列矛盾（属事实性描述错误）。
- **改法**：改为「A＝left／SMILE；B＝right／SMILE（stay 支路）／NEUTRAL（return 支路），本镜起手即归一」；并在 §一.9 注明「两段共用事件序列，首帧残留表情依支路不同，由镜 21 前两个 expression 事件即时归一」。event 序列无需改动（可见播放结果不变）。

## 三、建议改（3 条）

### S1 镜 12 未记录跨镜 slow_zoom 残留，记法与镜 17 不一致

- **位置**：镜 11 事件 2 `animation CHR_TEST_B slow_zoom`（L148）、镜 12 镜首状态（L157）与事件 5 `animation CHR_TEST_B step_back`（L163）；对照镜 17 镜首状态「B＝right／UNEASY（近景）」（L217）。
- **问题**：镜 11 对 B 施加 slow_zoom，剪辑进入镜 12 时 B 应仍处于推近状态，但镜 12 镜首状态只写 right／NEUTRAL，未记录该状态；同文档已在镜 17 用「（近景）」记录 close_up 残留，两处记法不一致，机械实现无法判断镜 12 的起始构图与 step_back 的回退基准。
- **改法**：镜 12 镜首状态补「B 承接镜 11 的 slow_zoom，本镜末事件 step_back 归位」；或把 slow_zoom 移到镜 12 开头触发，使每镜动画状态自含。

### S2 镜 21 对 A 的 step_back 无可回退状态，且可能与固定站位冲突

- **位置**：镜 21 事件 3 `animation CHR_TEST_A step_back`（L267）；对照镜 6（close_up＋step_back 同镜归位）、§一.2。
- **问题**：A 在 intro 与两条支路均无 close_up／slow_zoom 残留，镜 21 再对 A 施加 step_back 没有可回退状态，属无动机事件；若实现为位移／拉远动作，还与「全场景不换位、不出现 position 事件」冲突。
- **改法**：删除该事件，把「换景前归位」留在备注层；如确要防跨镜残留，应在统一约定中声明 step_back 为幂等归位（不产生额外位移）。

### S3 背景／转场图层语义与首尾「黑场」未约定到可机械实施

- **位置**：镜 01 镜首状态「段首黑场」（L33）与事件 1 `background BG_TEST_ROOM_DAY transition=fade`（L35）；镜 21 事件 4 `background BG_TEST_ROOM_NIGHT transition=fade`（L268）；镜 25 事件 4 `transition fade`（L311）与说明「收尾黑场由 transition fade 覆盖」（L313）。
- **问题**：文档未约定 `background` 事件是否清空立绘——若按 Ren'Py `scene` 语义实现，镜 21 换景会清掉双立绘，镜 22–25 将无人；同时既无黑底素材、也未使用 hide_character，「段首黑场」「收尾黑场」没有已登记事件保证；单条 `transition fade` 若映射为 `with fade`，只做当前画面淡出淡入，不能保证黑场持续。
- **改法**：在 §一.3／§一.6 补两条约定——① `background` 仅替换背景层、保留立绘；② 场景首帧由主流程黑底淡入、末镜 fade 完成后直接 return（不承诺持续黑场）。使三处依赖都有明确依据。

## 四、可以不改（4 条）

### O1 未逐镜标注 schema 的 shot_id／segment／emotional_intent

- **位置**：全篇镜头表。
- **说明**：schema README 要求每镜含 shot_id、segment、emotional_intent；本稿以「镜 01」编号与小节标题替代前两者，情绪意图由表情／pause／动画隐含。A 组属自由叙事分镜，不阻塞实施；仅当后续要机械转 storyboard YAML 时需补 emotional_intent 与显式 shot_id。

### O2 animation 事件无时长参数

- **位置**：镜 6/11/12/16/17/21 的 animation 事件。
- **说明**：capabilities 的 animation 只登记动画名、无时长字段，属能力层限制，非本设计缺陷；建议在统一约定中给 close_up／slow_zoom／step_back 统一时长与缓动。

### O3 镜 11 slow_zoom 作用对象为 B，而 L019 的焦点是 A 看窗

- **位置**：镜 11 事件 2（L148）、SC001_L019、SC001_L020。
- **说明**：可理解为跨镜铺垫到镜 12 周宁开口「嗯。我录的。」；改到 A 反而会削弱镜 12 的推近，保留更顺，属可保留的导演选择。

### O4 收尾不使用 hide_character，两人离场后立绘保留至 fade

- **位置**：镜 25；§五能力使用说明（L341）。
- **说明**：与「全场景两人在场」的调度自洽，由旁白与收尾转场收束，不构成问题。

## 五、结论

**建议修订。** 覆盖、文本、说话人、选项、分支、素材与能力均无问题，演出克制，无覆盖／文本／素材层面的阻断缺陷。须修正 1 条事实性状态描述（M1 镜 21 前置状态），并建议补 3 条实现约定／状态记法（S1–S3）后即可机械转写为 Ren'Py 分镜。
