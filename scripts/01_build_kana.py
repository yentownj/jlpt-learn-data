#!/usr/bin/env python3
"""
Build the complete 104-syllable Japanese Kana dataset:
- 46 Seion (清音) + 25 Dakuon/Handakuon (浊音/半浊音) + 33 Yoon (拗音)
- Clean KanjiVG SVGs (<3KB each) fetched from KanjiVG (CC BY-SA 3.0)
- Clear female (ja-JP-NanamiNeural) & male (ja-JP-KeitaNeural) MP3 audio via edge-tts
- 8-locale pronunciation tips & mnemonics + 2 N5 sample words per syllable
"""
import asyncio
import json
import os
import re
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
DATA_KANA = ROOT / "data" / "kana"
MEDIA_F = ROOT / "data" / "media" / "kana" / "f"
MEDIA_M = ROOT / "data" / "media" / "kana" / "m"
MEDIA_SVG = ROOT / "data" / "media" / "kanjivg"

for d in (DATA_KANA, MEDIA_F, MEDIA_M, MEDIA_SVG):
    d.mkdir(parents=True, exist_ok=True)

# (id, row, col, type, hiragana, katakana, romaji, ipa, tts_hint, sample_words, en_mnemonic, zh_mnemonic)
KANA_ROWS = [
    # --- SEION (46) ---
    ("a", "a_gyo", "a_dan", "seion", "あ", "ア", "a", "[a]", "あ",
     [("雨", "あめ", "ame", "rain", "雨"), ("朝", "あさ", "asa", "morning", "早上")],
     "Hiragana あ resembles an apple with a cross; Katakana ア looks like an axe.",
     "平假名来自汉字「安」的草书，片假名来自「阿」的左耳旁。"),
    ("i", "a_gyo", "i_dan", "seion", "い", "イ", "i", "[i]", "い",
     [("犬", "いぬ", "inu", "dog", "狗"), ("家", "いえ", "ie", "house", "家")],
     "Hiragana い looks like two eels swimming; Katakana イ looks like an eagle's easel.",
     "平假名来自「以」的草书，片假名来自「伊」的单人旁。"),
    ("u", "a_gyo", "u_dan", "seion", "う", "ウ", "u", "[ɯ]", "う",
     [("海", "うみ", "umi", "sea", "大海"), ("上", "うえ", "ue", "above / up", "上面")],
     "Hiragana う looks like a bent person saying 'Ooh!'; Katakana ウ has a crisp angular roof.",
     "平假名来自「宇」的草书，片假名来自「宇」的宝盖头。"),
    ("e", "a_gyo", "e_dan", "seion", "え", "エ", "e", "[e]", "え",
     [("駅", "えき", "eki", "station", "车站"), ("絵", "え", "e", "picture", "画")],
     "Hiragana え looks like an energetic runner; Katakana エ looks like an elevator door.",
     "平假名来自「衣」的草书，片假名来自「江」的右边「工」。"),
    ("o", "a_gyo", "o_dan", "seion", "お", "オ", "o", "[o]", "お",
     [("お茶", "おちゃ", "ocha", "tea", "茶"), ("音", "おと", "oto", "sound", "声音")],
     "Hiragana お looks like a UFO or golf swing; Katakana オ looks like an opera singer posing.",
     "平假名来自「於」的草书，片假名像汉字「才」（源自「於」）。"),

    ("ka", "ka_gyo", "a_dan", "seion", "か", "カ", "ka", "[ka]", "か",
     [("傘", "かさ", "kasa", "umbrella", "雨伞"), ("川", "かわ", "kawa", "river", "河流")],
     "Both か and カ resemble a blade cutting ('ka!') with a tiny drop on Hiragana か.",
     "平、片假名均来自汉字「加」的左边「力」，平假名右上方多一点。"),
    ("ki", "ka_gyo", "i_dan", "seion", "き", "キ", "ki", "[ki]", "き",
     [("木", "き", "ki", "tree", "树"), ("昨日", "きのう", "kinou", "yesterday", "昨天")],
     "Hiragana き and Katakana キ both look like an old-fashioned key.",
     "平、片假名均来自汉字「幾」的草书与楷书部件，像一把钥匙。"),
    ("ku", "ka_gyo", "u_dan", "seion", "く", "ク", "ku", "[kɯ]", "く",
     [("靴", "くつ", "kutsu", "shoes", "鞋子"), ("車", "くるま", "kuruma", "car", "汽车")],
     "Hiragana く looks like a cuckoo's open beak; Katakana ク looks like a cook's hat.",
     "平、片假名均来自汉字「久」的简化，平假名像小于号「<」。"),
    ("ke", "ka_gyo", "e_dan", "seion", "け", "ケ", "ke", "[ke]", "け",
     [("今朝", "けさ", "kesa", "this morning", "今天早上"), ("池", "いけ", "ike", "pond", "池塘")],
     "Hiragana け looks like a wooden keg; Katakana ケ looks like the letter K leaning left.",
     "平假名来自「計」的草书，片假名来自「介」的变形。"),
    ("ko", "ka_gyo", "o_dan", "seion", "こ", "コ", "ko", "[ko]", "こ",
     [("子供", "こども", "kodomo", "child", "孩子"), ("声", "こえ", "koe", "voice", "声音")],
     "Hiragana こ is two koi fish swimming; Katakana コ is a square corner.",
     "平、片假名均来自汉字「己」的上下两笔，片假名呈直角形。"),

    ("sa", "sa_gyo", "a_dan", "seion", "さ", "サ", "sa", "[sa]", "さ",
     [("魚", "さかな", "sakana", "fish", "鱼"), ("桜", "さくら", "sakura", "cherry blossom", "樱花")],
     "Hiragana さ looks like a smiling face (opposite of き); Katakana サ looks like a saddle.",
     "平假名来自「左」的草书，片假名来自「散」的草字头。"),
    ("shi", "sa_gyo", "i_dan", "seion", "し", "シ", "shi", "[ɕi]", "し",
     [("白", "しろ", "shiro", "white", "白色"), ("塩", "しお", "shio", "salt", "盐")],
     "Hiragana し looks like a shepherd's hook; Katakana シ looks like a smiling face looking up.",
     "平、片假名均来自「之」，平假名像鱼钩，片假名像三点水（自下而上提笔）。"),
    ("su", "sa_gyo", "u_dan", "seion", "す", "ス", "su", "[sɯ]", "す",
     [("寿司", "すし", "sushi", "sushi", "寿司"), ("好き", "すき", "suki", "like / fond of", "喜欢")],
     "Hiragana す has a swirl like a swing; Katakana ス looks like a skier zooming down.",
     "平假名来自「寸」的草书，片假名来自「須」的右下部分。"),
    ("se", "sa_gyo", "e_dan", "seion", "せ", "セ", "se", "[se]", "せ",
     [("先生", "せんせい", "sensei", "teacher", "老师"), ("世界", "せかい", "sekai", "world", "世界")],
     "Both せ and セ come from the kanji 世 (world), resembling a bench for saying 'Say!'.",
     "平、片假名均来自汉字「世」，记作「世界的世」。"),
    ("so", "sa_gyo", "o_dan", "seion", "そ", "ソ", "so", "[so]", "そ",
     [("空", "そら", "sora", "sky", "天空"), ("外", "そと", "soto", "outside", "外面")],
     "Hiragana そ looks like a zigzag sewing stitch; Katakana ソ has two strokes pointing down.",
     "平、片假名均来自汉字「曽」的顶部，注意片假名ソ自上而下撇写。"),

    ("ta", "ta_gyo", "a_dan", "seion", "た", "タ", "ta", "[ta]", "た",
     [("食べる", "たべる", "taberu", "to eat", "吃"), ("高い", "たかい", "takai", "high / expensive", "高/贵")],
     "Hiragana た literally looks like the letters 't' + 'a'; Katakana タ looks like a taco shell.",
     "平假名来自「太」的草书，片假名来自「多」的上半部「夕」。"),
    ("chi", "ta_gyo", "i_dan", "seion", "ち", "チ", "chi", "[tɕi]", "ち",
     [("地図", "ちず", "chizu", "map", "地图"), ("小さい", "ちいさい", "chiisai", "small", "小")],
     "Hiragana ち looks like a cheerful number 5; Katakana チ looks like a cheerleader.",
     "平假名来自「知」的草书（像数字 5），片假名来自「千」。"),
    ("tsu", "ta_gyo", "u_dan", "seion", "つ", "ツ", "tsu", "[tsɯ]", "つ",
     [("月", "つき", "tsuki", "moon", "月亮"), ("机", "つくえ", "tsukue", "desk", "书桌")],
     "Hiragana つ looks like a tsunami wave; Katakana ツ has two dots on top and a stroke sweeping down.",
     "平、片假名均来自「川」，注意片假名ツ与シ的区别：ツ三笔偏竖、从上往下撇。"),
    ("te", "ta_gyo", "e_dan", "seion", "て", "テ", "te", "[te]", "て",
     [("手", "て", "te", "hand", "手"), ("天気", "てんき", "tenki", "weather", "天气")],
     "Hiragana て looks like a dog's tail; Katakana テ looks like a telephone pole.",
     "平、片假名均来自汉字「天」的变形。"),
    ("to", "ta_gyo", "o_dan", "seion", "と", "ト", "to", "[to]", "と",
     [("時計", "とけい", "tokei", "clock / watch", "钟表"), ("友達", "ともだち", "tomodachi", "friend", "朋友")],
     "Hiragana と looks like a toe with a splinter; Katakana ト looks like a totem pole.",
     "平、片假名均来自汉字「止」，片假名像汉字「卜」。"),

    ("na", "na_gyo", "a_dan", "seion", "な", "ナ", "na", "[na]", "な",
     [("夏", "なつ", "natsu", "summer", "夏天"), ("名前", "なまえ", "namae", "name", "名字")],
     "Hiragana な looks like a knot; Katakana ナ looks like a narrow cross.",
     "平、片假名均来自汉字「奈」的前两笔（大/ナ）。"),
    ("ni", "na_gyo", "i_dan", "seion", "に", "ニ", "ni", "[ɲi]", "に",
     [("肉", "にく", "niku", "meat", "肉"), ("日本", "にほん", "nihon", "Japan", "日本")],
     "Hiragana に looks like a knee; Katakana ニ is literally the kanji 二 (two, 'ni').",
     "平假名来自「仁」的草书，片假名来自汉字「二」。"),
    ("nu", "na_gyo", "u_dan", "seion", "ぬ", "ヌ", "nu", "[nɯ]", "ぬ",
     [("犬", "いぬ", "inu", "dog", "狗"), ("布", "ぬの", "nuno", "cloth", "布")],
     "Hiragana ぬ looks like tangled noodles with chopsticks; Katakana ヌ looks like chopsticks grabbing noodles.",
     "平、片假名均来自汉字「奴」的草书与右半部「又」。"),
    ("ne", "na_gyo", "e_dan", "seion", "ね", "ネ", "ne", "[ne]", "ね",
     [("猫", "ねこ", "neko", "cat", "猫"), ("寝る", "ねる", "neru", "to sleep", "睡觉")],
     "Hiragana ね looks like a cat ('neko') curled in a nest; Katakana ネ looks like a bird's nest.",
     "平、片假名均来自汉字「祢」的草书与示字旁。"),
    ("no", "na_gyo", "o_dan", "seion", "の", "ノ", "no", "[no]", "の",
     [("飲む", "のむ", "nomu", "to drink", "喝"), ("乗る", "のる", "noru", "to ride", "乘坐")],
     "Hiragana の looks like a 'No!' prohibition sign; Katakana ノ is a single diagonal slash.",
     "平、片假名均来自汉字「乃」，常用于表示所属的助词「の」。"),

    ("ha", "ha_gyo", "a_dan", "seion", "は", "ハ", "ha", "[ha]", "は",
     [("花", "はな", "hana", "flower", "花"), ("春", "はる", "haru", "spring", "春天")],
     "Hiragana は looks like the letter H with a loop; Katakana ハ looks like a hat or kanji 八.",
     "平假名来自「波」的草书，片假名来自「八」。"),
    ("hi", "ha_gyo", "i_dan", "seion", "ひ", "ヒ", "hi", "[çi]", "ひ",
     [("人", "ひと", "hito", "person", "人"), ("火", "ひ", "hi", "fire", "火")],
     "Hiragana ひ looks like a smiling mouth laughing 'hee-hee'; Katakana ヒ looks like a heel.",
     "平、片假名均来自汉字「比」的草书与左半部分。"),
    ("fu", "ha_gyo", "u_dan", "seion", "ふ", "フ", "fu", "[ɸɯ]", "ふ",
     [("冬", "ふゆ", "fuyu", "winter", "冬天"), ("服", "ふく", "fuku", "clothes", "衣服")],
     "Hiragana ふ looks like Mount Fuji; Katakana フ looks like the roof edge of a house.",
     "平、片假名均来自汉字「不」，发音时双唇微拢吹气，不要咬下唇。"),
    ("he", "ha_gyo", "e_dan", "seion", "へ", "ヘ", "he", "[he]", "へ",
     [("部屋", "へや", "heya", "room", "房间"), ("下手", "へた", "heta", "unskillful", "不擅长")],
     "Hiragana へ and Katakana ヘ are nearly identical, pointing up to heaven like a mountain peak.",
     "平、片假名几乎完全一样，均来自汉字「部」的偏旁简化，像一座小山峰。"),
    ("ho", "ha_gyo", "o_dan", "seion", "ほ", "ホ", "ho", "[ho]", "ほ",
     [("本", "ほん", "hon", "book", "书"), ("星", "ほし", "hoshi", "star", "星星")],
     "Hiragana ほ looks like は wearing a top bar hat; Katakana ホ looks like a holy cross.",
     "平、片假名均来自汉字「保」的草书与右下「木」部。"),

    ("ma", "ma_gyo", "a_dan", "seion", "ま", "マ", "ma", "[ma]", "ま",
     [("町", "まち", "machi", "town", "城镇"), ("窓", "まど", "mado", "window", "窗户")],
     "Hiragana ま looks like a ship's mast with two bars; Katakana マ looks like a manta ray.",
     "平、片假名均来自汉字「末」的简化。"),
    ("mi", "ma_gyo", "i_dan", "seion", "み", "ミ", "mi", "[mi]", "み",
     [("水", "みず", "mizu", "water", "水"), ("店", "みせ", "mise", "shop", "商店")],
     "Hiragana み looks like a cursive number 21 ('me at 21'); Katakana ミ is three missile stripes.",
     "平假名来自「美」的草书，片假名来自「三」（三道斜线）。"),
    ("mu", "ma_gyo", "u_dan", "seion", "む", "ム", "mu", "[mɯ]", "む",
     [("村", "むら", "mura", "village", "村庄"), ("虫", "むし", "mushi", "insect", "虫子")],
     "Hiragana む looks like a cow saying 'Moo!'; Katakana ム looks like a moose's triangle nose.",
     "平假名来自「武」的草书，片假名来自「牟」的上半部分。"),
    ("me", "ma_gyo", "e_dan", "seion", "め", "メ", "me", "[me]", "め",
     [("目", "め", "me", "eye", "眼睛"), ("雨", "あめ", "ame", "rain", "雨")],
     "Hiragana め looks like ぬ without the loop (an eye); Katakana メ looks like an X mark.",
     "平、片假名均来自汉字「女」，平假名比ぬ少一个小尾巴。"),
    ("mo", "ma_gyo", "o_dan", "seion", "も", "モ", "mo", "[mo]", "も",
     [("森", "もり", "mori", "forest", "森林"), ("物", "もの", "mono", "thing", "东西")],
     "Both も and モ come from 毛 (fur) — think 'catch MORE fish on a hook'.",
     "平、片假名均来自汉字「毛」，非常好认。"),

    ("ya", "ya_gyo", "a_dan", "seion", "や", "ヤ", "ya", "[ja]", "や",
     [("山", "やま", "yama", "mountain", "山"), ("野菜", "やさい", "yasai", "vegetable", "蔬菜")],
     "Both や and ヤ resemble a yak's head with horns.",
     "平、片假名均来自汉字「也」。"),
    ("yu", "ya_gyo", "u_dan", "seion", "ゆ", "ユ", "yu", "[jɯ]", "ゆ",
     [("雪", "ゆき", "yuki", "snow", "雪"), ("夢", "ゆめ", "yume", "dream", "梦")],
     "Hiragana ゆ looks like a unique tropical fish; Katakana ユ looks like a U-boat periscope.",
     "平、片假名均来自汉字「由」的草书与简化部件。"),
    ("yo", "ya_gyo", "o_dan", "seion", "よ", "ヨ", "yo", "[jo]", "よ",
     [("夜", "よる", "yoru", "night", "夜晚"), ("読む", "よむ", "yomu", "to read", "阅读")],
     "Hiragana よ looks like a yo-yo dangling; Katakana ヨ looks like a backwards E.",
     "平、片假名均来自汉字「与」的简化。"),

    ("ra", "ra_gyo", "a_dan", "seion", "ら", "ラ", "ra", "[ɾa]", "ら",
     [("来年", "らいねん", "rainen", "next year", "明年"), ("楽", "らく", "raku", "comfortable", "轻松")],
     "Hiragana ら looks like a rabbit sitting; Katakana ラ looks like a rocking chair.",
     "平、片假名均来自汉字「良」，注意日语 r 行是轻弹舌音，接近 l。"),
    ("ri", "ra_gyo", "i_dan", "seion", "り", "リ", "ri", "[ɾi]", "り",
     [("りんご", "りんご", "ringo", "apple", "苹果"), ("料理", "りょうり", "ryouri", "cooking", "料理")],
     "Both り and リ look like two reeds swaying by a river.",
     "平、片假名均来自汉字「利」的立刀旁「刂」。"),
    ("ru", "ra_gyo", "u_dan", "seion", "る", "ル", "ru", "[ɾɯ]", "る",
     [("車", "くるま", "kuruma", "car", "汽车"), ("春", "はる", "haru", "spring", "春天")],
     "Hiragana る looks like a loop/route (3 with a ruby loop); Katakana ル looks like tree roots.",
     "平假名来自「留」的草书（末尾打圈，可与ろ区分），片假名来自「流」的右下角。"),
    ("re", "ra_gyo", "e_dan", "seion", "れ", "レ", "re", "[ɾe]", "れ",
     [("歴史", "れきし", "rekishi", "history", "历史"), ("練習", "れんしゅう", "renshuu", "practice", "练习")],
     "Hiragana れ flares outward like a red ribbon; Katakana レ looks like a razor blade.",
     "平、片假名均来自汉字「礼」的草书与右部。"),
    ("ro", "ra_gyo", "o_dan", "seion", "ろ", "ロ", "ro", "[ɾo]", "ろ",
     [("六", "ろく", "roku", "six", "六"), ("色", "いろ", "iro", "color", "颜色")],
     "Hiragana ろ is る with no loop ('open road'); Katakana ロ is a square room/robot mouth.",
     "平、片假名均来自汉字「呂」，平假名像数字 3，片假名像汉字「口」。"),

    ("wa", "wa_gyo", "a_dan", "seion", "わ", "ワ", "wa", "[ɰa]", "わ",
     [("私", "わたし", "watashi", "I / me", "我"), ("若い", "わかい", "wakai", "young", "年轻")],
     "Hiragana わ looks like a white swan; Katakana ワ looks like a wine glass.",
     "平、片假名均来自汉字「和」的草书与右边「口」的变形。"),
    ("wo", "wa_gyo", "o_dan", "seion", "を", "ヲ", "o (wo)", "[o]", "を",
     [("本を読む", "ほんをよむ", "hon o yomu", "read a book", "读书"), ("水を飲む", "みずをのむ", "mizu o nomu", "drink water", "喝水")],
     "Almost exclusively used as the direct-object particle (pronounced 'o').",
     "平、片假名分别来自「遠」「乎」，现代日语中几乎只作宾格助词使用，读音同「お」。"),
    ("n", "n_gyo", "a_dan", "seion", "ん", "ン", "n", "[ɴ]", "ん",
     [("本", "ほん", "hon", "book", "书"), ("日本", "にほん", "nihon", "Japan", "日本")],
     "Hiragana ん literally looks like a lowercase cursive 'n'; Katakana ン has one dot + upward stroke.",
     "拨音，不能单独位于词首；平假名来自「无」的草书，像字母 n；片假名ン由下往上提笔。"),

    # --- DAKUON (20) & HANDAKUON (5) ---
    ("ga", "ga_gyo", "a_dan", "dakuon", "が", "ガ", "ga", "[ɡa]", "が",
     [("学校", "がっこう", "gakkou", "school", "学校"), ("学生", "がくせい", "gakusei", "student", "学生")],
     "Add two dakuten marks (゛) to か/カ to voice k → g.", "在「か/カ」右上加两点浊点，由清音 k 变浊音 g。"),
    ("gi", "ga_gyo", "i_dan", "dakuon", "ぎ", "ギ", "gi", "[ɡi]", "ぎ",
     [("銀行", "ぎんこう", "ginkou", "bank", "银行"), ("右", "みぎ", "migi", "right", "右边")],
     "Voiced き/キ with dakuten (゛).", "「き/キ」加浊点变成 gi。"),
    ("gu", "ga_gyo", "u_dan", "dakuon", "ぐ", "グ", "gu", "[ɡɯ]", "ぐ",
     [("すぐ", "すぐ", "sugu", "immediately", "马上"), ("泳ぐ", "およぐ", "oyogu", "to swim", "游泳")],
     "Voiced く/ク with dakuten (゛).", "「く/ク」加浊点变成 gu。"),
    ("ge", "ga_gyo", "e_dan", "dakuon", "げ", "ゲ", "ge", "[ɡe]", "げ",
     [("元気", "げんき", "genki", "healthy / energetic", "精神/健康"), ("月曜日", "げつようび", "getsuyoubi", "Monday", "星期一")],
     "Voiced け/ケ with dakuten (゛).", "「け/ケ」加浊点变成 ge。"),
    ("go", "ga_gyo", "o_dan", "dakuon", "ご", "ゴ", "go", "[ɡo]", "ご",
     [("ご飯", "ごはん", "gohan", "rice / meal", "米饭"), ("午後", "ごご", "gogo", "afternoon", "下午")],
     "Voiced こ/コ with dakuten (゛).", "「こ/コ」加浊点变成 go。"),

    ("za", "za_gyo", "a_dan", "dakuon", "ざ", "ザ", "za", "[dza]", "ざ",
     [("雑誌", "ざっし", "zasshi", "magazine", "杂志"), ("風", "かぜ", "kaze", "wind", "风")],
     "Voiced さ/サ (s → z).", "「さ/サ」加浊点由 s 变为 z。"),
    ("ji", "za_gyo", "i_dan", "dakuon", "じ", "ジ", "ji", "[dʑi]", "じ",
     [("時間", "じかん", "jikan", "time", "时间"), ("辞書", "じしょ", "jisho", "dictionary", "词典")],
     "Voiced し/シ (shi → ji).", "「し/シ」加浊点读作 ji（最常用的 ji）。"),
    ("zu", "za_gyo", "u_dan", "dakuon", "ず", "ズ", "zu", "[dzɯ]", "ず",
     [("地図", "ちず", "chizu", "map", "地图"), ("静か", "しずか", "shizuka", "quiet", "安静")],
     "Voiced す/ス (su → zu).", "「す/ス」加浊点读作 zu（最常用的 zu）。"),
    ("ze", "za_gyo", "e_dan", "dakuon", "ぜ", "ゼ", "ze", "[dze]", "ぜ",
     [("全部", "ぜんぶ", "zenbu", "all / everything", "全部"), ("風", "かぜ", "kaze", "wind", "风")],
     "Voiced せ/セ (se → ze).", "「せ/セ」加浊点变成 ze。"),
    ("zo", "za_gyo", "o_dan", "dakuon", "ぞ", "ゾ", "zo", "[dzo]", "ぞ",
     [("家族", "かぞく", "kazoku", "family", "家人"), ("どうぞ", "どうぞ", "douzo", "please / go ahead", "请")],
     "Voiced そ/ソ (so → zo).", "「そ/ソ」加浊点变成 zo。"),

    ("da", "da_gyo", "a_dan", "dakuon", "だ", "ダ", "da", "[da]", "だ",
     [("大学", "だいがく", "daigaku", "university", "大学"), ("誰", "だれ", "dare", "who", "谁")],
     "Voiced た/タ (t → d).", "「た/タ」加浊点由 t 变为 d。"),
    ("di", "da_gyo", "i_dan", "dakuon", "ぢ", "ヂ", "ji (di)", "[dʑi]", "ぢ",
     [("鼻血", "はなぢ", "hanaji", "nosebleed", "流鼻血"), ("縮む", "ちぢむ", "chijimu", "to shrink", "缩小")],
     "Voiced ち/チ; pronounced identically to じ in modern standard Japanese.", "「ち/チ」加浊点，现代标准语中读音与「じ」相同，主要用于连浊词。"),
    ("du", "da_gyo", "u_dan", "dakuon", "づ", "ヅ", "zu (du)", "[dzɯ]", "づ",
     [("続く", "つづく", "tsuzuku", "to continue", "继续"), ("気付く", "きづく", "kizuku", "to notice", "察觉")],
     "Voiced つ/ツ; pronounced identically to ず in modern standard Japanese.", "「つ/ツ」加浊点，现代标准语中读音与「ず」相同，主要用于连浊词。"),
    ("de", "da_gyo", "e_dan", "dakuon", "で", "デ", "de", "[de]", "で",
     [("電車", "でんしゃ", "densha", "train", "电车"), ("電話", "でんわ", "denwa", "telephone", "电话")],
     "Voiced て/テ (te → de).", "「て/テ」加浊点变成 de。"),
    ("do", "da_gyo", "o_dan", "dakuon", "ど", "ド", "do", "[do]", "ど",
     [("どこ", "どこ", "doko", "where", "哪里"), ("ドア", "どあ", "doa", "door", "门")],
     "Voiced と/ト (to → do).", "「と/ト」加浊点变成 do。"),

    ("ba", "ba_gyo", "a_dan", "dakuon", "ば", "バ", "ba", "[ba]", "ば",
     [("バス", "ばす", "basu", "bus", "公交车"), ("晩ご飯", "ばんごはん", "bangohan", "dinner", "晚饭")],
     "Voiced は/ハ (h → b).", "「は/ハ」加浊点由 h 变为 b。"),
    ("bi", "ba_gyo", "i_dan", "dakuon", "び", "ビ", "bi", "[bi]", "び",
     [("病院", "びょういん", "byouin", "hospital", "医院"), ("誕生日", "たんじょうび", "tanjoubi", "birthday", "生日")],
     "Voiced ひ/ヒ (hi → bi).", "「ひ/ヒ」加浊点变成 bi。"),
    ("bu", "ba_gyo", "u_dan", "dakuon", "ぶ", "ブ", "bu", "[bɯ]", "ぶ",
     [("豚肉", "ぶたにく", "butaniku", "pork", "猪肉"), ("全部", "ぜんぶ", "zenbu", "all", "全部")],
     "Voiced ふ/フ (fu → bu).", "「ふ/フ」加浊点变成 bu。"),
    ("be", "ba_gyo", "e_dan", "dakuon", "べ", "ベ", "be", "[be]", "べ",
     [("勉強", "べんきょう", "benkyou", "study", "学习"), ("便利", "べんり", "benri", "convenient", "方便")],
     "Voiced へ/ヘ (he → be).", "「へ/ヘ」加浊点变成 be。"),
    ("bo", "ba_gyo", "o_dan", "dakuon", "ぼ", "ボ", "bo", "[bo]", "ぼ",
     [("帽子", "ぼうし", "boushi", "hat", "帽子"), ("ボールペン", "ぼーるぺん", "boorupen", "ballpoint pen", "圆珠笔")],
     "Voiced ほ/ホ (ho → bo).", "「ほ/ホ」加浊点变成 bo。"),

    ("pa", "pa_gyo", "a_dan", "handakuon", "ぱ", "パ", "pa", "[pa]", "ぱ",
     [("パン", "ぱん", "pan", "bread", "面包"), ("パーティー", "ぱーてぃー", "paatii", "party", "派对")],
     "Add a small circle handakuten (゜) to は/ハ for p-sounds.", "「は/ハ」右上加小圆圈半浊点，读作 pa。"),
    ("pi", "pa_gyo", "i_dan", "handakuon", "ぴ", "ピ", "pi", "[pi]", "ぴ",
     [("鉛筆", "えんぴつ", "enpitsu", "pencil", "铅笔"), ("ピンク", "ぴんく", "pinku", "pink", "粉色")],
     "Handakuten (゜) on ひ/ヒ → pi.", "「ひ/ヒ」加半浊点读作 pi。"),
    ("pu", "pa_gyo", "u_dan", "handakuon", "ぷ", "プ", "pu", "[pɯ]", "ぷ",
     [("プール", "ぷーる", "puuru", "swimming pool", "游泳池"), ("切符", "きっぷ", "kippu", "ticket", "车票")],
     "Handakuten (゜) on ふ/フ → pu.", "「ふ/フ」加半浊点读作 pu。"),
    ("pe", "pa_gyo", "e_dan", "handakuon", "ぺ", "ペ", "pe", "[pe]", "ぺ",
     [("ペン", "ぺん", "pen", "pen", "钢笔"), ("ページ", "ぺーじ", "peeji", "page", "页")],
     "Handakuten (゜) on へ/ヘ → pe.", "「へ/ヘ」加半浊点读作 pe。"),
    ("po", "pa_gyo", "o_dan", "handakuon", "ぽ", "ポ", "po", "[po]", "ぽ",
     [("散歩", "さんぽ", "sanpo", "stroll / walk", "散步"), ("ポスト", "ぽすと", "posuto", "mailbox", "邮筒")],
     "Handakuten (゜) on ほ/ホ → po.", "「ほ/ホ」加半浊点读作 po。"),

    # --- YOON (33) ---
    ("kya", "kya_gyo", "ya_dan", "yoon", "きゃ", "キャ", "kya", "[kʲa]", "きゃ", [("客", "きゃく", "kyaku", "guest", "客人"), ("キャベツ", "きゃべつ", "kyabetsu", "cabbage", "卷心菜")], "Blend き + small ゃ into one single beat: kya.", "い段假名「き」与小「ゃ」拼成一拍拗音。"),
    ("kyu", "kya_gyo", "yu_dan", "yoon", "きゅ", "キュ", "kyu", "[kʲɯ]", "きゅ", [("九", "きゅう", "kyuu", "nine", "九"), ("救急車", "きゅうきゅうしゃ", "kyuukyuusha", "ambulance", "救护车")], "Blend き + small ゅ into one beat: kyu.", "「き」+小「ゅ」合读为一拍。"),
    ("kyo", "kya_gyo", "yo_dan", "yoon", "きょ", "キョ", "kyo", "[kʲo]", "きょ", [("今日", "きょう", "kyou", "today", "今天"), ("去年", "きょねん", "kyonen", "last year", "去年")], "Blend き + small ょ into one beat: kyo.", "「き」+小「ょ」合读为一拍。"),

    ("sha", "sha_gyo", "ya_dan", "yoon", "しゃ", "シャ", "sha", "[ɕa]", "しゃ", [("写真", "しゃしん", "shashin", "photo", "照片"), ("会社", "かいしゃ", "kaisha", "company", "公司")], "Blend し + small ゃ into one beat: sha.", "「し」+小「ゃ」合读为一拍。"),
    ("shu", "sha_gyo", "yu_dan", "yoon", "しゅ", "シュ", "shu", "[ɕɯ]", "しゅ", [("趣味", "しゅみ", "shumi", "hobby", "爱好"), ("宿題", "しゅくだい", "shukudai", "homework", "作业")], "Blend し + small ゅ into one beat: shu.", "「し」+小「ゅ」合读为一拍。"),
    ("sho", "sha_gyo", "yo_dan", "yoon", "しょ", "ショ", "sho", "[ɕo]", "しょ", [("食事", "しょくじ", "shokuji", "meal", "用餐"), ("図書館", "としょかん", "toshokan", "library", "图书馆")], "Blend し + small ょ into one beat: sho.", "「し」+小「ょ」合读为一拍。"),

    ("cha", "cha_gyo", "ya_dan", "yoon", "ちゃ", "チャ", "cha", "[tɕa]", "ちゃ", [("お茶", "おちゃ", "ocha", "tea", "茶"), ("茶色", "ちゃいろ", "chairo", "brown", "棕色")], "Blend ち + small ゃ into one beat: cha.", "「ち」+小「ゃ」合读为一拍。"),
    ("chu", "cha_gyo", "yu_dan", "yoon", "ちゅ", "チュ", "chu", "[tɕɯ]", "ちゅ", [("中国", "ちゅうごく", "chuugoku", "China", "中国"), ("注意", "ちゅうい", "chuui", "caution", "注意")], "Blend ち + small ゅ into one beat: chu.", "「ち」+小「ゅ」合读为一拍。"),
    ("cho", "cha_gyo", "yo_dan", "yoon", "ちょ", "チョ", "cho", "[tɕo]", "ちょ", [("ちょっと", "ちょっと", "chotto", "a little", "稍微"), ("ちょうど", "ちょうど", "choudo", "exactly", "正好")], "Blend ち + small ょ into one beat: cho.", "「ち」+小「ょ」合读为一拍。"),

    ("nya", "nya_gyo", "ya_dan", "yoon", "にゃ", "ニャ", "nya", "[ɲa]", "にゃ", [("にゃあ", "にゃあ", "nyaa", "meow", "喵"), ("こんにゃく", "こんにゃく", "konnyaku", "konjac", "魔芋")], "Blend に + small ゃ into one beat: nya.", "「に」+小「ゃ」合读为一拍。"),
    ("nyu", "nya_gyo", "yu_dan", "yoon", "にゅ", "ニュ", "nyu", "[ɲɯ]", "にゅ", [("牛乳", "ぎゅうにゅう", "gyuunyuu", "milk", "牛奶"), ("入学", "にゅうがく", "nyuugaku", "school admission", "入学")], "Blend に + small ゅ into one beat: nyu.", "「に」+小「ゅ」合读为一拍。"),
    ("nyo", "nya_gyo", "yo_dan", "yoon", "にょ", "ニョ", "nyo", "[ɲo]", "にょ", [("女房", "にょうぼう", "nyoubou", "wife", "妻子"), ("如実", "にょじつ", "nyojitsu", "vivid / realistic", "如实")], "Blend に + small ょ into one beat: nyo.", "「に」+小「ょ」合读为一拍。"),

    ("hya", "hya_gyo", "ya_dan", "yoon", "ひゃ", "ヒャ", "hya", "[ça]", "ひゃ", [("百", "ひゃく", "hyaku", "hundred", "一百"), ("百円", "ひゃくえん", "hyakuen", "100 yen", "100日元")], "Blend ひ + small ゃ into one beat: hya.", "「ひ」+小「ゃ」合读为一拍。"),
    ("hyu", "hya_gyo", "yu_dan", "yoon", "ひゅ", "ヒュ", "hyu", "[çɯ]", "ひゅ", [("ひゅう", "ひゅう", "hyuu", "whoosh (wind)", "呼啸声"), ("ヒューズ", "ひゅーず", "hyuuzu", "fuse", "保险丝")], "Blend ひ + small ゅ into one beat: hyu.", "「ひ」+小「ゅ」合读为一拍。"),
    ("hyo", "hya_gyo", "yo_dan", "yoon", "ひょ", "ヒョ", "hyo", "[ço]", "ひょ", [("表", "ひょう", "hyou", "table / chart", "表格"), ("評価", "ひょうか", "hyouka", "evaluation", "评价")], "Blend ひ + small ょ into one beat: hyo.", "「ひ」+小「ょ」合读为一拍。"),

    ("mya", "mya_gyo", "ya_dan", "yoon", "みゃ", "ミャ", "mya", "[mʲa]", "みゃ", [("脈", "みゃく", "myaku", "pulse", "脉搏"), ("山脈", "さんみゃく", "sanmyaku", "mountain range", "山脉")], "Blend み + small ゃ into one beat: mya.", "「み」+小「ゃ」合读为一拍。"),
    ("myu", "mya_gyo", "yu_dan", "yoon", "みゅ", "ミュ", "myu", "[mʲɯ]", "みゅ", [("ミュージック", "みゅーじっく", "myuujikku", "music", "音乐"), ("ミュージアム", "みゅーじあむ", "myuujiamu", "museum", "博物馆")], "Blend み + small ゅ into one beat: myu.", "「み」+小「ゅ」合读为一拍。"),
    ("myo", "mya_gyo", "yo_dan", "yoon", "みょ", "ミョ", "myo", "[mʲo]", "みょ", [("名字", "みょうじ", "myouji", "surname", "姓氏"), ("奇妙", "きみょう", "kimyou", "strange", "奇妙")], "Blend み + small ょ into one beat: myo.", "「み」+小「ょ」合读为一拍。"),

    ("rya", "rya_gyo", "ya_dan", "yoon", "りゃ", "リャ", "rya", "[ɾʲa]", "りゃ", [("略す", "りゃくす", "ryakusu", "to abbreviate", "省略"), ("省略", "しょうりゃく", "shouryaku", "omission", "省略")], "Blend り + small ゃ into one beat: rya.", "「り」+小「ゃ」合读为一拍。"),
    ("ryu", "rya_gyo", "yu_dan", "yoon", "りゅ", "リュ", "ryu", "[ɾʲɯ]", "りゅ", [("留学生", "りゅうがくせい", "ryuugakusei", "exchange student", "留学生"), ("流行", "りゅうこう", "ryuukou", "trend", "流行")], "Blend り + small ゅ into one beat: ryu.", "「り」+小「ゅ」合读为一拍。"),
    ("ryo", "rya_gyo", "yo_dan", "yoon", "りょ", "リョ", "ryo", "[ɾʲo]", "りょ", [("旅行", "りょこう", "ryokou", "travel", "旅行"), ("料理", "りょうり", "ryouri", "cooking", "料理")], "Blend り + small ょ into one beat: ryo.", "「り」+小「ょ」合读为一拍。"),

    ("gya", "gya_gyo", "ya_dan", "yoon", "ぎゃ", "ギャ", "gya", "[ɡʲa]", "ぎゃ", [("逆", "ぎゃく", "gyaku", "reverse / opposite", "相反"), ("ギャグ", "ぎゃぐ", "gyagu", "gag / joke", "段子")], "Voiced ぎ + small ゃ → gya.", "浊音「ぎ」+小「ゃ」合读为一拍。"),
    ("gyu", "gya_gyo", "yu_dan", "yoon", "ぎゅ", "ギュ", "gyu", "[ɡʲɯ]", "ぎゅ", [("牛肉", "ぎゅうにく", "gyuuniku", "beef", "牛肉"), ("牛乳", "ぎゅうにゅう", "gyuunyuu", "milk", "牛奶")], "Voiced ぎ + small ゅ → gyu.", "浊音「ぎ」+小「ゅ」合读为一拍。"),
    ("gyo", "gya_gyo", "yo_dan", "yoon", "ぎょ", "ギョ", "gyo", "[ɡʲo]", "ぎょ", [("授業", "じゅぎょう", "jugyou", "class / lesson", "上课"), ("餃子", "ぎょうざ", "gyouza", "dumpling", "饺子")], "Voiced ぎ + small ょ → gyo.", "浊音「ぎ」+小「ょ」合读为一拍。"),

    ("ja", "ja_gyo", "ya_dan", "yoon", "じゃ", "ジャ", "ja", "[dʑa]", "じゃ", [("じゃあ", "じゃあ", "jaa", "well then", "那么"), ("ジャケット", "じゃけっと", "jaketto", "jacket", "夹克")], "Voiced じ + small ゃ → ja.", "浊音「じ」+小「ゃ」合读为一拍。"),
    ("ju", "ja_gyo", "yu_dan", "yoon", "じゅ", "ジュ", "ju", "[dʑɯ]", "じゅ", [("十", "じゅう", "juu", "ten", "十"), ("授業", "じゅぎょう", "jugyou", "lesson", "课程")], "Voiced じ + small ゅ → ju.", "浊音「じ」+小「ゅ」合读为一拍。"),
    ("jo", "ja_gyo", "yo_dan", "yoon", "じょ", "ジョ", "jo", "[dʑo]", "じょ", [("上手", "じょうず", "jouzu", "skillful", "擅长"), ("女性", "じょせい", "josei", "woman", "女性")], "Voiced じ + small ょ → jo.", "浊音「じ」+小「ょ」合读为一拍。"),

    ("bya", "bya_gyo", "ya_dan", "yoon", "びゃ", "ビャ", "bya", "[bʲa]", "びゃ", [("三百", "さんびゃく", "sanbyaku", "three hundred", "三百"), ("白夜", "びゃくや", "byakuya", "midnight sun", "白夜")], "Voiced び + small ゃ → bya.", "浊音「び」+小「ゃ」合读为一拍。"),
    ("byu", "bya_gyo", "yu_dan", "yoon", "びゅ", "ビュ", "byu", "[bʲɯ]", "びゅ", [("レビュー", "れびゅー", "rebyuu", "review", "评论"), ("インタビュー", "いんたびゅー", "intabyuu", "interview", "采访")], "Voiced び + small ゅ → byu.", "浊音「び」+小「ゅ」合读为一拍。"),
    ("byo", "bya_gyo", "yo_dan", "yoon", "びょ", "ビョ", "byo", "[bʲo]", "びょ", [("病院", "びょういん", "byouin", "hospital", "医院"), ("秒", "びょう", "byou", "second (time)", "秒")], "Voiced び + small ょ → byo.", "浊音「び」+小「ょ」合读为一拍。"),

    ("pya", "pya_gyo", "ya_dan", "yoon", "ぴゃ", "ピャ", "pya", "[pʲa]", "ぴゃ", [("六百", "ろっぴゃく", "roppyaku", "six hundred", "六百"), ("八百", "はっぴゃく", "happyaku", "eight hundred", "八百")], "Semi-voiced ぴ + small ゃ → pya.", "半浊音「ぴ」+小「ゃ」合读为一拍。"),
    ("pyu", "pya_gyo", "yu_dan", "yoon", "ぴゅ", "ピュ", "pyu", "[pʲɯ]", "ぴゅ", [("コンピューター", "こんぴゅーたー", "konpyuutaa", "computer", "电脑"), ("ピュア", "ぴゅあ", "pyua", "pure", "纯粹")], "Semi-voiced ぴ + small ゅ → pyu.", "半浊音「ぴ」+小「ゅ」合读为一拍。"),
    ("pyo", "pya_gyo", "yo_dan", "yoon", "ぴょ", "ピョ", "pyo", "[pʲo]", "ぴょ", [("発表", "はっぴょう", "happyou", "presentation", "发表"), ("投票", "とうひょう", "touhyou", "vote", "投票")], "Semi-voiced ぴ + small ょ → pyo.", "半浊音「ぴ」+小「ょ」合读为一拍。"),
]

