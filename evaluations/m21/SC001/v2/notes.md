# SC001 V2 设计备注
1. 双人全程 A left / B right，不用 center（可见 alpha 左框 [349,754]、右框 [1216,1555]，中缝留白）；普通对话全静止，唯一人物动作是 L010 收回提议的 step_back。
2. A 只有 neutral/smile：L004/L006/L010 的歉意与窘迫静态 neutral 降级，不借 B 的表情，不用未注册素材。
3. B 的 uneasy 在 L012 建立后按路线延续（stay：犹豫放录音→L026 笑；return：不愿标签被看清→L033 镇定→L037 笑），不为同一素材重复下发无变化事件。
4. 两路线末态刻意做成相同（A neutral / B smile），L040 显式 expression→neutral 收束，再接 L044 的相互致意；m21 check 两路线汇合无 dedup。
5. 十秒听雨不用字面 10 秒 pause：L022 后放 3 秒停顿让“把话咽回去”落地，十秒由旁白与 SFX_TEST_RAIN 承担，避免拖死可玩性。
6. BGM 按 assets.md 只登记一次触发；return 线“机器始终没响”故全段无 sound，用声音缺席表达这次没有听。
7. 窗外由亮到黑只在 L040 用 BG_TEST_ROOM_NIGHT + dissolve 换一次；没有可注册的中间昼夜过渡素材，避免中途硬切。
8. 道具（磁带与标签两态、待处理盒、借阅袋、录音机、耳机、笔）无素材，手部动作与标签连戏只能由旁白承载，缺口见 asset_requests.yaml。
9. 未读 M20 旧分镜/审查、M19 候选/评分、其他候选；未联网；未修改 Codex 工具或技能源码。

## 修订记录（review-1 → revision_round 1，2026-12-05）
1. REV-001：只移动 stay 线声音锚点——SFX_TEST_RAIN 提前到 L019 旁白前，SFX_TEST_TAPE（按停）提前到 L023 旁白前；声音事件仍为 3 个，素材不变。
2. REV-010：SH07 末尾 L047 之后加一处 stop_music（capabilities 已注册，无附加字段），两路线共同 end 段在 return 前收住 BGM。
3. REV-009：run.json“48 文本项”更正为 46（47 行含 1 个 choice）；storyboard.md / state_trace.csv 由同一条 m21.py check 重新生成后逐字同步。
4. 未改表情/expression 素材、slot/站位、对白/选项、镜头划分；未新增素材或能力；REV-002（表情差分整身重绘）属素材层返工，本轮素材冻结未处理。
5. REV-001 只做锚点前移：SFX_TEST_RAIN 仍为单次 2.5065s，未延长/重复素材，L022 后 3 秒停顿内是否仍有雨声取决于演出节奏（不保证覆盖）；超出本轮“不改声音数量/素材”授权，未做。
