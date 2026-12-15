#!/usr/bin/env python3
"""
Build 32 curated multi-locale JLPT N5-N3 Open Lectures with:
- Real official-channel YouTube video IDs (ToKini Andy, Sambon Juku, Nihongo no Mori, Deguchi Japanese)
- Live oEmbed verification (verifies video exists & embeddable)
- Locally hosted WebP cover thumbnails (zero external i.ytimg.com / youtube-nocookie.com requests on initial load)
- Companion study notes (linked grammar courses, key vocabulary, jlpt_tags quiz binding)
"""
import io
import json
import ssl
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LECTURES_DIR = ROOT / "data" / "lectures"
COVERS_DIR = ROOT / "data" / "media" / "lectures" / "covers"
SHARED_DIR = ROOT / "data" / "shared" / "grammar"
LOC_EN_DIR = ROOT / "data" / "locales" / "en" / "grammar"
LOC_JA_DIR = ROOT / "data" / "locales" / "ja" / "grammar"

LECTURES_DIR.mkdir(parents=True, exist_ok=True)
COVERS_DIR.mkdir(parents=True, exist_ok=True)

AUTHORS = {
    "tokini": ("ToKini Andy", "https://www.youtube.com/@ToKiniAndy"),
    "deguchi": ("出口日語", "https://www.youtube.com/playlist?list=PLynCeSdpMqxD4OJHjNB3QkmfzfD7B_s67"),
    "sambon": ("三本塾 Sambon Juku", "https://www.youtube.com/@sambonjuku"),
    "mori": ("日本語の森 Nihongo no Mori", "https://www.youtube.com/@nihongonomori2013"),
    "yuhadayo": ("유하다요 Yuhadayo", "https://www.youtube.com/playlist?list=PLBLZmNj7qBf1twFwpUKA5ab9zaGCzzjaf"),
    "dungmori": ("Dũng Mori", "https://www.youtube.com/@DungMori"),
    "kunihashi": ("Kunihashi Arianto 【Sensei】", "https://www.youtube.com/@kunihashiarianto"),
    "ryuso": ("RyusoSense เรียนภาษาญี่ปุ่นกับพี่ริว", "https://www.youtube.com/@RyusoSense"),
}