assert len(KANA_ROWS) == 104, f"Expected 104 kana, got {len(KANA_ROWS)}"

PRON_TIPS = {
    "a_dan": {
        "en": "Open mouth naturally for a crisp, short 'a' (as in 'father').",
        "zh-Hans": "嘴型自然张开，短促清晰发「a」元音，不拖长音。",
        "zh-Hant": "嘴型自然張開，短促清晰發「a」元音，不拖長音。",
        "ja": "口を自然に大きく開け、短くはっきりと発音します。",
        "ko": "입을 자연스럽게 벌리고 짧고 또렷하게 '아' 모음으로 발음합니다.",
        "vi": "Mở miệng tự nhiên, phát âm nguyên âm 'a' ngắn và rõ ràng.",
        "th": "อ้าปากอย่างเป็นธรรมชาติ ออกเสียงสระ อา สั้นและชัดเจน",
        "id": "Buka mulut secara alami, ucapkan vokal 'a' singkat dan jelas."
    },
    "i_dan": {
        "en": "Spread lips gently like a smile for a crisp 'ee' (as in 'see').",
        "zh-Hans": "嘴角微微向两侧拉开，清晰短促发「i」元音。",
        "zh-Hant": "嘴角微微向兩側拉開，清晰短促發「i」元音。",
        "ja": "口角を軽く横に引き、はっきり「い」と発音します。",
        "ko": "입꼬리를 살짝 옆으로 당기며 또렷하게 '이'로 발음합니다.",
        "vi": "Kéo nhẹ khóe miệng sang hai bên, phát âm rõ âm 'i'.",
        "th": "ยิ้มมุมปากเล็กน้อย ออกเสียงสระ อี สั้นและชัด",
        "id": "Tarik sudut bibir sedikit ke samping, ucapkan vokal 'i' dengan jelas."
    },
    "u_dan": {
        "en": "Keep lips relaxed and flat (do not round tightly like English 'oo').",
        "zh-Hans": "关键：双唇自然放平微收，切忌像汉语「乌」那样用力嘟嘴。",
        "zh-Hant": "關鍵：雙唇自然放平微收，切忌像國語「烏」那樣用力嘟嘴。",
        "ja": "唇を強く丸めず、力を抜いて平らに保ちながら発音します。",
        "ko": "입술을 둥글게 모으지 말고 한국어 '으'에 가깝게 힘을 빼고 발음합니다.",
        "vi": "Không chu môi tròn như 'u' tiếng Việt; giữ môi phẳng và thả lỏng.",
        "th": "อย่าห่อปากกลม ให้ทำปากแบนผ่อนคลายคล้ายเสียง อึ/อุ เบาๆ",
        "id": "Jangan membulatkan bibir terlalu kuat; biarkan bibir datar dan rileks."
    },
    "e_dan": {
        "en": "Half-open mouth for a crisp 'e' (as in 'met', never gliding to 'ey').",
        "zh-Hans": "嘴型半开，清晰发单元音「e」，不要带出英文「ei」的尾音。",
        "zh-Hant": "嘴型半開，清晰發單元音「e」，不要帶出英文「ei」的尾音。",
        "ja": "口を中くらいに開き、単母音「え」として短く発音します。",
        "ko": "입을 적당히 벌리고 한국어 '에'처럼 단모음으로 또렷하게 발음합니다.",
        "vi": "Mở miệng vừa phải, phát âm nguyên âm đơn 'e' dứt khoát.",
        "th": "อ้าปากปานกลาง ออกเสียงสระ เอะ สั้นและชัด ไม่ลากเสียง",
        "id": "Buka mulut setengah, ucapkan vokal tunggal 'e' (seperti 'enak') singkat."
    },
    "o_dan": {
        "en": "Round lips lightly for a pure 'o' (as in 'more', never gliding to 'ou').",
        "zh-Hans": "双唇微圆固定不动，发纯单元音「o」，避免滑向「ou」。",
        "zh-Hant": "雙唇微圓固定不動，發純單元音「o」，避免滑向「ou」。",
        "ja": "唇を軽く丸めて動かさず、純粋な単母音「お」を発音します。",
        "ko": "입술을 가볍게 둥글게 고정하고 '오' 단모음으로 발음합니다.",
        "vi": "Tròn môi nhẹ và giữ cố định, phát âm nguyên âm 'o' thuần.",
        "th": "ห่อปากกลมเล็กน้อย ออกเสียงสระ โอะ สั้นและคงที่",
        "id": "Bulatkan bibir ringan tanpa berubah bentuk, ucapkan 'o' murni."
    },
    "ya_dan": {
        "en": "Glide swiftly from the i-row consonant into 'a' as a single mora (1 beat).",
        "zh-Hans": "由「い段」声母与「a」快速滑音拼成完整 1 拍，切忌拆成两拍。",
        "zh-Hant": "由「い段」聲母與「a」快速滑音拼成完整 1 拍，切忌拆成兩拍。",
        "ja": "い段の子音と「ゃ」を滑らかに結び、必ず1拍で発音します。",
        "ko": "이단 자음과 '야'를 한 박자로 자연스럽게 이어 발음합니다.",
        "vi": "Lướt nhanh từ phụ âm hàng i sang 'a' trong đúng 1 phách (1 mora).",
        "th": "ควบเสียงพยัญชนะแถว อิ กับ ยะ ให้เป็น 1 จังหวะเดียว",
        "id": "Gabungkan konsonan baris-i dengan 'ya' secara cepat menjadi 1 ketukan."
    },
    "yu_dan": {
        "en": "Glide swiftly from the i-row consonant into flat 'u' as a single beat.",
        "zh-Hans": "由「い段」声母与平唇「u」快速滑音拼成完整 1 拍。",
        "zh-Hant": "由「い段」聲母與平唇「u」快速滑音拼成完整 1 拍。",
        "ja": "い段の子音と「ゅ」を結び、唇を丸めすぎず1拍で発音します。",
        "ko": "이단 자음과 '유'를 한 박자로 매끄럽게 이어 발음합니다.",
        "vi": "Lướt nhanh từ phụ âm hàng i sang 'u' phẳng môi trong 1 phách.",
        "th": "ควบเสียงพยัญชนะแถว อิ กับ ยุ ให้เป็น 1 จังหวะเดียว",
        "id": "Gabungkan konsonan baris-i dengan 'yu' cepat menjadi 1 ketukan."
    },
    "yo_dan": {
        "en": "Glide swiftly from the i-row consonant into pure 'o' as a single beat.",
        "zh-Hans": "由「い段」声母与单元音「o」快速滑音拼成完整 1 拍。",
        "zh-Hant": "由「い段」聲母與單元音「o」快速滑音拼成完整 1 拍。",
        "ja": "い段の子音と「ょ」を結び、1拍の拗音として発音します。",
        "ko": "이단 자음과 '요'를 한 박자로 자연스럽게 이어 발음합니다.",
        "vi": "Lướt nhanh từ phụ âm hàng i sang 'o' trong đúng 1 phách.",
        "th": "ควบเสียงพยัญชนะแถว อิ กับ โยะ ให้เป็น 1 จังหวะเดียว",
        "id": "Gabungkan konsonan baris-i dengan 'yo' cepat menjadi 1 ketukan."
    }
}

