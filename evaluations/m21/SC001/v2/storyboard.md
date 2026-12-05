# SC001 分镜

由 scene.yaml 生成。

## SC001_SH01 · sc001_intro

周宁为被陌生人翻动的磁带开口，林遥收手道歉；戒备与让步第一次对上。

- background · asset_id=BG_TEST_ROOM_DAY
- show_character · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_NEUTRAL · position=left
- show_character · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_UNEASY · position=right
- music · asset_id=BGM_TEST_DAILY · fadein=2
- narration · line_id=SC001_L001
- dialogue · line_id=SC001_L002
- narration · line_id=SC001_L003
- dialogue · line_id=SC001_L004
- dialogue · line_id=SC001_L005
- dialogue · line_id=SC001_L006

## SC001_SH02 · sc001_intro

她松手后，林遥的提议触到私人录音，周宁从缓和重新犹豫，只肯给十秒。

- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · anchor_line_id=SC001_L007 · reason=林遥认错并把待处理盒挪到脚边，她松开盒盖，护物的戒备放下。
- narration · line_id=SC001_L007
- dialogue · line_id=SC001_L008
- dialogue · line_id=SC001_L009
- animation · character_id=CHR_TEST_A · animation=step_back · anchor_line_id=SC001_L010 · reason=提议说完才发现手又伸向录音机，他把手收回来，身体顺势后撤，表示不逼她。
- narration · line_id=SC001_L010
- dialogue · line_id=SC001_L011
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_UNEASY · anchor_line_id=SC001_L012 · reason=她看向窗户、摸标签边角，在要不要把这段录音放给别人听上重新犹豫。
- narration · line_id=SC001_L012
- dialogue · line_id=SC001_L013
- dialogue · line_id=SC001_L014
- dialogue · line_id=SC001_L015
- choice · line_id=SC001_L016

## SC001_SH03 · sc001_stay

十秒雨声里她把私人录音放给林遥听，手一直停在停止键旁；他咽回了追问。

- dialogue · line_id=SC001_L017
- narration · line_id=SC001_L018
- sound · asset_id=SFX_TEST_TAPE
- sound · asset_id=SFX_TEST_RAIN
- narration · line_id=SC001_L019
- dialogue · line_id=SC001_L020
- dialogue · line_id=SC001_L021
- narration · line_id=SC001_L022
- pause · seconds=3
- sound · asset_id=SFX_TEST_TAPE
- narration · line_id=SC001_L023

## SC001_SH04 · sc001_stay

磁带平安交回，周宁用一句谢谢松了口，戒备落到笑。

- dialogue · line_id=SC001_L024
- narration · line_id=SC001_L025
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_SMILE · anchor_line_id=SC001_L026 · reason=磁带被她接稳、没被追问，她的不安在这次道谢里落下，露出小幅笑意。
- dialogue · line_id=SC001_L026
- dialogue · line_id=SC001_L027
- jump · target=sc001_end

## SC001_SH05 · sc001_return

今天不听；磁带交回，她用拇指盖住模糊的标签，林遥没有追问。

- narration · line_id=SC001_L028
- dialogue · line_id=SC001_L029
- narration · line_id=SC001_L030
- dialogue · line_id=SC001_L031
- narration · line_id=SC001_L032
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · anchor_line_id=SC001_L033 · reason=她决定自己把标签补清楚，从“不愿被看清”的不安转成动手处理，表情镇定下来。
- dialogue · line_id=SC001_L033
- dialogue · line_id=SC001_L034

## SC001_SH06 · sc001_return

她把标签补清楚，机器始终没响；她用一句“能认出来”收住，林遥记下先问。

- narration · line_id=SC001_L035
- narration · line_id=SC001_L036
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_SMILE · anchor_line_id=SC001_L037 · reason=标签补清楚，她确认这回认得出，绷着的那点不安松成笑意。
- dialogue · line_id=SC001_L037
- dialogue · line_id=SC001_L038
- narration · line_id=SC001_L039
- jump · target=sc001_end

## SC001_SH07 · sc001_end

窗外黑了，两人互相报名，约下次见面；这次初见到此收尾。

- background · asset_id=BG_TEST_ROOM_NIGHT · transition=dissolve
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · anchor_line_id=SC001_L040 · reason=汇合段收束两路线末态（都是笑），夜色落下、开始收拾东西，表情回到平静，给收尾的笑留出落点。
- narration · line_id=SC001_L040
- dialogue · line_id=SC001_L041
- dialogue · line_id=SC001_L042
- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_SMILE · anchor_line_id=SC001_L043 · reason=他不再收回手，第一次主动约下次见面，神态放松下来。
- dialogue · line_id=SC001_L043
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_SMILE · anchor_line_id=SC001_L044 · reason=她答应下次见并回以笑意，本场“小幅相互信任”在这一次对上里成立。
- dialogue · line_id=SC001_L044
- narration · line_id=SC001_L045
- dialogue · line_id=SC001_L046
- narration · line_id=SC001_L047
- stop_music