# (slug, level, category, duration_label, linked_courses, title_en, title_zh, title_ja, sources_spec)
# sources_spec: dict of locale -> (author_key, video_id)
LECTURES_SPEC = [
    # --- N5 (8) ---
    ("n5-wa-desu-basics", "N5", "grammar", "28 min", ["wa-desu", "particle-no"],
     "N5 Core: XはYです, Particle の & Sentence Basics", "N5 核心：XはYです、助词「の」与基础句型", "N5基礎：〜は〜です・助詞「の」の基本",
     {"en": ("tokini", "GaQBL4XHuSo"), "zh-Hant": ("deguchi", "3zRXvtDnev8"), "vi": ("dungmori", "pxPq71KI4JQ"), "id": ("kunihashi", "XlLnmCKlN2M"), "th": ("ryuso", "JAsJCcDeEgM")}),
    ("n5-particle-ka-mo", "N5", "grammar", "24 min", ["particle-ka"],
     "N5 Core: Asking Questions with か & Demonstratives", "N5 核心：疑问助词「か」与指示代词", "N5基礎：疑問の助詞「か」とこそあど",
     {"en": ("tokini", "ftXNzFRpDbk"), "zh-Hant": ("deguchi", "_T3dW_uSJwI"), "ko": ("yuhadayo", "xvbXIG2gNbY"), "id": ("kunihashi", "sBVwINRzTKA"), "th": ("ryuso", "-QpXItp-tsY")}),
    ("n5-masu-verbs", "N5", "grammar", "30 min", ["masu-form"],
     "N5 Verbs: ます-Form Conjugation Made Clear", "N5 动词：ます形肯定与否定变形精讲", "N5動詞：〜ます・〜ませんの活用",
     {"en": ("tokini", "ed4rmIY4mL0"), "zh-Hant": ("deguchi", "cygGNONmB9U"), "vi": ("dungmori", "1EJ63d6LnPk"), "id": ("kunihashi", "1XnhSz13JMQ"), "th": ("ryuso", "gHyJvihXmlQ")}),
    ("n5-particles-ni-de", "N5", "grammar", "26 min", ["particle-ni-de"],
     "N5 Particles: Time, Place & Existence (に vs で)", "N5 助词：时间、地点与存在表达（に / で）", "N5助詞：場所・時間・存在の「に」と「で」",
     {"en": ("tokini", "knbAUQqFR68"), "zh-Hant": ("deguchi", "f3LYA54uyVQ"), "ko": ("yuhadayo", "6whfVrfF2XM"), "id": ("kunihashi", "S98tGGIAdvg")}),
    ("n5-adjectives", "N5", "grammar", "27 min", ["i-na-adjectives"],
     "N5 Adjectives: い-Adjectives & な-Adjectives Conjugation", "N5 形容词：い形容词与な形容词变形全解", "N5形容詞：い形容詞・な形容詞の活用",
     {"en": ("tokini", "zCzxXKFTYps"), "zh-Hant": ("deguchi", "GByt-fO-sRA"), "ko": ("yuhadayo", "dPqgcIx4efE")}),
    ("n5-te-form", "N5", "grammar", "32 min", ["te-kudasai", "te-mo-ii"],
     "N5 Essential: Mastering the て-Form, 〜てください & 〜てもいい", "N5 必考：て形变化、请求「てください」与许可", "N5必須：て形・〜てください・〜てもいい",
     {"en": ("tokini", "whHaSkKf-jU"), "zh-Hant": ("deguchi", "VgIfyGDJSrE"), "ko": ("yuhadayo", "uZRxnjeJDr4"), "th": ("ryuso", "tueLjZDsYgY")}),
    ("n5-te-iru-form", "N5", "grammar", "29 min", ["te-iru"],
     "N5 Progressive & State: 〜ている Explained Clearly", "N5 核心：进行与状态「〜ている」深度解析", "N5重要：進行と状態の「〜ている」",
     {"en": ("tokini", "l5zV-7bs2Eo"), "zh-Hant": ("deguchi", "uJ_BqCFrnXM"), "ko": ("yuhadayo", "48AlAEbNiFU")}),
    ("n5-comparison-tai", "N5", "grammar", "25 min", ["yori-no-hou-ga", "tai-desu", "kara-reason"],
     "N5 Comparison, Desire (〜たい) & Reason (〜から)", "N5 比较句「より・ほうが」、愿望「たい」与原因「から」", "N5まとめ：比較「より・ほうが」・〜たい・〜から",
     {"en": ("tokini", "qaFX3x4G6mU"), "zh-Hant": ("deguchi", "Av0xw2N3x0Q"), "ko": ("yuhadayo", "7SdH1lq01bY"), "id": ("kunihashi", "n2aV3PXGgQc")}),

    # --- N4 (9) ---
    ("n4-potential-form", "N4", "grammar", "26 min", ["potential-form"],
     "N4 Potential Form: Saying 'Can' in Japanese (〜られる / ことができる)", "N4 可能形：表达能力与可能（〜られる / ことができる）", "N4可能形：〜られる・〜ことができる",
     {"en": ("tokini", "CMs_NXbOwbw"), "zh-Hant": ("deguchi", "piR9EADQDw4"), "vi": ("dungmori", "ft4Ilau0Vcc"), "th": ("ryuso", "TBFQJXyQ46U")}),
    ("n4-experience-advice", "N4", "grammar", "28 min", ["ta-koto-ga-aru", "hou-ga-ii"],
     "N4 Experiences (〜たことがある) & Advice (〜たほうがいい)", "N4 经历「〜たことがある」与建议「〜たほうがいい」", "N4重要：経験「〜たことがある」と助言「〜たほうがいい」",
     {"en": ("tokini", "RjF-k28kMkw"), "zh-Hant": ("deguchi", "ep3WyLddZvs"), "ko": ("yuhadayo", "cK6km7aRV4k"), "th": ("ryuso", "zZNrL0Ggc48")}),
    ("n4-tsumori-kamo", "N4", "grammar", "25 min", ["tsumori-da", "kamo-shirenai"],
     "N4 Intentions (〜つもり) & Uncertainty (〜かもしれない)", "N4 计划意志「〜つもり」与推测「〜かもしれない」", "N4意志と推測：〜つもりだ・〜かもしれない",
     {"en": ("tokini", "QFfBRGaHMok"), "zh-Hant": ("deguchi", "T-t3Gv0JIyw"), "ko": ("yuhadayo", "xGSAfXilLv0")}),
    ("n4-giving-receiving", "N4", "grammar", "31 min", ["giving-receiving"],
     "N4 Giving & Receiving Favors: てあげる・てくれる・てもらう", "N4 授受表现：てあげる / てくれる / てもらう 完全攻略", "N4授受表現：〜てあげる・〜てくれる・〜てもらう",
     {"en": ("tokini", "YiMChZ5egFc"), "zh-Hant": ("deguchi", "Teca_tEu3IM")}),
    ("n4-node-noni", "N4", "grammar", "24 min", ["node-reason", "noni-contrast"],
     "N4 Cause vs Contrast: 〜から / 〜ので vs 〜のに", "N4 原因与逆接：〜から / 〜ので 与 〜のに 辨析", "N4理由と逆接：「から」「ので」と「のに」の使い分け",
     {"en": ("tokini", "CJA9SRsf1w4"), "zh-Hant": ("deguchi", "PPJBKQBdvr0"), "ja": ("sambon", "vAFZfMt4O0Q"), "ko": ("yuhadayo", "-Aj0-mGNFeM")}),
    ("n4-yasui-nikui", "N4", "grammar", "22 min", ["yasui-nikui"],
     "N4 Compound Adjectives: 〜やすい (Easy to) & 〜にくい (Hard to)", "N4 常用后缀：易于「〜やすい」与难于「〜にくい」", "N4表現：〜やすい・〜にくい",
     {"en": ("tokini", "qTt39_q4wFE"), "zh-Hant": ("deguchi", "XXrvlMDDWdM")}),
    ("n4-sugiru-made-ni", "N4", "grammar", "27 min", ["made-ni", "sugiru"],
     "N4 Deadlines (〜までに), Excess (〜すぎる) & Politeness", "N4 期限「〜までに」与过度「〜すぎる」", "N4期限と程度：〜までに・〜すぎる",
     {"en": ("tokini", "j-bn8NmqwEE"), "zh-Hant": ("deguchi", "tq7OQec7Dnc"), "ko": ("yuhadayo", "Eoj_yqSPDGY")}),
    ("n4-conditionals", "N4", "grammar", "26 min", ["conditional-tara-ba"],
     "N4 Conditionals: Comparing 〜たら, 〜ば & Contrastive Patterns", "N4 条件句：〜たら 与 〜ば 用法辨析", "N4条件表現：〜たら・〜ばの使い分け",
     {"en": ("tokini", "pYZASUOlcok"), "zh-Hant": ("deguchi", "XSeDgcZEl60"), "ko": ("yuhadayo", "DzLYmoAXi6o")}),
    ("n4-passive-causative", "N4", "grammar", "30 min", ["passive-form"],
     "N4 Passive Voice (受身形): Direct & Adversity Passive", "N4 被动态（受身形）：直接被动与受害被动精讲", "N4受身形：直接受身と迷惑の受身",
     {"en": ("tokini", "eh5G78_wFAM"), "zh-Hant": ("deguchi", "dtgB4k4i0ck"), "ko": ("yuhadayo", "DtNHCL8V60M")}),

    # --- N3 (15) ---
    ("n3-quartet-1", "N3", "grammar", "28 min", ["wake-dewa-nai"],
     "N3 Intermediate Grammar: Partial Negation (〜わけではない) & Nuance", "N3 核心语法：部分否定「〜わけではない」与中级语感", "N3文法：〜わけではない・中級表現のニュアンス",
     {"en": ("tokini", "ZguoC5edy3c"), "ja": ("sambon", "19Tr1sAKYaM"), "vi": ("dungmori", "wpF2a1-Q4a4")}),
    ("n3-okage-sei", "N3", "grammar", "18 min", ["okage-de"],
     "N3 Cause & Gratitude: 〜おかげで vs 〜せいで", "N3 必考因果：多亏「〜おかげで」与怪罪「〜せいで」", "N3因果表現：〜おかげで・〜せいで",
     {"en": ("tokini", "kQk1rbK-UwU"), "zh-Hant": ("deguchi", "zNwGvXmd378"), "ja": ("sambon", "-I6cTcN-6t4")}),
    ("n3-uchi-ni", "N3", "grammar", "20 min", ["uchi-ni"],
     "N3 Time Window: 〜うちに (While / Before it changes)", "N3 时间窗口：趁着「〜うちに」核心考点精讲", "N3時間表現：〜うちに（変わらない間に）",
     {"en": ("tokini", "k2glmlVkQ0Y"), "zh-Hant": ("deguchi", "zRDINPcshiM"), "ja": ("sambon", "dq545ol5lKA")}),
    ("n3-sambon-mama", "N3", "grammar", "15 min", ["mama"],
     "N3 Unchanged State: 〜まま Explained in Easy Japanese", "N3 状态保持：「〜まま」全日语精讲与中级拓展", "N3文法：「〜まま」をやさしい日本語で完全解説",
     {"ja": ("sambon", "O8Lq5rLjsq4"), "en": ("tokini", "I-FhbIViHX4")}),
    ("n3-sambon-tokoro", "N3", "grammar", "16 min", ["tokoro-da"],
     "N3 Action Timing: 〜ところだ (About to / In the middle / Just did)", "N3 动作时点：「〜ところだ」三种时态精讲", "N3文法：「〜ところだ」3つの時点の使い分け",
     {"ja": ("sambon", "guAcFgz4-Fc"), "en": ("tokini", "CdIaLr3-vik")}),
    ("n3-sambon-bakari", "N3", "grammar", "15 min", ["bakari"],
     "N3 Repetition & Recency: 〜ばかり (Nothing but / Just finished)", "N3 高频句型：「〜ばかり」多义用法精析", "N3文法：「〜ばかり」の用法まとめ",
     {"ja": ("sambon", "5OdWJLASEOQ"), "en": ("tokini", "BHJ-UZLENPc")}),
    ("n3-sambon-yoruto", "N3", "grammar", "14 min", ["ni-yoruto"],
     "N3 Information Sources: 〜によると〜そうだ", "N3 传闻引述：「〜によると〜そうだ」搭配精讲", "N3文法：「〜によると」と伝聞表現",
     {"ja": ("sambon", "Jud-jV4xIRE"), "en": ("tokini", "Z2qzYu4ePhI")}),
    ("n3-deguchi-ippou", "N3", "grammar", "16 min", ["ippou-da"],
     "N3 One-Way Trends: 〜一方だ (Keeps Increasing / Worsening)", "N3 趋势变化：「〜一方だ」接续与真题用法", "N3変化表現：〜一方だ",
     {"zh-Hant": ("deguchi", "eGxvduVsfJo"), "ja": ("sambon", "B4rLQCi3AUk"), "en": ("tokini", "quYI1tpgcy4")}),
    ("n3-deguchi-ueni", "N3", "grammar", "15 min", ["ue-ni"],
     "N3 Stacking Points: 〜うえに (Not only ~, on top of that ~)", "N3 递进累加：「〜うえに」句型与接续规则", "N3累加表現：〜うえに",
     {"zh-Hant": ("deguchi", "a9ZikIHE2l4"), "ja": ("sambon", "I_SLrwOLXS4"), "en": ("tokini", "VMAxxzsyn-o")}),
    ("n3-deguchi-gachi", "N3", "grammar", "14 min", ["gachi"],
     "N3 Negative Tendencies: 〜がち (Prone to / Tends to)", "N3 消极倾向：「〜がち」与「〜やすい」辨析", "N3傾向表現：〜がち",
     {"zh-Hant": ("deguchi", "BFV1_8dMlSA"), "ja": ("sambon", "ONoDHftxgAI"), "en": ("tokini", "S612olweVFs")}),
    ("n3-deguchi-kawarini", "N3", "grammar", "16 min", ["kawari-ni"],
     "N3 Substitution & Trade-offs: 〜かわりに", "N3 替代与交换：「〜かわりに」三大用法精讲", "N3対比と交換：〜かわりに",
     {"zh-Hant": ("deguchi", "YBObzpUsgiw"), "ja": ("sambon", "WYYk4JBZKxs"), "en": ("tokini", "yfjh9KQvP8w")}),
    ("n3-sambon-tooshite", "N3", "grammar", "14 min", ["tooshite-tsuujite"],
     "N3 Medium & Full Span: 〜を通して・〜を通じて", "N3 媒介与全程：「〜を通して / 〜を通じて」辨析", "N3文法：「〜を通して」「〜を通じて」",
     {"ja": ("sambon", "njKDAKUb8SI"), "en": ("tokini", "Y2xoyrUbw8E")}),
    ("n3-sambon-zu", "N3", "grammar", "13 min", ["zu-ni"],
     "N3 Formal 'Without': 〜ず・〜ずに (and する → せずに)", "N3 书面否定：「〜ずに」与「せずに」必考变形", "N3文法：「〜ず・〜ずに」の接続と使い方",
     {"ja": ("sambon", "MxrTZRyfDlk"), "zh-Hant": ("deguchi", "4fclthCjNsI")}),
    ("n3-deguchi-kotokara", "N3", "grammar", "15 min", ["koto-kara"],
     "N3 Origin & Evidence: 〜ことから", "N3 由来与判断依据：「〜ことから」精讲", "N3理由・由来：〜ことから",
     {"zh-Hant": ("deguchi", "Z3ojJlz0yRw"), "ja": ("sambon", "K9T2kem-8Yo")}),
    ("n3-deguchi-koso", "N3", "sprint", "35 min", ["koso"],
     "N3 Emphasis (〜こそ) & Full N3 Grammar Sprint Review", "N3 强调「〜こそ」与 N3 考前全语法冲刺总复习", "N3総復習：「〜こそ」とJLPT N3文法まとめ",
     {"zh-Hant": ("deguchi", "JHzM1doYlkQ"), "ja": ("mori", "1CqTTAjwDps"), "vi": ("dungmori", "O3r-RqNR-fU")}),

    # --- N2 (17) ---
    ("n2-sambon-dokoro", "N2", "grammar", "16 min", ["dokoro-dewa-nai"],
     "N2 Core: 〜どころではない (Far From / No Time For)", "N2 核心：「〜どころではない」精讲与中级语感", "N2文法：「〜どころではない」を完全解説",
     {"ja": ("sambon", "3SkRcWkztKA"), "en": ("tokini", "yLz5qHlYJNE")}),
    ("n2-sambon-kanenai", "N2", "grammar", "15 min", ["kanenai", "kanenai-vs-osore-ga-aru"],
     "N2 Risk & Warning: 〜かねない vs 〜おそれがある", "N2 高频警告：「〜かねない」与「〜かねる」辨析", "N2文法：「〜かねない」の用法と注意点",
     {"ja": ("sambon", "lazhn3wnxDU"), "en": ("tokini", "453UGkAHn1w")}),
    ("n2-sambon-shidai", "N2", "grammar", "15 min", ["shidai"],
     "N2 Business Essential: 〜次第 (As Soon As / Depends On)", "N2 职场必考：「〜次第」两种核心用法精讲", "N2文法：「〜次第」ビジネスと日常の使い分け",
     {"ja": ("sambon", "vX_rnBSXKd8"), "en": ("tokini", "vwju2Kxmxrg")}),
    ("n2-sambon-kagiri", "N2", "grammar", "16 min", ["kagiri", "kagiri-vs-uchi-ni"],
     "N2 Boundaries: 〜限り (As Long As / As Far As I Know)", "N2 核心：「〜限り」三大用法与「〜うちに」辨析", "N2文法：「〜限り」の3つの意味",
     {"ja": ("sambon", "2I36o54PZjY"), "en": ("tokini", "2EFgjQrM2FI")}),
    ("n2-sambon-youganai", "N2", "grammar", "14 min", ["you-ga-nai"],
     "N2 Impossibility: 〜ようがない (No Way to Do ~)", "N2 不可能表达：「〜ようがない」接续与真题用法", "N2文法：「〜ようがない」完全マスター",
     {"ja": ("sambon", "Pnj3nGTebM0"), "en": ("tokini", "CO1vWkGGnkk")}),
    ("n2-sambon-kanshite", "N2", "grammar", "14 min", ["ni-kanshite"],
     "N2 Formal Written: 〜に関して / 〜に関する", "N2 书面介词：「〜に関して／に関する」精讲", "N2文法：「〜に関して・〜に関する」",
     {"ja": ("sambon", "g-bmS5tkfj0"), "en": ("tokini", "GcjzwgDwKqU")}),
    ("n2-sambon-sai", "N2", "grammar", "14 min", ["ni-saishite"],
     "N2 Formal Occasions: 〜際（に） / 〜に際して", "N2 正式节点：「〜に際して／〜際に」精讲", "N2文法：「〜際・〜に際して」の使い方",
     {"ja": ("sambon", "Jpvf0TAFEgs"), "en": ("tokini", "BtcYk9JciQU")}),
    ("n2-sambon-kikkake", "N2", "grammar", "14 min", ["o-kikkake-ni"],
     "N2 Turning Points: 〜をきっかけに（して）", "N2 转折契机：「〜をきっかけに」用法精析", "N2文法：「〜をきっかけに」",
     {"ja": ("sambon", "14qj9dKOo9E"), "en": ("tokini", "NNH6zXcwHz4")}),
    ("n2-sambon-mono", "N2", "grammar", "17 min", ["mono-no", "mono-da", "wake-niwa-ikanai"],
     "N2 Deep Dive: 〜ものだ, 〜ものの & 〜わけにはいかない", "N2 必考「もの」系列：〜ものだ・〜ものの 精讲", "N2文法：「〜もの・〜ものだ」のニュアンス",
     {"ja": ("sambon", "o0CCs-Ca8Gk"), "en": ("tokini", "qUIPMAJ21v8")}),
    ("n2-sambon-dake", "N2", "grammar", "16 min", ["dake-atte", "dake-ni", "dake-atte-vs-dake-ni-vs-bakari-ni"],
     "N2 Cause Twins: 〜だけあって vs 〜だけに vs 〜ばかりに", "N2 高危辨析：「〜だけあって / 〜だけに」精讲", "N2文法：「〜だけ・〜だけあって・〜だけに」",
     {"ja": ("sambon", "dAix05ce-GY"), "en": ("tokini", "_6ihwpEpLKY")}),
    ("n2-sambon-ippou", "N2", "grammar", "14 min", ["ippou-de"],
     "N2 Contrastive Sides: 〜一方で（は）", "N2 对比两面性：「〜一方で」与「〜一方だ」区分", "N2文法：「〜一方・〜一方で」",
     {"ja": ("sambon", "B4rLQCi3AUk"), "en": ("tokini", "fL3iCbC14jg")}),
    ("n2-sambon-buru", "N2", "grammar", "13 min", ["buru"],
     "N2 Nuance Suffix: 〜ぶる (Putting on Airs)", "N2 语感后缀：「〜ぶる」与「〜ふりをする」辨析", "N2文法：「〜ぶる」の使い方",
     {"ja": ("sambon", "RC5Mk-MIo04"), "en": ("tokini", "P2GoxPc1niw")}),
    ("n2-quartet-7", "N2", "grammar", "28 min", ["ni-kakete", "o-hajime", "ni-taishite", "koto-ka"],
     "N2 Systematic Lesson 7: 〜にかけて, 〜をはじめ & 〜に対して", "N2 系统文法（七）：〜にかけて・〜をはじめ・〜に対して", "N2系統文法7：〜にかけて・〜をはじめ・〜に対して",
     {"en": ("tokini", "yLz5qHlYJNE"), "ja": ("mori", "dY8QJVLts0A")}),
    ("n2-quartet-8", "N2", "grammar", "27 min", ["o-moto-ni", "ni-tomonatte", "ni-tsurete", "ni-shitagatte"],
     "N2 Systematic Lesson 8: 〜をもとに & All Three 'As ~' Patterns", "N2 系统文法（八）：〜をもとに 与三大“随着”精讲", "N2系統文法8：〜をもとに・〜に伴って・〜につれて",
     {"en": ("tokini", "vwju2Kxmxrg"), "ja": ("sambon", "tlSahy5RavY")}),
    ("n2-quartet-9", "N2", "grammar", "26 min", ["bakari-ni", "kara-to-itte", "ni-suginai"],
     "N2 Systematic Lesson 9: 〜ばかりに, 〜からといって & 〜にすぎない", "N2 系统文法（九）：〜ばかりに・〜からといって・〜にすぎない", "N2系統文法9：〜ばかりに・〜からといって・〜にすぎない",
     {"en": ("tokini", "CO1vWkGGnkk"), "ja": ("sambon", "guX2odxwBXk")}),
    ("n2-quartet-10", "N2", "sprint", "30 min", ["zaru-o-enai", "wake-ga-nai", "tsutsu-aru"],
     "N2 Sprint Review: 〜ざるを得ない, 〜わけがない & N2 Mock Drill", "N2 考前冲刺：〜ざるを得ない・〜つつある 与 10 题精讲", "N2直前対策：〜ざるを得ない・語彙文法10問",
     {"ja": ("mori", "dY8QJVLts0A"), "en": ("tokini", "NNH6zXcwHz4")}),
    ("n2-quartet-11", "N2", "grammar", "26 min", ["nuku", "kiru", "o-megutte", "ni-tsukete"],
     "N2 Systematic Lesson 11: 〜ぬく, 〜きる, 〜をめぐって & 〜につけて", "N2 系统文法（十一）：〜ぬく・〜きる・〜をめぐって", "N2系統文法11：〜ぬく・〜きる・〜をめぐって",
     {"en": ("tokini", "3qIVlGCeZNY"), "ja": ("sambon", "K9T2kem-8Yo")}),

    # --- N1 (3) ---
    ("n1-mori-bakoso", "N1", "sprint", "12 min", ["ba-koso", "koso"],
     "N1 Past-Paper Spotlight: 〜ばこそ (Precisely Because)", "N1 真题高频精讲：「〜ばこそ」高阶强调句型", "JLPT N1に出た問題！【〜ばこそ】",
     {"ja": ("mori", "IwXe2ijhbmE")}),
    ("n1-sambon-yosoni", "N1", "grammar", "15 min", ["o-yosoni"],
     "N1 Core Grammar: 〜をよそに (Ignoring / Regardless of)", "N1 核心高阶语法：「〜をよそに」全日语精讲", "JLPT N1文法：「〜をよそに」完全解説",
     {"ja": ("sambon", "oDAA99uVwO0")}),
    ("n1-mori-fastpass", "N1", "sprint", "20 min", ["o-yoginaku-sareru", "o-kinji-enai"],
     "N1 Fast-Pass Vocabulary & High-Level Written Sprint", "N1 冲刺高阶核心词汇与书面语速通", "JLPT N1 合格単語・直前スプリント",
     {"ja": ("mori", "_tRoNnsZfr8")}),
]

