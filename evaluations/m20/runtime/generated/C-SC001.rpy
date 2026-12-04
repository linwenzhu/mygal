# M20 anonymous scene variant C

label sc001_intro:
    scene room day
    with fade
    show lin neutral at slot_left, fade_in
    play music BGM_TEST_DAILY fadein 1.0
    "我正把录音机旁的磁带分进盒子。窗外还亮着，最后一盒的标签被水晕过，看不清字。"  # SC001_L001
    show zhou uneasy at enter_right
    zhou "等一下。那盒是我的。"  # SC001_L002
    "她按住待处理盒的盖子，另一只手攥着借阅袋。我收回已经悬在盒口的手，把磁带推到她面前。"  # SC001_L003
    pause 0.8
    lin "抱歉，我以为是空带。还没放进去。"  # SC001_L004
    zhou "里面有东西。"  # SC001_L005
    lin "嗯，是我收得太快了。"  # SC001_L006
    show zhou neutral
    "她松开盒盖，手指停在磁带边上。我把待处理盒挪到脚边。"  # SC001_L007
    zhou "我是来还借的东西。这个混在袋子里了。"  # SC001_L008
    show lin smile
    lin "那你收好。要不要在这里听一下？机器还能用。"  # SC001_L009
    "话说完，我才把伸向录音机的手收回来。"  # SC001_L010
    show lin neutral
    lin "不听也行。"  # SC001_L011
    "她看了看窗户，又低头摸了一下标签的边角。我没有催她，接着把缠住的耳机线解开。"  # SC001_L012
    pause 1.5
    show zhou uneasy
    show zhou uneasy at slot_right, close_up
    zhou "可以留下听十秒。"  # SC001_L013
    lin "十秒？"  # SC001_L014
    zhou "嗯。只听这么多。"  # SC001_L015
    pause 1.0
    menu:
        "留下来，听完这十秒。":  # SC001_L016_1
            jump sc001_stay
        "先把磁带交还给她。":  # SC001_L016_2
            jump sc001_return

label sc001_stay:
    show zhou neutral at slot_center, step_back
    show lin smile
    show zhou neutral
    lin "好，你来按。"  # SC001_L017
    "她把磁带装进去。我拔下耳机插头，将音量拧低，等她按下播放键。"  # SC001_L018
    play sound SFX_TEST_TAPE
    show lin neutral
    play sound SFX_TEST_RAIN
    "先是一阵沙沙声，接着有细密的雨声，忽轻忽重。我抬眼看向窗外，玻璃上没有水。"  # SC001_L019
    lin "是雨啊。"  # SC001_L020
    show zhou neutral at slot_center, close_up
    zhou "嗯。我录的。"  # SC001_L021
    show zhou neutral at slot_center, step_back
    "我本来想问在哪里录的，她的手却一直停在停止键旁。我把话咽了回去，听着那阵雨。"  # SC001_L022
    pause 2.0
    "十秒到了，她按停机器。阅览室里重新只剩钟声。"  # SC001_L023
    play sound SFX_TEST_TAPE
    lin "给你。"  # SC001_L024
    "我取出磁带，递到她摊开的手上。她接稳了，我才松手。"  # SC001_L025
    show zhou smile
    zhou "谢谢。"  # SC001_L026
    show lin smile
    lin "不用谢。本来就是你的。"  # SC001_L027
    jump sc001_end

label sc001_return:
    show zhou neutral at slot_center, step_back
    show zhou neutral
    "我拔掉耳机，把线收到一边，拿起桌上的磁带交给她。"  # SC001_L028
    lin "先收好吧。今天不急着听。"  # SC001_L029
    show zhou uneasy
    "她接过去，拇指盖住那块模糊的标签，又慢慢移开。"  # SC001_L030
    pause 1.0
    zhou "有笔吗？"  # SC001_L031
    "我从登记本旁拿起笔，递给她。"  # SC001_L032
    zhou "我把这里补清楚。"  # SC001_L033
    lin "桌上这些，我挪一下。"  # SC001_L034
    "我给她空出一块地方。她把磁带平放在桌面，低头补字，我转身收起录音机的电线。"  # SC001_L035
    show zhou smile
    show zhou smile at slot_center, close_up
    "笔尖停下后，她等了一会儿，才拿起磁带。"  # SC001_L036
    zhou "这回能认出来了。"  # SC001_L037
    show zhou smile at slot_center, step_back
    show lin smile
    lin "下次我也先问。"  # SC001_L038
    "她盖好笔帽，把笔放回登记本旁。机器始终没有响过。"  # SC001_L039
    jump sc001_end

label sc001_end:
    scene room night
    with dissolve
    show lin neutral at slot_left
    show zhou neutral at slot_right
    "磁带已经回到她手里，窗外也黑了，玻璃上映出亮着灯的阅览室，我低头检查桌角有没有落下的东西，等她把借阅袋提好，才抱起整理完的盒子。"  # SC001_L040
    pause 1.5
    show lin smile
    lin "我叫林遥。偶尔来这里帮忙。"  # SC001_L041
    zhou "周宁。"  # SC001_L042
    lin "下次碰见，再打个招呼？"  # SC001_L043
    show zhou smile
    zhou "好。下次见。"  # SC001_L044
    show lin smile at move_center
    "我抱着盒子走到门边，腾出一只手去够开关，又停下来等她。"  # SC001_L045
    zhou "我好了。"  # SC001_L046
    "她跨过门槛，回身扶住门。我关掉灯，抱着盒子从她留出的空隙里走过去。"  # SC001_L047
    hide zhou
    with fade
    hide lin
    with fade
    with fade
    stop music fadeout 2.0
    pause 1.0
    return