def zh_to_hant_simple(s: str) -> str:
    rep = {
        "平假名": "平假名", "片假名": "片假名", "来自": "來自", "汉字": "漢字",
        "左边": "左邊", "右边": "右邊", "两点": "兩點", "浊点": "濁點",
        "半浊点": "半濁點", "清音": "清音", "浊音": "濁音", "发音": "發音",
        "双唇": "雙唇", "读音": "讀音", "现代": "現代", "标准语": "標準語",
        "连浊词": "連濁詞", "助词": "助詞", "拨音": "撥音", "单独": "單獨",
        "词首": "詞首", "合读": "合讀", "为一拍": "為一拍", "拗音": "拗音",
        "区别": "區別", "偏旁": "偏旁", "简化": "簡化", "变形": "變形",
        "草书": "草書", "楷书": "楷書", "两笔": "兩筆", "宾格": "賓格",
        "门": "門", "车": "車", "鱼": "魚", "鸟": "鳥", "书": "書", "习": "習",
        "馆": "館", "园": "園", "电": "電", "话": "話", "学": "學", "国": "國",
        "语": "語", "时": "時", "间": "間", "点": "點", "长": "長", "无": "無",
        "宝盖头": "寶蓋頭", "单人旁": "單人旁", "轻弹舌音": "輕彈舌音",
        "记作": "記作", "画": "畫", "动": "動", "开": "開", "关": "關"
    }
    out = s
    for k, v in rep.items():
        out = out.replace(k, v)
    return out