ctx = ssl.create_default_context()

def verify_oembed(vid: str):
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None
    return None

def download_cover_webp(vid: str, out_path: Path):
    if out_path.exists() and out_path.stat().st_size > 1500:
        return True
    for variant in ("hqdefault.jpg", "mqdefault.jpg"):
        url = f"https://i.ytimg.com/vi/{vid}/{variant}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
                data = resp.read()
            im = Image.open(io.BytesIO(data)).convert("RGB")
            # Crop 4:3 hqdefault (480x360) cleanly to 16:9 (480x270) removing black bars
            w, h = im.size
            target_h = int(w * 9 / 16)
            if h > target_h + 4:
                top = (h - target_h) // 2
                im = im.crop((0, top, w, top + target_h))
            im = im.resize((480, 270), Image.Resampling.LANCZOS)
            im.save(str(out_path), "WEBP", quality=80, method=5)
            return True
        except Exception:
            continue
    return False

def main():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Collect all unique video IDs for concurrent oEmbed verification
    all_vids = set()
    for spec in LECTURES_SPEC:
        for _loc, (_akey, vid) in spec[8].items():
            all_vids.add(vid)

    print(f"[oembed] verifying {len(all_vids)} unique official YouTube videos...")
    oembed_info = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(verify_oembed, vid): vid for vid in sorted(all_vids)}
        for fut in as_completed(futs):
            vid = futs[fut]
            info = fut.result()
            oembed_info[vid] = info
            if not info:
                print(f"  [warn] oEmbed failed for {vid}")

    ok_vids = sum(1 for v in oembed_info.values() if v)
    print(f"[oembed] verified embeddable: {ok_vids}/{len(all_vids)}")

    # Build lectures & download covers concurrently
    cover_jobs = []
    lecture_index = []

    for spec in LECTURES_SPEC:
        slug, level, category, duration_label, linked_courses, title_en, title_zh, title_ja, src_spec = spec
        sources = {}
        primary_vid = None
        for loc, (akey, vid) in src_spec.items():
            aname, aurl = AUTHORS[akey]
            info = oembed_info.get(vid)
            status = "active" if info else "disabled"
            if primary_vid is None and status == "active":
                primary_vid = vid
            sources[loc] = {
                "platform": "youtube",
                "video_id": vid,
                "video_title": (info or {}).get("title") or title_ja,
                "author_name": (info or {}).get("author_name") or aname,
                "author_url": (info or {}).get("author_url") or aurl,
                "original_url": f"https://www.youtube.com/watch?v={vid}",
                "status": status,
                "last_checked_at": now_iso,
            }

        if primary_vid is None:
            # Fallback to first configured vid for cover attempt
            primary_vid = next(iter(src_spec.values()))[1]
        cover_path = COVERS_DIR / f"{slug}.webp"
        cover_jobs.append((primary_vid, cover_path))

        # Assemble companion study notes & vocab from linked courses
        grammar_cards = []
        vocab_items = []
        seen_vocab = set()
        jlpt_tags = [level]
        for cslug in linked_courses:
            jlpt_tags.append(f"grammar:{cslug}")
            sfile = SHARED_DIR / f"{cslug}.json"
            efile = LOC_EN_DIR / f"{cslug}.json"
            jfile = LOC_JA_DIR / f"{cslug}.json"
            if sfile.exists():
                sdoc = json.loads(sfile.read_text(encoding="utf-8"))
                edoc = json.loads(efile.read_text(encoding="utf-8")) if efile.exists() else {}
                jdoc = json.loads(jfile.read_text(encoding="utf-8")) if jfile.exists() else {}
                grammar_cards.append({
                    "slug": cslug,
                    "level": sdoc["level"],
                    "title_ja": sdoc["title_ja"],
                    "formation": sdoc["formation"],
                    "meaning_en": edoc.get("core_meaning", ""),
                    "meaning_ja": jdoc.get("core_meaning", ""),
                })
                for ex in sdoc.get("examples", []):
                    for v in ex.get("vocab", []):
                        if v["word"] not in seen_vocab:
                            seen_vocab.add(v["word"])
                            vocab_items.append(v)

        lecture_doc = {
            "lecture_id": f"lec_{slug.replace('-', '_')}",
            "slug": slug,
            "level": level,
            "category": category,
            "duration": duration_label,
            "jlpt_tags": jlpt_tags,
            "linked_course_slug": linked_courses[0] if linked_courses else "",
            "linked_courses": linked_courses,
            "cover_image": f"/api/learn/media/lectures/covers/{slug}.webp",
            "titles": {
                "en": title_en,
                "zh-Hans": title_zh,
                "zh-Hant": title_zh,
                "ja": title_ja,
            },
            "sources": sources,
            "companion": {
                "grammar_cards": grammar_cards,
                "vocab": vocab_items[:12],
            },
        }
        (LECTURES_DIR / f"{slug}.json").write_text(json.dumps(lecture_doc, ensure_ascii=False, indent=2), encoding="utf-8")

        active_authors = []
        for s in sources.values():
            if s["status"] == "active" and s["author_name"] not in active_authors:
                active_authors.append(s["author_name"])

        lecture_index.append({
            "slug": slug,
            "level": level,
            "category": category,
            "duration": duration_label,
            "cover_image": f"/api/learn/media/lectures/covers/{slug}.webp",
            "titles": lecture_doc["titles"],
            "authors": active_authors,
            "source_locales": [k for k, v in sources.items() if v["status"] == "active"],
            "grammar_count": len(grammar_cards),
            "linked_course_slug": lecture_doc["linked_course_slug"],
        })

    # Download & convert all covers to local WebP
    print(f"[covers] downloading/converting {len(cover_jobs)} local WebP thumbnails...")
    ok_cov = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(download_cover_webp, vid, p) for vid, p in cover_jobs]
        for fut in as_completed(futs):
            if fut.result():
                ok_cov += 1
    print(f"[covers] local WebP ready: {ok_cov}/{len(cover_jobs)}")

    idx_payload = {
        "version": 1,
        "total": len(lecture_index),
        "levels": {
            lvl: sum(1 for x in lecture_index if x["level"] == lvl)
            for lvl in ("N5", "N4", "N3", "N2", "N1")
        },
        "items": lecture_index,
    }
    (LECTURES_DIR / "index.json").write_text(json.dumps(idx_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[done] {len(lecture_index)} curated lectures packaged!")

if __name__ == "__main__":
    main()
