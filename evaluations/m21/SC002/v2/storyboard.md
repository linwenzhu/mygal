# SC002 分镜

由 scene.yaml 生成。

## SC002_SH01 · sc002_intro

开场交代午后的阅览室与两人左右位置；林遥先动手推卡，周宁因卡片被推快而露出不安。

- background · asset_id=BG_TEST_ROOM_DAY
- music · asset_id=BGM_TEST_DAILY · fadein=0.3
- show_character · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_NEUTRAL · position=left
- show_character · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · position=right
- narration · line_id=SC002_L001
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_UNEASY · anchor_line_id=SC002_L002 · reason=周宁听见林遥把整摞卡从桌角推过来，担心卡边翘起，先露出不安再开口，仍居右侧。
- dialogue · line_id=SC002_L002

## SC002_SH02 · sc002_intro

周宁接住卡片并以慢而整齐的动作抹平、对齐，护卡的不安随她接管而落下；林遥在旁观察。

- narration · line_id=SC002_L003
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · anchor_line_id=SC002_L003 · reason=周宁接过卡、用拇指抹平卷边，动作落实后神情回到平常，让位给后续的慢写示范。
- narration · line_id=SC002_L004

## SC002_SH03 · sc002_intro

林遥问起填卡经验，周宁只作简短回应，不居功；林遥在心里对照自己一向潦草的填法。

- dialogue · line_id=SC002_L005
- dialogue · line_id=SC002_L006
- narration · line_id=SC002_L007

## SC002_SH04 · sc002_intro

周宁指出日期写反，林遥认出那是自己的字，尴尬地承认，并说刚才还在找这张卡。

- dialogue · line_id=SC002_L008
- narration · line_id=SC002_L009
- dialogue · line_id=SC002_L010

## SC002_SH05 · sc002_intro

周宁沿角轻擦并提醒别擦破；林遥坦白以为卡被自己弄丢，周宁平静说明是在桌上捡到的，林遥释然。

- narration · line_id=SC002_L011
- dialogue · line_id=SC002_L012
- dialogue · line_id=SC002_L013
- animation · character_id=CHR_TEST_A · animation=close_up · anchor_line_id=SC002_L013 · reason=林遥说出以为弄丢卡片时声音放低，镜头推近看清她的自责，随后复位到左位基准。
- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_SMILE · anchor_line_id=SC002_L014 · reason=听到周宁说卡是在桌上捡到的，林遥的紧绷松开，露出释然的笑，站位与画布不变。
- dialogue · line_id=SC002_L014

## SC002_SH06 · sc002_intro

周宁把橡皮交给林遥、不替她做；林遥想起背面还写错数字而轻声叹气；周宁收卡让出桌角，用手心拢起橡皮屑。

- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_NEUTRAL · anchor_line_id=SC002_L015 · reason=林遥翻到背面又见写错的数字，接过橡皮时轻声叹气，先前的笑意收起。
- narration · line_id=SC002_L015
- dialogue · line_id=SC002_L016
- narration · line_id=SC002_L017
- narration · line_id=SC002_L018

## SC002_SH07 · sc002_intro

林遥好奇周宁把字写在格子正中，周宁说明是两边留白一样；林遥试写偏了，周宁转卡让她照边线。

- dialogue · line_id=SC002_L019
- dialogue · line_id=SC002_L020
- narration · line_id=SC002_L021
- dialogue · line_id=SC002_L022

## SC002_SH08 · sc002_intro

林遥笑着把填卡差事推给周宁，周宁嘴上说东西还完了，还是接过下一摞；窗边空卡被林遥往里推，留出位置。

- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_SMILE · anchor_line_id=SC002_L023 · reason=试写失败后林遥半开玩笑地把填卡任务推给周宁，笑意先起，仍坐左侧。
- dialogue · line_id=SC002_L023
- dialogue · line_id=SC002_L024
- narration · line_id=SC002_L025
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_SMILE · anchor_line_id=SC002_L025 · reason=周宁说完还完了，仍把下一摞接过去，嘴硬手软之间嘴角放松，露出浅笑。
- narration · line_id=SC002_L026
- jump · target=sc002_end

## SC002_SH09 · sc002_end

钟响、窗外转暗，桌面已分成三摞；时间跳到傍晚，两人收起玩笑回到安静的收尾。

- background · asset_id=BG_TEST_ROOM_NIGHT · transition=dissolve
- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_NEUTRAL · anchor_line_id=SC002_L027 · reason=钟声与发灰的窗外把时间推到傍晚，林遥收起玩心，回到安静神色。
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_NEUTRAL · anchor_line_id=SC002_L027 · reason=周宁也把浅笑收回，回到整理卡片的平常神情。
- narration · line_id=SC002_L027

## SC002_SH10 · sc002_end

林遥提议没填完的明天接着来，周宁应下明天下午来；她把未填的卡束好放在窗边空卡旁，位置由她挑。

- dialogue · line_id=SC002_L028
- dialogue · line_id=SC002_L029
- narration · line_id=SC002_L030

## SC002_SH11 · sc002_end

林遥说早点来，周宁嘱咐窗边那张别收，林遥应好；周宁轻声应下，画面留在两盏灯与未卷边的空卡上。

- expression · character_id=CHR_TEST_A · asset_id=SPR_TEST_A_CASUAL_SMILE · anchor_line_id=SC002_L031 · reason=听见周宁答应明天来，林遥高兴地抢着说早点来，笑意先于台词。
- dialogue · line_id=SC002_L031
- dialogue · line_id=SC002_L032
- dialogue · line_id=SC002_L033
- expression · character_id=CHR_TEST_B · asset_id=SPR_TEST_B_CASUAL_SMILE · anchor_line_id=SC002_L034 · reason=林遥应下不动窗边那张卡，周宁放下心，轻轻应声时露出浅笑。
- dialogue · line_id=SC002_L034
- narration · line_id=SC002_L035