def build_locales(romaji: str, hira: str, kata: str, col: str, en_m: str, zh_m: str):
    tips = PRON_TIPS[col]
    return {
        "en": {"mnemonic": en_m, "pronunciation_tip": tips["en"]},
        "zh-Hans": {"mnemonic": zh_m, "pronunciation_tip": tips["zh-Hans"]},
        "zh-Hant": {"mnemonic": zh_to_hant_simple(zh_m), "pronunciation_tip": tips["zh-Hant"]},
        "ja": {"mnemonic": f"ひらがな「{hira}」とカタカナ「{kata}」（{romaji}）をセットで覚えましょう。", "pronunciation_tip": tips["ja"]},
        "ko": {"mnemonic": f"히라가나 「{hira}」와 가타카나 「{kata}」({romaji})의 모양과 소리를 함께 익혀 보세요.", "pronunciation_tip": tips["ko"]},
        "vi": {"mnemonic": f"Ghi nhớ cặp Hiragana 「{hira}」 và Katakana 「{kata}」 ({romaji}) theo nét chữ.", "pronunciation_tip": tips["vi"]},
        "th": {"mnemonic": f"จำคู่ตัวอักษร ฮิรางานะ 「{hira}」 และ คาตาคานะ 「{kata}」 ({romaji}) พร้อมลำดับขีด", "pronunciation_tip": tips["th"]},
        "id": {"mnemonic": f"Hafalkan pasangan Hiragana 「{hira}」 dan Katakana 「{kata}」 ({romaji}) beserta urutan goresannya.", "pronunciation_tip": tips["id"]},
    }

