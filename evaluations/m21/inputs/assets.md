# 已导入内部素材（中性描述，三组共用）

所有素材均为 internal_test 占位/内部测试素材，只能引用下列 ID；不得新生成素材、修改清单或许可证，也不得引用 W11 候选。
图像预览可通过 read_image 查看（路径见下）；若宿主看不到图，只能依据文字描述。

| asset_id | type | 规格 | 中性描述 | 预览/文件 |
| --- | --- | --- | --- | --- |
| BG_TEST_ROOM_DAY | background | 1920x1080 WebP | 同一阅览室的日间/午后版本，窗外有光，书架与前台可见 | game/images/imported/bg_test_room_day-8e8ad4cfbaebee99.webp |
| BG_TEST_ROOM_NIGHT | background | 1920x1080 WebP | 同一阅览室的夜间版本，窗外变暗、室内灯亮 | game/images/imported/bg_test_room_night-53da360312ceb175.webp |
| SPR_TEST_A_CASUAL_NEUTRAL | sprite | 500x760 RGBA | 林遥（CHR_TEST_A）便服中性表情，透明背景 | game/images/imported/spr_test_a_casual_neutral-b7e7fc254c401e32.png |
| SPR_TEST_A_CASUAL_SMILE | sprite | 500x760 RGBA | 林遥便服微笑表情，同一画布/身体 | game/images/imported/spr_test_a_casual_smile-02d18ff70236e74a.png |
| SPR_TEST_B_CASUAL_NEUTRAL | sprite | 500x760 RGBA | 周宁（CHR_TEST_B）便服中性表情，透明背景 | game/images/imported/spr_test_b_casual_neutral-ad6845cdb8a93934.png |
| SPR_TEST_B_CASUAL_UNEASY | sprite | 500x760 RGBA | 周宁便服不安表情，同一画布/身体 | game/images/imported/spr_test_b_casual_uneasy-59fec24150232c5f.png |
| SPR_TEST_B_CASUAL_SMILE | sprite | 500x760 RGBA | 周宁便服微笑表情，同一画布/身体 | game/images/imported/spr_test_b_casual_smile-3fff3f0deaf30b31.png |
| BGM_TEST_DAILY | bgm | 44.2565s Opus | 平静日常背景音乐（单曲，循环由引擎/场景决定；本轮只登记一次触发） | game/audio/imported/bgm_test_daily-899d148c7fd2ae52.opus |
| SFX_TEST_TAPE | sfx | 0.22s WAV | 短促机械按键/磁带按键声 | game/audio/imported/sfx_test_tape-edba7085c57f7fdd.wav |
| SFX_TEST_RAIN | sfx | 2.5065s Opus | 磁带噪声+细雨，仅作为录音内容提示 | game/audio/imported/sfx_test_rain-f675c335c56b60ba.opus |

## 一致规则

- 画布 1920x1080；立绘统一底部锚点、透明 PNG；同一角色同一画布。
- 只允许 `storyboard/schema/capabilities.yaml` 注册的演出：positions left/center/right；transitions fade/dissolve；animations enter_left/enter_right/fade_in/fade_out/shake/bounce/move_center/close_up/step_back/slow_zoom；事件 background/show_character/hide_character/expression/position/animation/dialogue/narration/music/stop_music/sound/transition/pause/show_cg/choice/jump。
- 缺失素材或超出能力的设计可以记录为需求，但**不得进入本轮实际演出**。
- 素材不展示真实生成来源、模型或许可细节（盲评入口不显示）。