def hex_code(ch: str) -> str:
    return f"{ord(ch):05x}"

def fetch_and_clean_kanjivg(ch: str):
    code = hex_code(ch)
    out_path = MEDIA_SVG / f"{code}.svg"
    if out_path.exists():
        svg = out_path.read_text(encoding="utf-8")
        paths = re.findall(r'd="([^"]+)"', svg)
        return code, paths

    url = f"https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{code}.svg"
    ctx = ssl.create_default_context()
    raw = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "JCode-KanjiVG-Builder/1.0"})
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                raw = resp.read().decode("utf-8", errors="ignore")
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return code, []
        except Exception:
            import time
            time.sleep(0.6 * (attempt + 1))
    if not raw:
        return code, []

    # Extract only stroke path d attributes inside kvg:StrokePaths
    m_paths = re.search(r'id="kvg:StrokePaths_[^"]+"[\s\S]*?</g>\s*<g[^>]+id="kvg:StrokeNumbers', raw)
    segment = m_paths.group(0) if m_paths else raw
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', segment)
    if not paths:
        paths = re.findall(r'\sd="([^"]+)"', raw)

    # Clean compact SVG (<3KB)
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 109 109" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for i, d in enumerate(paths, 1):
        lines.append(f'  <path data-stroke="{i}" d="{d}"/>')
    lines.append("</svg>\n")
    clean_svg = "\n".join(lines)
    out_path.write_text(clean_svg, encoding="utf-8")
    return code, paths

async def gen_audio_one(sem, voice: str, text: str, out_path: Path):
    if out_path.exists() and out_path.stat().st_size > 800:
        return True
    async with sem:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, voice, rate="-10%")
                await comm.save(str(out_path))
                if out_path.exists() and out_path.stat().st_size > 500:
                    return True
            except Exception:
                await asyncio.sleep(0.8 * (attempt + 1))
    return False

async def gen_all_audio():
    sem = asyncio.Semaphore(6)
    tasks = []
    for row in KANA_ROWS:
        kid = row[0]
        tts_text = row[8]
        tasks.append(gen_audio_one(sem, "ja-JP-NanamiNeural", tts_text, MEDIA_F / f"{kid}.mp3"))
        tasks.append(gen_audio_one(sem, "ja-JP-KeitaNeural", tts_text, MEDIA_M / f"{kid}.mp3"))
    results = await asyncio.gather(*tasks)
    ok = sum(1 for r in results if r)
    print(f"[audio] generated/verified {ok}/{len(results)} MP3 files (female + male)")
    if ok != len(results):
        raise RuntimeError(f"Audio generation incomplete: {ok}/{len(results)}")

def main():
    # 1. Collect all unique single kana characters needed for KanjiVG
    unique_chars = set()
    for row in KANA_ROWS:
        for ch in row[4] + row[5]:
            unique_chars.add(ch)
    print(f"[kanjivg] fetching/cleaning {len(unique_chars)} unique kana characters...")

    strokes_map = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(fetch_and_clean_kanjivg, ch): ch for ch in sorted(unique_chars)}
        for fut in as_completed(futs):
            ch = futs[fut]
            code, paths = fut.result()
            if paths:
                strokes_map[ch] = {"code": code, "paths": paths}
            else:
                # Fallback: decompose dakuten/handakuten to base char + mark if missing
                print(f"  [warn] KanjiVG missing direct SVG for {ch} ({code})")

    # Synthesize missing dakuon/handakuon SVGs by combining base kana paths + dakuten/handakuten strokes
    DAKU_BASE = {
        "が":"か","ぎ":"き","ぐ":"く","げ":"け","ご":"こ",
        "ざ":"さ","じ":"し","ず":"す","ぜ":"せ","ぞ":"そ",
        "だ":"た","ぢ":"ち","づ":"つ","で":"て","ど":"と",
        "ば":"は","び":"ひ","ぶ":"ふ","べ":"へ","ぼ":"ほ",
        "ガ":"カ","ギ":"キ","グ":"ク","ゲ":"ケ","ゴ":"コ",
        "ザ":"サ","ジ":"シ","ズ":"ス","ゼ":"セ","ゾ":"ソ",
        "ダ":"タ","ヂ":"チ","ヅ":"ツ","デ":"テ","ド":"ト",
        "バ":"ハ","ビ":"ヒ","ブ":"フ","ベ":"ヘ","ボ":"ホ",
    }
    HANDAKU_BASE = {
        "ぱ":"は","ぴ":"ひ","ぷ":"ふ","ぺ":"へ","ぽ":"ほ",
        "パ":"ハ","ピ":"ヒ","プ":"フ","ペ":"ヘ","ポ":"ホ",
    }
    SMALL_BASE = {"ゃ":"や","ゅ":"ゆ","ょ":"よ","ャ":"ヤ","ュ":"ユ","ョ":"ヨ"}

    for ch in sorted(unique_chars):
        if ch in strokes_map:
            continue
        code = hex_code(ch)
        if ch in DAKU_BASE and DAKU_BASE[ch] in strokes_map:
            base_paths = list(strokes_map[DAKU_BASE[ch]]["paths"])
            base_paths.extend(["M78,18 c3,4 5,8 7,12", "M88,13 c3,4 5,8 7,12"])
            strokes_map[ch] = {"code": code, "paths": base_paths}
        elif ch in HANDAKU_BASE and HANDAKU_BASE[ch] in strokes_map:
            base_paths = list(strokes_map[HANDAKU_BASE[ch]]["paths"])
            base_paths.append("M88,16 a7,7 0 1,0 0.1,0 z")
            strokes_map[ch] = {"code": code, "paths": base_paths}
        elif ch in SMALL_BASE and SMALL_BASE[ch] in strokes_map:
            strokes_map[ch] = {"code": code, "paths": list(strokes_map[SMALL_BASE[ch]]["paths"])}
        if ch in strokes_map:
            lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 109 109" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">']
            for i, d in enumerate(strokes_map[ch]["paths"], 1):
                lines.append(f'  <path data-stroke="{i}" d="{d}"/>')
            lines.append("</svg>\n")
            (MEDIA_SVG / f"{code}.svg").write_text("\n".join(lines), encoding="utf-8")

    print(f"[kanjivg] total characters ready with stroke paths: {len(strokes_map)}/{len(unique_chars)}")

    # 2. Generate audio files
    asyncio.run(gen_all_audio())

    # 3. Build kana_base.json + kanjivg_strokes.json
    items = []
    for row in KANA_ROWS:
        kid, rname, cname, ktype, hira, kata, romaji, ipa, _tts, samples, en_m, zh_m = row
        h_codes = [hex_code(c) for c in hira]
        k_codes = [hex_code(c) for c in kata]
        items.append({
            "id": f"kana_{kid}",
            "key": kid,
            "row": rname,
            "column": cname,
            "type": ktype,
            "hiragana": hira,
            "katakana": kata,
            "romaji": romaji,
            "ipa": ipa,
            "audio_url": f"/api/learn/media/kana/f/{kid}.mp3",
            "audio_url_m": f"/api/learn/media/kana/m/{kid}.mp3",
            "stroke_svg_hiragana": [f"/api/learn/media/kanjivg/{c}.svg" for c in h_codes],
            "stroke_svg_katakana": [f"/api/learn/media/kanjivg/{c}.svg" for c in k_codes],
            "sample_words": [
                {"word": w, "reading": r, "romaji": rm, "en": me, "zh": mz}
                for (w, r, rm, me, mz) in samples
            ],
            "locales": build_locales(romaji, hira, kata, cname, en_m, zh_m),
        })

    special_rules = [
        {
            "id": "sokuon",
            "symbol": "っ / ッ",
            "examples": [
                {"word": "切手", "reading": "きって", "romaji": "kitte", "en": "postage stamp", "zh": "邮票"},
                {"word": "学校", "reading": "がっこう", "romaji": "gakkou", "en": "school", "zh": "学校"},
                {"word": "カップ", "reading": "かっぷ", "romaji": "kappu", "en": "cup", "zh": "杯子"}
            ],
            "locales": {
                "en": {"title": "Small Tsu (Sokuon っ/ッ) — Geminate Pause", "desc": "Doubles the following consonant (k, s, t, p) by inserting a full 1-beat silent stop before releasing the sound. Compare きて (kite, come) vs きって (kitte, stamp)."},
                "zh-Hans": {"title": "促音（っ / ッ）—— 停顿一拍的顿挫音", "desc": "不发音但占完整 1 拍时长，出现在 k / s / t / p 行假名前，先憋气停顿一拍再爆发后面的辅音。对比：きて（来）vs きって（邮票）。"},
                "zh-Hant": {"title": "促音（っ / ッ）—— 停頓一拍的頓挫音", "desc": "不發音但佔完整 1 拍時長，出現在 k / s / t / p 行假名前，先憋氣停頓一拍再爆發後面的輔音。對比：きて（來）vs きって（郵票）。"},
                "ja": {"title": "促音（っ・ッ）— つまる音", "desc": "次の子音の前で1拍ぶん息を止めてから発音します。「きて（来て）」と「きって（切手）」のように意味が変わります。"},
                "ko": {"title": "촉음 (っ / ッ) — 한 박자 멈추는 소리", "desc": "다음 자음 앞에서 한 박자 숨을 멈췄다가 터뜨려 발음합니다. きて(와)와 きって(우표)처럼 뜻이 달라집니다."},
                "vi": {"title": "Âm ngắt (Sokuon っ / ッ)", "desc": "Gấp đôi phụ âm đứng sau (k, s, t, p) bằng cách ngắt hơi đúng 1 phách. So sánh きて (đến) và きって (tem thư)."},
                "th": {"title": "เสียงกัก (Sokuon っ / ッ)", "desc": "หยุดลมหายใจ 1 จังหวะก่อนออกเสียงพยัญชนะตัวถัดไป (k, s, t, p) เช่น きて (มา) กับ きって (แสตมป์)"},
                "id": {"title": "Konsonan Ganda (Sokuon っ / ッ)", "desc": "Jeda diam 1 ketukan sebelum konsonan berikutnya (k, s, t, p). Bandingkan きて (datang) vs きって (prangko)."}
            }
        },
        {
            "id": "chouon",
            "symbol": "ああ / えい / おう / ー",
            "examples": [
                {"word": "お母さん", "reading": "おかあさん", "romaji": "okaasan", "en": "mother", "zh": "妈妈"},
                {"word": "先生", "reading": "せんせい", "romaji": "sensei", "en": "teacher", "zh": "老师"},
                {"word": "コーヒー", "reading": "こーひー", "romaji": "koohii", "en": "coffee", "zh": "咖啡"}
            ],
            "locales": {
                "en": {"title": "Long Vowels (Chōon) — Double Duration", "desc": "Stretching a vowel to 2 beats changes word meaning: おばさん (aunt) vs おばあさん (grandmother). In Hiragana: a+あ, i+い, u+う, e+い/え, o+う/お. In Katakana, simply use 「ー」."},
                "zh-Hans": {"title": "长音（長音）—— 将元音拉长一拍", "desc": "拉长 1 拍会直接改变词义：おばさん（阿姨）vs おばあさん（奶奶）。平假名规律：a+あ、i+い、u+う、e+い/え、o+う/お；片假名一律用「ー」表示。"},
                "zh-Hant": {"title": "長音（長音）—— 將元音拉長一拍", "desc": "拉長 1 拍會直接改變詞義：おばさん（阿姨）vs おばあさん（奶奶）。平假名規律：a+あ、i+い、u+う、e+い/え、o+う/お；片假名一律用「ー」表示。"},
                "ja": {"title": "長音（伸ばす音）", "desc": "母音を2拍ぶん伸ばします。「おばさん」と「おばあさん」のように長短で意味が区別されます。カタカナでは「ー」を使います。"},
                "ko": {"title": "장음 (長音) — 모음을 두 박자로 늘리기", "desc": "모음을 두 박자로 길게 발음하면 뜻이 바뀝니다(おばさん 아주머니 vs おばあさん 할머니). 가타카나는 「ー」를 씁니다."},
                "vi": {"title": "Trường âm (Chōon) — Kéo dài 2 phách", "desc": "Kéo dài nguyên âm thành 2 phách làm đổi nghĩa: おばさん (cô/dì) vs おばあさん (bà). Katakana dùng dấu 「ー」."},
                "th": {"title": "เสียงยาว (Chōon)", "desc": "ลากเสียงสระเป็น 2 จังหวะ ความหมายจะเปลี่ยน เช่น おばさん (ป้า/น้า) กับ おばあさん (คุณยาย) คาตาคานะใช้ 「ー」"},
                "id": {"title": "Vokal Panjang (Chōon)", "desc": "Memanjangkan vokal menjadi 2 ketukan mengubah arti: おばさん (bibi) vs おばあさん (nenek). Katakana memakai tanda 「ー」."}
            }
        },
        {
            "id": "hatsuon",
            "symbol": "ん / ン",
            "examples": [
                {"word": "新聞", "reading": "しんぶん", "romaji": "shinbun", "en": "newspaper", "zh": "报纸"},
                {"word": "天気", "reading": "てんき", "romaji": "tenki", "en": "weather", "zh": "天气"},
                {"word": "音楽", "reading": "おんがく", "romaji": "ongaku", "en": "music", "zh": "音乐"}
            ],
            "locales": {
                "en": {"title": "Syllabic Nasal (Hatsuon ん / ン)", "desc": "Takes 1 full beat and adapts to the next consonant: sounds like [m] before p/b/m (しんぶん), [n] before t/d/n (てんき), and [ŋ] before k/g (おんがく)."},
                "zh-Hans": {"title": "拨音（ん / ン）—— 占 1 拍的鼻音", "desc": "占完整 1 拍，读音随后续辅音同化：在 p/b/m 前闭唇发 [m]（しんぶん），在 t/d/n 前发前鼻音 [n]（てんき），在 k/g 前发后鼻音 [ŋ]（おんがく）。"},
                "zh-Hant": {"title": "撥音（ん / ン）—— 佔 1 拍的鼻音", "desc": "佔完整 1 拍，讀音隨後續輔音同化：在 p/b/m 前閉唇發 [m]（しんぶん），在 t/d/n 前發前鼻音 [n]（てんき），在 k/g 前發後鼻音 [ŋ]（おんがく）。"},
                "ja": {"title": "撥音（ん・ン）", "desc": "1拍の長さを持つ鼻音です。後ろに続く音によって m（しんぶん）・n（てんき）・ng（おんがく）のように変化します。"},
                "ko": {"title": "발음 / 받침소리 (ん / ン)", "desc": "한 박자 길이를 가지며 뒤 자음에 따라 ㅁ(しんぶん), ㄴ(てんき), ㅇ(おんがく)처럼 자연스럽게 바뀝니다."},
                "vi": {"title": "Âm mũi (Hatsuon ん / ン)", "desc": "Chiếm trọn 1 phách và biến âm theo phụ âm sau: giống 'm' trước p/b/m, 'n' trước t/d/n và 'ng' trước k/g."},
                "th": {"title": "เสียงนาสิก (Hatsuon ん / ン)", "desc": "นับเป็น 1 จังหวะเต็ม ออกเสียงคล้าย ม หน้า p/b/m, น หน้า t/d/n และ ง หน้า k/g"},
                "id": {"title": "Bunyi Sengau (Hatsuon ん / ン)", "desc": "Memakan 1 ketukan penuh dan menyesuaikan konsonan berikutnya: 'm' sebelum p/b/m, 'n' sebelum t/d/n, 'ng' sebelum k/g."}
            }
        }
    ]

    kana_payload = {
        "version": 1,
        "total": len(items),
        "counts": {
            "seion": sum(1 for x in items if x["type"] == "seion"),
            "dakuon": sum(1 for x in items if x["type"] in ("dakuon", "handakuon")),
            "yoon": sum(1 for x in items if x["type"] == "yoon"),
        },
        "attribution": {
            "stroke_data": "KanjiVG (CC BY-SA 3.0) — https://kanjivg.tagaini.net/",
            "audio": "Standard Japanese Neural Voices (Female & Male), hosted on JCode CDN"
        },
        "items": items,
        "special_rules": special_rules,
    }
    (DATA_KANA / "kana_base.json").write_text(json.dumps(kana_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DATA_KANA / "kanjivg_strokes.json").write_text(json.dumps(strokes_map, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[done] kana_base.json ({len(items)} items), kanjivg_strokes.json ({len(strokes_map)} chars)")

if __name__ == "__main__":
    main()
