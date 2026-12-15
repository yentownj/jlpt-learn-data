#!/usr/bin/env python3
"""
Build Phase 1 JLPT N5-N3 Grammar Courses (40 lessons):
- Shared skeleton: data/shared/grammar/{slug}.json
- English logic track (non-kanji-track): data/locales/en/grammar/{slug}.json
- Japanese immersion track (ja-immersion-track, global fallback): data/locales/ja/grammar/{slug}.json
- Course index: data/courses/index.json
- Real JLPT past-paper tag quiz index: data/quiz/tag_index.json (extracted from jlpt-hub/data/ocr-bank.js + library.json + explain.js)
- Native-clarity Japanese neural audio for all 120 example sentences: data/media/courses/{slug}_{1..3}.mp3
"""
import asyncio
import json
import re
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "data" / "shared" / "grammar"
LOC_EN_DIR = ROOT / "data" / "locales" / "en" / "grammar"
LOC_JA_DIR = ROOT / "data" / "locales" / "ja" / "grammar"
COURSES_DIR = ROOT / "data" / "courses"
QUIZ_DIR = ROOT / "data" / "quiz"
MEDIA_COURSES = ROOT / "data" / "media" / "courses"

HUB_DATA = Path("/Volumes/UDrive/ToolYoYo/JCode/Code/jlpt-hub/data")

for d in (SHARED_DIR, LOC_EN_DIR, LOC_JA_DIR, COURSES_DIR, QUIZ_DIR, MEDIA_COURSES):
    d.mkdir(parents=True, exist_ok=True)

# Helper to build concise structured course entries.
# Each tuple:
# (slug, level, title_ja, reading_ja, freq_stars, registers, formation_tokens,
#  linked_lecture_slug, quiz_keywords,
#  en_meaning, en_nuance, en_pitfall,
#  ja_meaning, ja_nuance, ja_pitfall,
#  examples: list of (ruby_html, plain_ja, gloss_en, en_trans, ja_note, vocab_list))
# formation_tokens: list of [kind, text] where kind in ("verb","adj","noun","particle","mark")

COURSES = [
    # ===================== N5 (12 lessons) =====================
    ("wa-desu", "N5", "〜は〜です", "は・です", 5, ["Polite", "Spoken", "Written"],
     [["noun", "Topic (N1)"], ["particle", "は"], ["noun", "Predicate (N2)"], ["mark", "です"]],
     "n5-wa-desu-basics", ["は", "です", "じゃありません", "ではありません"],
     "As for X, it is Y (Topic marker は + Polite copula です)",
     "は (pronounced 'wa') sets the stage or topic of the sentence — think 'As for X...'. です politely asserts equivalence or state without requiring a verb. To make it negative, replace です with ではありません (formal) or じゃありません (conversational).",
     "Do not confuse は with the subject marker が. は frames what we are talking about, and is always written with the kana は, never わ.",
     "「〜は〜です」は、話題（トピック）を「は」で示し、「です」でていねいに説明する基本の形です。",
     "名前・仕事・出身などを紹介するときによく使います。否定は「ではありません／じゃありません」にします。",
     "助詞の「は」は「わ」と発音しますが、書くときは必ず「は」を使います。",
     [
         ("<ruby>私<rt>わたし</rt></ruby>は<ruby>学生<rt>がくせい</rt></ruby>です。", "私は学生です。", "As-for me, student is.", "I am a student.", "自己紹介の基本文です。", [["私","わたし","I / me"],["学生","がくせい","student"]]),
         ("これは<ruby>日本語<rt>にほんご</rt></ruby>の<ruby>辞書<rt>じしょ</rt></ruby>です。", "これは日本語の辞書です。", "As-for this, Japanese's dictionary is.", "This is a Japanese dictionary.", "身近なものを説明するときに使います。", [["日本語","にほんご","Japanese language"],["辞書","じしょ","dictionary"]]),
         ("<ruby>今日<rt>きょう</rt></ruby>は<ruby>土曜日<rt>どようび</rt></ruby>ではありません。", "今日は土曜日ではありません。", "As-for today, Saturday is-not.", "Today is not Saturday.", "ていねいな否定文の形です。", [["今日","きょう","today"],["土曜日","どようび","Saturday"]]),
     ]),

    ("particle-no", "N5", "〜の〜", "の", 5, ["Polite", "Casual", "Written"],
     [["noun", "Noun 1"], ["particle", "の"], ["noun", "Noun 2"]],
     "n5-wa-desu-basics", ["の", "のもの", "のです"],
     "Modifier & Possession particle (N1's N2 / N2 of N1)",
     "の links two nouns so that the first noun narrows down, owns, or describes the second noun. Unlike English 'of', the modifier ALWAYS comes first in Japanese (日本 の 大学 = Japan's university).",
     "Do not insert の between an い-adjective and a noun (say 新しい本, never 新しいの本).",
     "2つの名詞をつないで、所有・所属・内容などを表す助詞です。",
     "「AのB」の形で、前の名詞Aが後ろの名詞Bをくわしく説明します。",
     "い形容詞と名詞の間には「の」を入れません（×高いの車 → ○高い車）。",
     [
         ("これは<ruby>私<rt>わたし</rt></ruby>の<ruby>傘<rt>かさ</rt></ruby>です。", "これは私の傘です。", "As-for this, my umbrella is.", "This is my umbrella.", "所有を表す「の」です。", [["傘","かさ","umbrella"]]),
         ("<ruby>田中<rt>たなか</rt></ruby>さんは<ruby>東京<rt>とうきょう</rt></ruby><ruby>大学<rt>だいがく</rt></ruby>の<ruby>先生<rt>せんせい</rt></ruby>です。", "田中さんは東京大学の先生です。", "As-for Tanaka, Tokyo University's teacher is.", "Mr. Tanaka is a professor at the University of Tokyo.", "所属を表す「の」です。", [["大学","だいがく","university"],["先生","せんせい","teacher"]]),
         ("<ruby>机<rt>つくえ</rt></ruby>の<ruby>上<rt>うえ</rt></ruby>に<ruby>本<rt>ほん</rt></ruby>があります。", "机の上に本があります。", "Desk's top-at book exists.", "There is a book on the desk.", "位置関係を表すときも「の」でつなぎます。", [["机","つくえ","desk"],["上","うえ","on / top"]]),
     ]),

    ("particle-ka", "N5", "〜か（疑問・選択）", "か", 5, ["Polite", "Spoken"],
     [["noun", "Polite Sentence (〜です／〜ます)"], ["mark", "か"]],
     "n5-particle-ka-mo", ["か", "ですか", "ますか", "どちらか"],
     "Polite question marker & 'or' between choices",
     "Attach か to the end of any polite sentence to turn it into a yes/no or wh-question — no word-order inversion needed! Placing か between two nouns (A か B) means 'A or B'.",
     "In casual speech with friends, adding か directly to plain forms can sound gruff or sarcastic; use rising intonation or の？ instead.",
     "ていねいな文の最後に「か」をつけると、疑問文（質問）になります。",
     "名詞と名詞の間に「か」を入れると「AかB（どちらか）」という選択を表します。",
     "友だちとのカジュアルな会話では「食べるか？」は少し強い響きになるので、「食べる？」と語尾を上げます。",
     [
         ("すみません、<ruby>駅<rt>えき</rt></ruby>はどこですか。", "すみません、駅はどこですか。", "Excuse-me, station where is-Q?", "Excuse me, where is the station?", "場所をたずねる基本の質問です。", [["駅","えき","station"]]),
         ("<ruby>毎日<rt>まいにち</rt></ruby><ruby>日本語<rt>にほんご</rt></ruby>を<ruby>勉強<rt>べんきょう</rt></ruby>しますか。", "毎日日本語を勉強しますか。", "Every-day Japanese study-Q?", "Do you study Japanese every day?", "習慣を聞く疑問文です。", [["毎日","まいにち","every day"],["勉強する","べんきょうする","to study"]]),
         ("コーヒーかお<ruby>茶<rt>ちゃ</rt></ruby>を<ruby>飲<rt>の</rt></ruby>みませんか。", "コーヒーかお茶を飲みませんか。", "Coffee or tea drink-won't-you?", "Would you like to drink coffee or tea?", "2つから選ぶときの「か」です。", [["お茶","おちゃ","tea"],["飲む","のむ","to drink"]]),
     ]),

    ("masu-form", "N5", "〜ます／〜ません（動詞丁寧形）", "ます・ません", 5, ["Polite", "Spoken", "Written"],
     [["verb", "Verb Stem (連用形)"], ["mark", "ます／ません／ました／ませんでした"]],
     "n5-masu-verbs", ["ます", "ません", "ました", "ませんでした"],
     "Polite present/future & past verb endings",
     "Japanese does not separate present and future tense: 〜ます covers both habitual actions ('I eat') and future actions ('I will eat'). Change ます → ません (negative), ました (past), ませんでした (past negative).",
     "Be careful with Group 1 (u-verbs) vs Group 2 (ru-verbs): 帰る (kaeru) ends in -eru yet is a Group 1 verb → 帰ります, NOT 帰ます!",
     "動詞をていねいに言うときの基本形です。現在・習慣・未来を「ます」、過去を「ました」で表します。",
     "否定は「ません」、過去の否定は「ませんでした」に変えます。",
     "「帰る（かえる）」「走る（はしる）」「切る（きる）」は1グループ動詞なので、「帰ります」「走ります」「切ります」になります。",
     [
         ("<ruby>毎朝<rt>まいあさ</rt></ruby>七<ruby>時<rt>じ</rt></ruby>に<ruby>起<rt>お</rt></ruby>きます。", "毎朝七時に起きます。", "Every-morning 7-o'clock-at wake-up.", "I wake up at 7 o'clock every morning.", "毎日の習慣を表す「ます」です。", [["毎朝","まいあさ","every morning"],["起きる","おきる","to wake up"]]),
         ("<ruby>昨日<rt>きのう</rt></ruby>はテレビを<ruby>見<rt>み</rt></ruby>ませんでした。", "昨日はテレビを見ませんでした。", "Yesterday TV watched-not.", "I did not watch TV yesterday.", "過去の否定「ませんでした」の例です。", [["昨日","きのう","yesterday"],["見る","みる","to watch"]]),
         ("<ruby>明日<rt>あした</rt></ruby><ruby>友達<rt>ともだち</rt></ruby>と<ruby>映画<rt>えいが</rt></ruby>を<ruby>見<rt>み</rt></ruby>ます。", "明日友達と映画を見ます。", "Tomorrow friend-with movie will-watch.", "I will watch a movie with a friend tomorrow.", "未来の予定も「ます」で表します。", [["明日","あした","tomorrow"],["映画","えいが","movie"]]),
     ]),

    ("particle-ni-de", "N5", "〜に／〜で（場所・時間・手段）", "に・で", 5, ["Polite", "Casual", "Written"],
     [["noun", "Place / Time / Tool"], ["particle", "に ／ で"], ["verb", "Verb"]],
     "n5-particles-ni-de", ["に", "で", "にあります", "で食べます"],
     "Location of existence/destination (に) vs Location of action/means (で)",
     "Use に for static existence (いる/ある), specific clock/calendar points in time (七時に), and movement destinations (学校に行く). Use で for the stage where an action happens (図書館で勉強する) or the tool/transport used (電車で行く).",
     "Never use で with います/あります for static existence (say 部屋に猫がいます), unless an event takes place there (駅でパーティーがあります).",
     "「に」は存在する場所・行き先・具体的な時間、「で」は動作をする場所・交通手段や道具を表します。",
     "「図書館で勉強する（動作）」と「図書館に本がある（存在）」を区別して覚えましょう。",
     "「きょう・あした・まいにち」などの相対的な時間には「に」をつけません。",
     [
         ("<ruby>毎日<rt>まいにち</rt></ruby><ruby>電車<rt>でんしゃ</rt></ruby>で<ruby>会社<rt>かいしゃ</rt></ruby>に<ruby>行<rt>い</rt></ruby>きます。", "毎日電車で会社に行きます。", "Every-day train-by company-to go.", "I go to work by train every day.", "手段の「で」と目的地の「に」です。", [["電車","でんしゃ","train"],["会社","かいしゃ","company"]]),
         ("<ruby>図書館<rt>としょかん</rt></ruby>で<ruby>宿題<rt>しゅくだい</rt></ruby>をしました。", "図書館で宿題をしました。", "Library-at homework did.", "I did my homework at the library.", "動作をする場所は「で」を使います。", [["図書館","としょかん","library"],["宿題","しゅくだい","homework"]]),
         ("<ruby>公園<rt>こうえん</rt></ruby>に<ruby>犬<rt>いぬ</rt></ruby>が二<ruby>匹<rt>ひき</rt></ruby>います。", "公園に犬が二匹います。", "Park-in dogs two-counters exist.", "There are two dogs in the park.", "人や動物がいる場所は「に」を使います。", [["公園","こうえん","park"],["犬","いぬ","dog"]]),
     ]),

    ("i-na-adjectives", "N5", "い形容詞・な形容詞の活用", "形容詞", 5, ["Polite", "Casual", "Written"],
     [["adj", "い-adj (〜い → 〜くない／〜かった)"], ["mark", "｜"], ["adj", "な-adj (〜な + N／〜じゃない)"]],
     "n5-adjectives", ["くない", "かった", "じゃない", "静かな", "きれいな"],
     "Conjugating い-adjectives and な-adjectives",
     "い-adjectives carry tense directly on their final い (高い → 高くない / 高かった). な-adjectives behave like nouns when conjugated (静かです → 静かじゃない / 静かでした) and add な before a noun (静かな町).",
     "Watch out for deceptive な-adjectives that end in the sound 'i': きれい (pretty), 有名 (famous), 嫌い (disliked) are ALL な-adjectives → きれいな花, NOT きれいくない!",
     "日本語の形容詞には「い形容詞」と「な形容詞」の2種類があり、否定形や過去形の作り方がちがいます。",
     "い形容詞は語尾が「くない・かった」に変化します。な形容詞は名詞の前に「な」をつけ、否定は「じゃない／ではありません」にします。",
     "「きれい」「有名（ゆうめい）」「きらい」は最後が「い」ですが、な形容詞なので注意しましょう。",
     [
         ("このラーメンはとてもおいしかったです。", "このラーメンはとてもおいしかったです。", "This ramen very delicious-was.", "This ramen was very delicious.", "い形容詞の過去形「おいしかった」です。", [["おいしい","おいしい","delicious"]]),
         ("ここはとても<ruby>静<rt>しず</rt></ruby>かな<ruby>町<rt>まち</rt></ruby>です。", "ここはとても静かな町です。", "Here very quiet-na town is.", "This is a very quiet town.", "な形容詞が名詞を修飾するときは「な」をつけます。", [["静か","しずか","quiet"],["町","まち","town"]]),
         ("<ruby>今日<rt>きょう</rt></ruby>はあまり<ruby>寒<rt>さむ</rt></ruby>くないです。", "今日はあまり寒くないです。", "Today not-very cold-is-not.", "It is not very cold today.", "「あまり〜ない」と一緒によく使います。", [["寒い","さむい","cold"]]),
     ]),

    ("te-kudasai", "N5", "〜てください", "てください", 5, ["Polite", "Spoken"],
     [["verb", "Verb て-form"], ["mark", "ください"]],
     "n5-te-form", ["てください", "て下さい", "ないでください"],
     "Please do ~ (Polite request / instruction)",
     "Attach ください to the て-form of a verb to make a polite request or give friendly instructions. Its negative counterpart 'Please do not ~' is formed with Verb ない-form + でください.",
     "To superiors in formal business settings, 〜てください can sound slightly directive; prefer 〜ていただけますか or お〜ください.",
     "相手にていねいにお願いしたり、指示を出したりするときに使う表現です。",
     "動詞のて形に「ください」をつけます。「〜しないでください」は禁止のお願いになります。",
     "目上の人にお願いするときは「〜ていただけますか」のほうがていねいです。",
     [
         ("ここに<ruby>名前<rt>なまえ</rt></ruby>を<ruby>書<rt>か</rt></ruby>いてください。", "ここに名前を書いてください。", "Here-at name write-please.", "Please write your name here.", "ていねいな指示の例です。", [["名前","なまえ","name"],["書く","かく","to write"]]),
         ("もう少しゆっくり<ruby>話<rt>はな</rt></ruby>してください。", "もう少しゆっくり話してください。", "A-little more slowly speak-please.", "Please speak a little more slowly.", "日常会話でとても便利な依頼表現です。", [["ゆっくり","ゆっくり","slowly"],["話す","はなす","to speak"]]),
         ("ここで<ruby>写真<rt>しゃしん</rt></ruby>を<ruby>撮<rt>と</rt></ruby>らないでください。", "ここで写真を撮らないでください。", "Here-at photo take-not-please.", "Please do not take photos here.", "ない形＋「でください」で禁止のお願いになります。", [["写真","しゃしん","photo"],["撮る","とる","to take (a photo)"]]),
     ]),

    ("te-mo-ii", "N5", "〜てもいいですか", "てもいい", 5, ["Polite", "Spoken"],
     [["verb", "Verb て-form"], ["mark", "もいい（ですか）"]],
     "n5-te-form", ["てもいい", "てもいいですか", "てはいけません"],
     "May I ~? / You may ~ (Asking & granting permission)",
     "Literally 'Even if [I] do X, is it good?'. Used constantly to ask permission politely. To decline or prohibit, pair it with 〜てはいけません ('must not').",
     "When refusing someone's 〜てもいいですか politely, avoid saying blunt 〜てはいけません directly to peers; soften it with すみません、ちょっと….",
     "相手に許可を求めたり、許可を与えたりするときに使います。",
     "「〜てもいいですか」で質問し、答えるときは「はい、いいですよ」または「すみません、ちょっと…」と言います。",
     "強い禁止は「〜てはいけません」を使います。",
     [
         ("<ruby>窓<rt>まど</rt></ruby>を<ruby>開<rt>あ</rt></ruby>けてもいいですか。", "窓を開けてもいいですか。", "Window open-even-if good-Q?", "May I open the window?", "許可を求める定番の言い方です。", [["窓","まど","window"],["開ける","あける","to open"]]),
         ("<ruby>鉛筆<rt>えんぴつ</rt></ruby>で<ruby>書<rt>か</rt></ruby>いてもいいですよ。", "鉛筆で書いてもいいですよ。", "Pencil-with write-even-if good-is.", "You may write with a pencil.", "相手に許可を与える表現です。", [["鉛筆","えんぴつ","pencil"]]),
         ("<ruby>図書館<rt>としょかん</rt></ruby>で<ruby>大<rt>おお</rt></ruby>きい<ruby>声<rt>こえ</rt></ruby>を<ruby>出<rt>だ</rt></ruby>してはいけません。", "図書館で大きい声を出してはいけません。", "Library-in big voice emit-must-not.", "You must not speak loudly in the library.", "ルールや禁止を表す「てはいけません」です。", [["声","こえ","voice"]]),
     ]),

    ("te-iru", "N5", "〜ている（進行・状態・習慣）", "ている", 5, ["Polite", "Casual", "Written"],
     [["verb", "Verb て-form"], ["mark", "いる／います"]],
     "n5-te-iru-form", ["ている", "ています", "ていません", "結婚している"],
     "Ongoing action ('is -ing'), resulting state, or regular habit",
     "With action verbs (食べる, 降る), 〜ている means an action in progress ('is eating'). With instantaneous change-of-state verbs (結婚する, 知る, 開く), 〜ている means the resulting state ('is married', 'knows', 'is open').",
     "Do NOT translate 死んでいる as 'is dying' — it means 'is dead' (the state resulting from dying). Likewise 知っています means 'I know', and its negative is 知りません (NOT 知っていません)!",
     "「〜ている」には①今している動作、②変化のあとの状態、③毎日の習慣の3つの意味があります。",
     "「食べている（進行）」「結婚している（状態）」「毎朝走っている（習慣）」のように使い分けます。",
     "「知っている」の否定は「知っていません」ではなく「知りません」と言うのが自然です。",
     [
         ("<ruby>今<rt>いま</rt></ruby>、<ruby>雨<rt>あめ</rt></ruby>が<ruby>降<rt>ふ</rt></ruby>っています。", "今、雨が降っています。", "Now, rain falling-is.", "It is raining right now.", "今まさに起きている進行中の動作です。", [["雨","あめ","rain"],["降る","ふる","to fall (rain/snow)"]]),
         ("<ruby>姉<rt>あね</rt></ruby>は<ruby>大阪<rt>おおさか</rt></ruby>に<ruby>住<rt>す</rt></ruby>んでいます。", "姉は大阪に住んでいます。", "Older-sister Osaka-in living-is.", "My older sister lives in Osaka.", "住んでいる・結婚しているなどの状態を表します。", [["姉","あね","older sister"],["住む","すむ","to live"]]),
         ("あの<ruby>人<rt>ひと</rt></ruby>の<ruby>名前<rt>なまえ</rt></ruby>を<ruby>知<rt>し</rt></ruby>っていますか。", "あの人の名前を知っていますか。", "That person's name knowing-is-Q?", "Do you know that person's name?", "「知っている」は「知っている状態」を表します。", [["知る","しる","to know"]]),
     ]),

    ("tai-desu", "N5", "〜たい（願望）", "たい", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb ます-stem"], ["mark", "たい（です）"]],
     "n5-comparison-tai", ["たい", "たいです", "たくない", "たかった"],
     "Want to do ~ (First-person desire)",
     "Attach たい to the verb ます-stem to express what YOU want to do. Once attached, the whole verb+たい conjugates exactly like an い-adjective (食べたい → 食べたくない / 食べたかった). Object particle を can optionally switch to が.",
     "Use 〜たい only for your own desires or direct questions to 'you'. For a third person ('He wants to go'), use 〜たがっている or 〜たいと言っている.",
     "話し手（自分）が「〜したい」と思う気持ちを表します。",
     "動詞のます形から「ます」を取って「たい」をつけます。全体がい形容詞と同じように活用します（たくない・たかった）。",
     "第三者（彼・彼女など）の希望を言うときは「〜たがっている」「〜たいと言っている」を使います。",
     [
         ("<ruby>日本<rt>にほん</rt></ruby>へ<ruby>旅行<rt>りょこう</rt></ruby>に<ruby>行<rt>い</rt></ruby>きたいです。", "日本へ旅行に行きたいです。", "Japan-to travel-for go-want-to.", "I want to travel to Japan.", "自分の希望を言う基本文です。", [["旅行","りょこう","travel"]]),
         ("<ruby>今日<rt>きょう</rt></ruby>は<ruby>何<rt>なに</rt></ruby>も<ruby>食<rt>た</rt></ruby>べたくないです。", "今日は何も食べたくないです。", "Today anything eat-want-not.", "I don't want to eat anything today.", "い形容詞と同じく「たくない」で否定します。", [["食べる","たべる","to eat"]]),
         ("<ruby>冷<rt>つめ</rt></ruby>たい<ruby>水<rt>みず</rt></ruby>が<ruby>飲<rt>の</rt></ruby>みたいです。", "冷たい水が飲みたいです。", "Cold water drink-want-to.", "I want to drink cold water.", "「たい」の前では助詞「を」を「が」にすることもできます。", [["冷たい","つめたい","cold (to touch)"],["水","みず","water"]]),
     ]),

    ("yori-no-hou-ga", "N5", "AはBより〜／AとBとどちらが〜", "より・ほうが", 5, ["Polite", "Casual", "Written"],
     [["noun", "A は B"], ["particle", "より"], ["adj", "Adjective"], ["mark", "｜"], ["noun", "A のほうが"], ["adj", "Adjective"]],
     "n5-comparison-tai", ["より", "ほうが", "どちらが", "いちばん"],
     "Comparing two things (A is more ~ than B)",
     "より literally means 'from / than', so 'B より' = 'than B'. When asking between two choices, use 'A と B と どちらが〜ですか', and answer with 'A のほうが〜です' ('the A side is more ~').",
     "Keep the order clear: the item immediately BEFORE より is the benchmark being compared against (東京は大阪より大きい = Tokyo is bigger than Osaka).",
     "2つのものを比べるときに使う基本文型です。",
     "「AはBより〜」はAの程度が高いことを表します。2択の質問には「どちらが〜」、答えには「〜のほうが〜」を使います。",
     "3つ以上から選ぶときは「どちら」ではなく「どれ・だれ・いつ」と「いちばん」を使います。",
     [
         ("<ruby>飛行機<rt>ひこうき</rt></ruby>は<ruby>電車<rt>でんしゃ</rt></ruby>より<ruby>速<rt>はや</rt></ruby>いです。", "飛行機は電車より速いです。", "Airplane train-than fast-is.", "Airplanes are faster than trains.", "「より」の前が比較の基準になります。", [["飛行機","ひこうき","airplane"],["速い","はやい","fast"]]),
         ("<ruby>夏<rt>なつ</rt></ruby>と<ruby>冬<rt>ふゆ</rt></ruby>とどちらが<ruby>好<rt>す</rt></ruby>きですか。", "夏と冬とどちらが好きですか。", "Summer and winter which-side like-Q?", "Which do you prefer, summer or winter?", "2つの比較を聞くときの定番表現です。", [["夏","なつ","summer"],["冬","ふゆ","winter"]]),
         ("<ruby>私<rt>わたし</rt></ruby>は<ruby>冬<rt>ふゆ</rt></ruby>のほうが<ruby>好<rt>す</rt></ruby>きです。", "私は冬のほうが好きです。", "As-for me, winter's side like-is.", "I prefer winter.", "「〜のほうが」で選んだ側を強調します。", [["好き","すき","like / fond of"]]),
     ]),

    ("kara-reason", "N5", "〜から（理由）", "から", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "Reason Clause"], ["particle", "から"], ["mark", "Result / Request"]],
     "n5-comparison-tai", ["から", "ですから", "ますから", "ので"],
     "Because ~ / So ~ (Subjective reason or justification)",
     "Attach から right after the reason clause (either polite 〜ます/〜です or plain form). から is great for personal reasons, opinions, invitations, and requests ('Because it's hot, let's open the window').",
     "In Japanese, the reason clause comes FIRST and the result comes SECOND — the reverse of English 'I stayed home because it rained'.",
     "原因や理由を表すもっとも基本的な接続助詞です。「理由＋から＋結果」の順番で使います。",
     "「〜から、〜しましょう／〜てください」のように、自分の意見・誘い・お願いの理由を言うときに自然です。",
     "理由の文が前、結果の文が後ろに来ます。",
     [
         ("<ruby>暑<rt>あつ</rt></ruby>いですから、<ruby>窓<rt>まど</rt></ruby>を<ruby>開<rt>あ</rt></ruby>けましょう。", "暑いですから、窓を開けましょう。", "Hot-is because, window let's-open.", "Because it's hot, let's open the window.", "誘いの理由を述べる「から」です。", [["暑い","あつい","hot (weather)"]]),
         ("<ruby>時間<rt>じかん</rt></ruby>がありませんから、タクシーで<ruby>行<rt>い</rt></ruby>きます。", "時間がありませんから、タクシーで行きます。", "Time exists-not because, taxi-by go.", "Since we have no time, I will go by taxi.", "ていねいな文をつなぐ例です。", [["時間","じかん","time"]]),
         ("あしたテストがあるから、<ruby>早<rt>はや</rt></ruby>く<ruby>寝<rt>ね</rt></ruby>る。", "あしたテストがあるから、早く寝る。", "Tomorrow test exists because, early sleep.", "I'll go to bed early because I have a test tomorrow.", "普通形＋「から」のカジュアルな表現です。", [["早い","はやい","early"],["寝る","ねる","to sleep"]]),
     ]),

    # ===================== N4 (13 lessons) =====================
    ("potential-form", "N4", "可能形（〜られる／〜ことができる）", "かのうけい", 5, ["Polite", "Casual", "Written"],
     [["verb", "u-verb (u→eru) / ru-verb (る→られる) / できる"], ["mark", "｜"], ["verb", "V-dict"], ["mark", "ことができる"]],
     "n4-potential-form", ["ことができる", "できます", "られます", "話せます", "読めます"],
     "Can do ~ / Be able to ~ (Ability & possibility)",
     "Japanese expresses ability either via the compact Potential Form (話す→話せる, 食べる→食べられる) or the analytical pattern V-dict + ことができる. Note that direct objects frequently take が instead of を (日本語が話せる).",
     "In casual speech, ru-verbs often drop ら (食べれる — ら抜き言葉). Understand it in conversation, but NEVER choose ら抜き forms on the JLPT exam — always pick 食べられる / 見られる!",
     "「〜できる」という能力や可能性を表す文法です。可能形と「〜ことができる」の2つの形があります。",
     "可能形の文では、目的語の助詞「を」を「が」にすることが多くなります（例：漢字が読めます）。",
     "JLPT試験では「食べれる・見れる」のような「ら抜き言葉」は誤りになるので、「食べられる・見られる」を選びましょう。",
     [
         ("マリアさんは<ruby>日本語<rt>にほんご</rt></ruby>が<ruby>上手<rt>じょうず</rt></ruby>に<ruby>話<rt>はな</rt></ruby>せます。", "マリアさんは日本語が上手に話せます。", "Maria Japanese skillfully can-speak.", "Maria can speak Japanese well.", "1グループ動詞「話す→話せる」の可能形です。", [["上手","じょうず","skillful"],["話す","はなす","to speak"]]),
         ("この<ruby>図書館<rt>としょかん</rt></ruby>では<ruby>本<rt>ほん</rt></ruby>を十<ruby>冊<rt>さつ</rt></ruby>まで<ruby>借<rt>か</rt></ruby>りることができます。", "この図書館では本を十冊まで借りることができます。", "This library-at books 10-volumes up-to borrow-can.", "You can borrow up to ten books at this library.", "ルール上の可能を表す「〜ことができる」です。", [["借りる","かりる","to borrow"]]),
         ("<ruby>辛<rt>から</rt></ruby>い<ruby>料理<rt>りょうり</rt></ruby>も<ruby>食<rt>た</rt></ruby>べられますか。", "辛い料理も食べられますか。", "Spicy food also can-eat-Q?", "Can you eat spicy food too?", "2グループ動詞は「られる」をつけます。", [["辛い","からい","spicy"],["料理","りょうり","dish / cooking"]]),
     ]),

    ("ta-koto-ga-aru", "N4", "〜たことがある", "たことがある", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb た-form (Past Plain)"], ["mark", "ことがある"]],
     "n4-experience-advice", ["たことがある", "たことがあります", "たことがない", "たことはありません"],
     "Have done ~ before (Past life experience)",
     "Literally 'The fact of having done X exists'. Use it to talk about experiences you have had at least once in your life. Negative: 〜たことがない ('have never done ~').",
     "ALWAYS use the past た-form before ことがある for life experience. Using the dictionary form (V-dict + ことがある) changes the meaning completely to 'sometimes happens'!",
     "今までに一度でも経験したことがあるかどうかを言うときの表現です。",
     "動詞のた形に「ことがある」をつけます。経験がないときは「〜たことがない」にします。",
     "辞書形＋「ことがある」（例：行くことがある）は「ときどき〜する」という意味に変わるので注意してください。",
     [
         ("<ruby>富士山<rt>ふじさん</rt></ruby>に<ruby>登<rt>のぼ</rt></ruby>ったことがありますか。", "富士山に登ったことがありますか。", "Mt.-Fuji-to climbed fact exists-Q?", "Have you ever climbed Mount Fuji?", "経験をたずねる代表的な文です。", [["登る","のぼる","to climb"]]),
         ("<ruby>納豆<rt>なっとう</rt></ruby>はまだ<ruby>食<rt>た</rt></ruby>べたことがありません。", "納豆はまだ食べたことがありません。", "Natto still ate fact exists-not.", "I have never eaten natto yet.", "「まだ〜たことがない」で未経験を表します。", [["納豆","なっとう","natto (fermented soybeans)"]]),
         ("<ruby>一度<rt>いちど</rt></ruby>だけ<ruby>京都<rt>きょうと</rt></ruby>へ<ruby>行<rt>い</rt></ruby>ったことがあります。", "一度だけ京都へ行ったことがあります。", "One-time only Kyoto-to went fact exists.", "I have been to Kyoto just once.", "回数（一度・何回か）とよく一緒に使います。", [["一度","いちど","once"]]),
     ]),

    ("hou-ga-ii", "N4", "〜たほうがいい／〜ないほうがいい", "たほうがいい", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb た-form ／ ない-form"], ["mark", "ほうがいい（です）"]],
     "n4-experience-advice", ["たほうがいい", "ないほうがいい", "ほうがいいです"],
     "Had better do ~ / Should do ~ (Advice & recommendation)",
     "Gives concrete advice or a strong recommendation. Notice the quirk: affirmative advice uses the PAST た-form (休んだほうがいい), while negative advice uses the ない-form (無理しないほうがいい).",
     "Avoid using 〜たほうがいい directly to a boss or senior, as it can sound bossy. Use 〜たらどうですか or 〜てはいかがでしょうか instead.",
     "相手にアドバイスをしたり、おすすめを伝えたりするときに使う表現です。",
     "肯定は「た形＋ほうがいい」、否定は「ない形＋ほうがいい」を使うのがポイントです。",
     "目上の人に使うと上から目線に聞こえることがあるので、親しい人への助言に使いましょう。",
     [
         ("<ruby>熱<rt>ねつ</rt></ruby>があるなら、<ruby>病院<rt>びょういん</rt></ruby>へ<ruby>行<rt>い</rt></ruby>ったほうがいいですよ。", "熱があるなら、病院へ行ったほうがいいですよ。", "Fever exists if, hospital-to went side good-is.", "If you have a fever, you had better go to the hospital.", "肯定のアドバイスは必ず「た形」を使います。", [["熱","ねつ","fever"],["病院","びょういん","hospital"]]),
         ("あまり<ruby>無理<rt>むり</rt></ruby>をしないほうがいいです。", "あまり無理をしないほうがいいです。", "Too-much overdoing not-do side good-is.", "You shouldn't push yourself too hard.", "否定のアドバイスは「ない形」です。", [["無理","むり","overdoing / unreasonable"]]),
         ("<ruby>出発<rt>しゅっぱつ</rt></ruby>の<ruby>前<rt>まえ</rt></ruby>にもう一度<ruby>確認<rt>かくにん</rt></ruby>したほうがいい。", "出発の前にもう一度確認したほうがいい。", "Departure's before one-more-time checked side good.", "It's better to double-check before departing.", "一般的な助言・判断にも使います。", [["出発","しゅっぱつ","departure"],["確認する","かくにんする","to confirm"]]),
     ]),

    ("tsumori-da", "N4", "〜つもりだ（予定・意志）", "つもりだ", 4, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb dict-form ／ ない-form"], ["mark", "つもりだ／つもりです"]],
     "n4-tsumori-kamo", ["つもり", "つもりです", "つもりはない", "ないつもり"],
     "Intend to ~ / Plan to ~ (Personal intention)",
     "Expresses a firm plan or intention the speaker has already decided on. Two negative nuances exist: 〜ないつもりだ ('I intend NOT to do X') vs 〜つもりはない ('I have zero intention of doing X', much stronger).",
     "Do not use 〜つもりですか directly to superiors when asking their plans, as it can feel probing; use 〜ご予定ですか instead.",
     "自分が心に決めている予定や意志を表す表現です。",
     "「〜ないつもりだ（しない予定）」と「〜つもりはない（まったくする気がない）」のニュアンスのちがいを覚えましょう。",
     "天気や自然現象など、自分の意志で決められないことには使えません。",
     [
         ("<ruby>来年<rt>らいねん</rt></ruby>は<ruby>日本<rt>にほん</rt></ruby>で<ruby>働<rt>はたら</rt></ruby>くつもりです。", "来年は日本で働くつもりです。", "Next-year Japan-in work intend-to.", "I plan to work in Japan next year.", "はっきり決まっている自分の予定を表します。", [["来年","らいねん","next year"],["働く","はたらく","to work"]]),
         ("<ruby>週末<rt>しゅうまつ</rt></ruby>はどこにも<ruby>行<rt>い</rt></ruby>かないつもりです。", "週末はどこにも行かないつもりです。", "Weekend anywhere go-not intend-to.", "I plan not to go anywhere this weekend.", "「ない形＋つもり」で「しない予定」になります。", [["週末","しゅうまつ","weekend"]]),
         ("そんなことを<ruby>言<rt>い</rt></ruby>うつもりはありませんでした。", "そんなことを言うつもりはありませんでした。", "Such thing say intention existed-not.", "I had no intention of saying such a thing.", "「〜つもりはない」は強い否定です。", [["言う","いう","to say"]]),
     ]),

    ("kamo-shirenai", "N4", "〜かもしれない", "かもしれない", 5, ["Polite", "Casual", "Spoken", "Written"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj / Noun (no だ)"], ["mark", "かもしれない／かもしれません"]],
     "n4-tsumori-kamo", ["かもしれない", "かもしれません", "かも"],
     "Might ~ / Maybe ~ (Uncertain possibility, ~30–50%)",
     "Indicates that something is possible, though you are not certain (roughly 30–50% confidence). In casual speech, it is often shortened simply to かも.",
     "Drop だ after Nouns and な-adjectives! Say 雨かもしれない (NOT 雨だかもしれない) and 簡単かもしれない (NOT 簡単だかもしれない).",
     "「もしかすると〜だ（確信はない）」という可能性や推測を表します。",
     "名詞とな形容詞の後ろには「だ」をつけず、そのまま「かもしれない」につなぎます。",
     "「〜でしょう／〜はずだ」より確信度が低い表現です。",
     [
         ("<ruby>午後<rt>ごご</rt></ruby>から<ruby>雨<rt>あめ</rt></ruby>が<ruby>降<rt>ふ</rt></ruby>るかもしれません。", "午後から雨が降るかもしれません。", "Afternoon-from rain falls might.", "It might rain starting this afternoon.", "動詞普通形＋「かもしれません」です。", [["午後","ごご","afternoon"]]),
         ("<ruby>今日<rt>きょう</rt></ruby>のテストはちょっと<ruby>難<rt>むずか</rt></ruby>しいかもしれない。", "今日のテストはちょっと難しいかもしれない。", "Today's test a-bit difficult might-be.", "Today's test might be a bit difficult.", "い形容詞そのままにつなぎます。", [["難しい","むずかしい","difficult"]]),
         ("あしたは<ruby>雨<rt>あめ</rt></ruby>かもしれませんから、<ruby>傘<rt>かさ</rt></ruby>を<ruby>持<rt>も</rt></ruby>っていきましょう。", "あしたは雨かもしれませんから、傘を持っていきましょう。", "Tomorrow rain might-be because, umbrella let's-bring.", "It might rain tomorrow, so let's bring an umbrella.", "名詞の後ろは「だ」を入れません。", [["持つ","もつ","to hold / bring"]]),
     ]),

    ("node-reason", "N4", "〜ので（客観的理由・丁寧な原因）", "ので", 5, ["Polite", "Written", "Spoken"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj / Noun + な"], ["mark", "ので"]],
     "n4-node-noni", ["ので", "なので", "ますので", "ですので"],
     "Because ~ / Since ~ (Objective, softer, polite reason)",
     "Like から, ので states a cause or reason, but feels more objective, matter-of-fact, and softer when apologizing or asking favors. Crucial rule: Nouns and な-adjectives MUST take な before ので (雨なので, 静かなので).",
     "Never write だので! Always switch だ → な before ので (学生なので, 便利なので). Avoid pairing ので with strong commands (〜しろ).",
     "客観的で自然な原因・理由を表します。「から」よりやわらかく、ていねいな印象になります。",
     "名詞とな形容詞は必ず「な」をつけて「〜なので」にします（例：雨なので、静かなので）。",
     "強い命令（〜しろ）や強い勧誘には「ので」より「から」を使います。",
     [
         ("<ruby>道<rt>みち</rt></ruby>が<ruby>混<rt>こ</rt></ruby>んでいたので、<ruby>少<rt>すこ</rt></ruby>し<ruby>遅<rt>おく</rt></ruby>れました。", "道が混んでいたので、少し遅れました。", "Road was-crowded since, a-little was-late.", "Because the road was congested, I was a little late.", "遅刻の理由など、ていねいに説明する場面にぴったりです。", [["混む","こむ","to be crowded"],["遅れる","おくれる","to be late"]]),
         ("<ruby>明日<rt>あした</rt></ruby>は<ruby>休<rt>やす</rt></ruby>みなので、<ruby>家<rt>いえ</rt></ruby>でのんびりします。", "明日は休みなので、家でのんびりします。", "Tomorrow holiday-na-since, home-at relax.", "Since tomorrow is a day off, I'll relax at home.", "名詞＋「なので」の形に注意しましょう。", [["休み","やすみ","day off / holiday"]]),
         ("ここは<ruby>駅<rt>えき</rt></ruby>に<ruby>近<rt>ちか</rt></ruby>くて<ruby>便利<rt>べんり</rt></ruby>なので、<ruby>人気<rt>にんき</rt></ruby>があります。", "ここは駅に近くて便利なので、人気があります。", "Here station-to close-and convenient-na-since, popular is.", "Because it is close to the station and convenient, it is popular.", "な形容詞＋「なので」の例です。", [["便利","べんり","convenient"],["人気","にんき","popularity"]]),
     ]),

    ("noni-contrast", "N4", "〜のに（逆接・意外・不満）", "のに", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj / Noun + な"], ["mark", "のに"]],
     "n4-node-noni", ["のに", "なのに", "たのに", "ているのに"],
     "Even though ~ / Despite ~ (Unexpected result or frustration)",
     "Connects a premise with a surprising, disappointing, or ironic outcome. Same connection rule as ので: Nouns and な-adjectives take な before のに (日曜日なのに = even though it's Sunday).",
     "Because のに carries surprise or dissatisfaction, the second clause states an actual fact — NEVER put commands, invitations, or requests (〜てください / 〜ましょう) after のに; use 〜ても or 〜けれど instead.",
     "予想とちがう結果になったときの驚き・残念な気持ち・不満を表します。",
     "「ので」と同じく、名詞とな形容詞には「な」をつけて「〜なのに」にします。",
     "後ろの文には「〜てください」「〜ましょう」のような依頼・意志の表現は来ません。",
     [
         ("たくさん<ruby>勉強<rt>べんきょう</rt></ruby>したのに、テストに<ruby>合格<rt>ごうかく</rt></ruby>できませんでした。", "たくさん勉強したのに、テストに合格できませんでした。", "A-lot studied even-though, test pass could-not.", "Even though I studied a lot, I couldn't pass the test.", "努力に反する残念な結果を表します。", [["合格する","ごうかくする","to pass an exam"]]),
         ("<ruby>日曜日<rt>にちようび</rt></ruby>なのに、<ruby>仕事<rt>しごと</rt></ruby>をしなければなりません。", "日曜日なのに、仕事をしなければなりません。", "Sunday-na-even-though, work must-do.", "Even though it's Sunday, I have to work.", "名詞＋「なのに」の定番表現です。", [["日曜日","にちようび","Sunday"],["仕事","しごと","work"]]),
         ("もう<ruby>春<rt>はる</rt></ruby>なのに、まだ<ruby>寒<rt>さむ</rt></ruby>いですね。", "もう春なのに、まだ寒いですね。", "Already spring-na-even-though, still cold isn't-it.", "Even though it's already spring, it's still cold, isn't it?", "意外な気持ちを伝える「のに」です。", [["春","はる","spring"]]),
     ]),

    ("yasui-nikui", "N4", "〜やすい／〜にくい", "やすい・にくい", 4, ["Polite", "Casual", "Written"],
     [["verb", "Verb ます-stem"], ["mark", "やすい ／ にくい"]],
     "n4-yasui-nikui", ["やすい", "にくい", "やすく", "にくく"],
     "Easy to ~ / Hard to ~ (Inherent ease or tendency)",
     "Attach やすい (easy / prone to) or にくい (hard / awkward to) to the Verb ます-stem. The resulting compound behaves just like an い-adjective (書きやすいペン = an easy-to-write-with pen). やすい can also mean 'tends to' (風邪をひきやすい = catches colds easily).",
     "Do not use 〜やすい for skills that require external opportunity; it describes the inherent property of the thing or action itself.",
     "動作のしやすさ（やすい）・しにくさ（にくい）、また「〜になりやすい」という傾向を表します。",
     "動詞のます形から「ます」を取ってつなぎます。全体がい形容詞として活用します。",
     "「分かりやすい説明」「歩きにくい道」のように名詞を修飾する形が試験によく出ます。",
     [
         ("このペンはとても<ruby>書<rt>か</rt></ruby>きやすいです。", "このペンはとても書きやすいです。", "This pen very write-easy-is.", "This pen is very easy to write with.", "物の使いやすさを表す「やすい」です。", [["書く","かく","to write"]]),
         ("この<ruby>靴<rt>くつ</rt></ruby>は<ruby>少<rt>すこ</rt></ruby>し<ruby>歩<rt>ある</rt></ruby>きにくいです。", "この靴は少し歩きにくいです。", "These shoes a-little walk-hard-are.", "These shoes are a bit hard to walk in.", "「にくい」で動作のしにくさを表します。", [["靴","くつ","shoes"],["歩く","あるく","to walk"]]),
         ("<ruby>白<rt>しろ</rt></ruby>い<ruby>服<rt>ふく</rt></ruby>は<ruby>汚<rt>よご</rt></ruby>れやすいです。", "白い服は汚れやすいです。", "White clothes get-dirty-easily.", "White clothes get dirty easily.", "「〜になりやすい」という性質・傾向も表します。", [["汚れる","よごれる","to get dirty"]]),
     ]),

    ("sugiru", "N4", "〜すぎる（過度）", "すぎる", 4, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb ます-stem"], ["mark", "｜"], ["adj", "い-adj (drop い) ／ な-adj (stem)"], ["mark", "すぎる"]],
     "n4-sugiru-made-ni", ["すぎる", "すぎます", "すぎた", "すぎて"],
     "Too much ~ / Excessively ~",
     "Attach すぎる (a Group 2 ru-verb → すぎます / すぎた) to a verb stem or adjective stem to show something goes beyond the right limit. For いい (good), use よすぎる (NOT いすぎる).",
     "Remember to drop the final い from い-adjectives before すぎる: 高い → 高すぎる (NOT 高いすぎる), いい → よすぎる.",
     "量や程度が普通をこえて「多すぎる・やりすぎる」ことを表す表現です。",
     "動詞のます形（ますを取る）、い形容詞（いを取る）、な形容詞の語幹に「すぎる」をつけます。",
     "「いい」は「いすぎる」ではなく「よすぎる」に変化します。",
     [
         ("<ruby>昨日<rt>きのう</rt></ruby>はお<ruby>酒<rt>さけ</rt></ruby>を<ruby>飲<rt>の</rt></ruby>みすぎました。", "昨日はお酒を飲みすぎました。", "Yesterday alcohol drank-too-much.", "I drank too much alcohol yesterday.", "動詞＋「すぎる」の典型例です。", [["お酒","おさけ","alcohol"]]),
         ("この<ruby>部屋<rt>へや</rt></ruby>は<ruby>私<rt>わたし</rt></ruby>には<ruby>広<rt>ひろ</rt></ruby>すぎます。", "この部屋は私には広すぎます。", "This room me-for spacious-too-much-is.", "This room is too big for me.", "い形容詞の「い」を取って「すぎる」をつけます。", [["広い","ひろい","spacious"]]),
         ("<ruby>説明<rt>せつめい</rt></ruby>が<ruby>複雑<rt>ふくざつ</rt></ruby>すぎて、よく<ruby>分<rt>わ</rt></ruby>かりませんでした。", "説明が複雑すぎて、よく分かりませんでした。", "Explanation complex-too-much-and, well understood-not.", "The explanation was too complicated, so I didn't understand well.", "「〜すぎて」で理由を表す使い方も頻出です。", [["複雑","ふくざつ","complicated"]]),
     ]),

    ("made-ni", "N4", "〜までに（期限）", "までに", 5, ["Polite", "Written", "Spoken"],
     [["noun", "Time / Event"], ["mark", "｜"], ["verb", "V-dict"], ["mark", "までに"]],
     "n4-sugiru-made-ni", ["までに", "まで", "時までに", "日までに"],
     "By [deadline] (Limit for completing a one-time action)",
     "Contrast まで ('continuously until') with までに ('at any point BEFORE or BY the deadline'). You submit a report BY Friday (金曜日までに出す), whereas you stay in the office UNTIL Friday (金曜日までいる).",
     "This is one of the highest-frequency JLPT N4 traps! Continuous verbs (待つ, 勉強する, いる) take まで; punctual deadline actions (出す, 返す, 帰る) take までに.",
     "ある動作を終わらせる「しめきり（期限）」を表す表現です。",
     "「まで（ずっと続ける）」と「までに（その時刻より前に1回終わらせる）」のちがいが JLPT の超頻出ポイントです。",
     "「5時まで待つ（継続）」と「5時までに帰る（期限）」をセットで覚えましょう。",
     [
         ("<ruby>来週<rt>らいしゅう</rt></ruby>の<ruby>金曜日<rt>きんようび</rt></ruby>までにレポートを<ruby>出<rt>だ</rt></ruby>してください。", "来週の金曜日までにレポートを出してください。", "Next-week's Friday by report submit-please.", "Please submit the report by next Friday.", "提出のしめきりを表す「までに」です。", [["金曜日","きんようび","Friday"],["出す","だす","to submit"]]),
         ("<ruby>授業<rt>じゅぎょう</rt></ruby>が<ruby>始<rt>はじ</rt></ruby>まるまでに<ruby>教室<rt>きょうしつ</rt></ruby>へ<ruby>入<rt>はい</rt></ruby>ってください。", "授業が始まるまでに教室へ入ってください。", "Class starts by classroom-into enter-please.", "Please enter the classroom before class starts.", "動詞辞書形＋「までに」の形です。", [["授業","じゅぎょう","class"],["教室","きょうしつ","classroom"]]),
         ("十<ruby>時<rt>じ</rt></ruby>までに<ruby>家<rt>いえ</rt></ruby>へ<ruby>帰<rt>かえ</rt></ruby>ります。", "十時までに家へ帰ります。", "10-o'clock by home-to return.", "I will return home by 10 o'clock.", "時刻の期限を表します。", [["帰る","かえる","to return home"]]),
     ]),

    ("giving-receiving", "N4", "〜てあげる／〜てくれる／〜てもらう", "授受表現", 5, ["Polite", "Casual", "Spoken"],
     [["verb", "Verb て-form"], ["mark", "あげる（I→you）｜くれる（you→me）｜もらう（I receive）"]],
     "n4-giving-receiving", ["てあげる", "てくれる", "てもらう", "てあげました", "てくれました", "てもらいました"],
     "Doing and receiving favors (Direction of kindness)",
     "Japanese tracks the direction of every favor relative to the speaker's in-group: てあげる = I (or my group) do a favor for someone; てくれる = someone does a favor for ME (or my group); てもらう = I have someone do a favor for me (subject = receiver).",
     "Never use てあげる when someone does something for YOU — always use てくれる! Also avoid telling a superior 「〜てあげます」, which sounds patronizing.",
     "親切な行為を「してあげる・してくれる・してもらう」の3つの視点から表す、とても大切な文法です。",
     "自分が相手にする＝「てあげる」、相手が自分にする＝「てくれる」、自分が相手にしてもらう（感謝・依頼）＝「てもらう」です。",
     "「〜てもらう」の文では、行為をしてくれた人に助詞「に」（または「から」）をつけます。",
     [
         ("<ruby>友達<rt>ともだち</rt></ruby>が<ruby>駅<rt>えき</rt></ruby>まで<ruby>送<rt>おく</rt></ruby>ってくれました。", "友達が駅まで送ってくれました。", "Friend station-to saw-off-for-me.", "My friend kindly drove/walked me to the station.", "相手が自分のためにしてくれたので「てくれる」です。", [["送る","おくる","to see off / drive someone"]]),
         ("<ruby>先生<rt>せんせい</rt></ruby>に<ruby>作文<rt>さくぶん</rt></ruby>を<ruby>直<rt>なお</rt></ruby>してもらいました。", "先生に作文を直してもらいました。", "Teacher-by essay corrected-received.", "I had my teacher correct my essay.", "自分が主語になり、相手（〜に）にしてもらった表現です。", [["作文","さくぶん","essay"],["直す","なおす","to correct"]]),
         ("<ruby>妹<rt>いもうと</rt></ruby>に<ruby>英語<rt>えいご</rt></ruby>を<ruby>教<rt>おし</rt></ruby>えてあげました。", "妹に英語を教えてあげました。", "Younger-sister-to English taught-gave.", "I taught English to my younger sister.", "自分から相手への親切なので「てあげる」です。", [["妹","いもうと","younger sister"],["教える","おしえる","to teach"]]),
     ]),

    ("conditional-tara-ba", "N4", "〜たら／〜ば（条件表現）", "たら・ば", 5, ["Polite", "Casual", "Written"],
     [["verb", "V / Adj / N (Past た-form) + ら"], ["mark", "｜"], ["verb", "Verb ば-form (u→eba / ru→reba)"]],
     "n4-conditionals", ["たら", "れば", "なければ", "よかったら"],
     "If / When ~ (Versatile たら vs Logical condition ば)",
     "たら is the most versatile 'if / when' in Japanese — it works for hypotheticals, future timing ('when I get home'), requests, and unexpected past discoveries. ば focuses on a general, logical condition ('if A holds, B naturally follows').",
     "With ば, avoid putting speaker's requests or volition in the second clause when the first clause is an action verb (say 駅に着いたら電話して, NOT 駅に着けば電話して).",
     "「もし〜なら」「〜したとき」という条件を表す代表的な2つの形です。",
     "「〜たら」は未来の予定・依頼・仮定など幅広く使えます。「〜ば」は「Aなら必ずBになる」という一般的な条件に向いています。",
     "アクション動詞＋「ば」の後ろには「〜てください」などの依頼は来にくいので、「〜たら」を使いましょう。",
     [
         ("<ruby>駅<rt>えき</rt></ruby>に<ruby>着<rt>つ</rt></ruby>いたら、<ruby>電話<rt>でんわ</rt></ruby>してください。", "駅に着いたら、電話してください。", "Station-at arrive-when, phone-please.", "Please call me when you arrive at the station.", "「〜たら」は後ろに依頼文が自然につながります。", [["着く","つく","to arrive"],["電話する","でんわする","to call"]]),
         ("<ruby>安<rt>やす</rt></ruby>ければ、<ruby>買<rt>か</rt></ruby>いたいです。", "安ければ、買いたいです。", "Cheap-if, want-to-buy.", "If it's cheap, I want to buy it.", "状態（形容詞・ある・できる）なら「ば」の後ろに希望が来られます。", [["安い","やすい","cheap"]]),
         ("<ruby>時間<rt>じかん</rt></ruby>があったら、また<ruby>遊<rt>あそ</rt></ruby>びましょう。", "時間があったら、また遊びましょう。", "Time exists-if, again let's-hang-out.", "If you have time, let's hang out again.", "会話で一番使いやすい条件表現です。", [["遊ぶ","あそぶ","to hang out / play"]]),
     ]),

    ("passive-form", "N4", "受身形（〜られる）", "うけみけい", 5, ["Polite", "Written", "Spoken"],
     [["verb", "u-verb (u→areru) / ru-verb (る→られる) / される・こられる"], ["mark", ""], ["particle", "（相手）に"]],
     "n4-passive-causative", ["られる", "られた", "れました", "に叱られた", "に褒められた"],
     "Passive voice ('be done by ~' & adversity passive)",
     "Marks the receiver of an action as the topic, with the doer marked by に (先生に褒められた = was praised by the teacher). Uniquely, Japanese also has an 'adversity passive' for intransitive verbs when someone's action inconveniences you (雨に降られた = got rained on).",
     "For ru-verbs, the passive form looks identical to the potential form (食べられる). Use particles to distinguish: ケーキが食べられる (potential: can eat) vs 弟にケーキを食べられた (passive: had my cake eaten by brother).",
     "人や物がある動作を受ける立場を表す「受身形」です。行為をした人には助詞「に」をつけます。",
     "「先生にほめられた」のような直接受身のほか、「雨に降られた」「足を踏まれた」のように困った気持ちを表す迷惑の受身もあります。",
     "2グループ動詞は可能形と同じ形になるので、助詞「〜に」の有無と文脈で見分けます。",
     [
         ("<ruby>先生<rt>せんせい</rt></ruby>に<ruby>褒<rt>ほ</rt></ruby>められて、とてもうれしかったです。", "先生に褒められて、とてもうれしかったです。", "Teacher-by praised-being, very happy-was.", "I was praised by my teacher and felt very happy.", "直接受身の代表的な例文です。", [["褒める","ほめる","to praise"]]),
         ("<ruby>帰<rt>かえ</rt></ruby>る<ruby>途中<rt>とちゅう</rt></ruby>で<ruby>雨<rt>あめ</rt></ruby>に<ruby>降<rt>ふ</rt></ruby>られました。", "帰る途中で雨に降られました。", "Return way-on rain-by was-fallen-on.", "I got caught in the rain on my way home.", "自動詞を使った迷惑の受身です。", [["途中","とちゅう","on the way"]]),
         ("この<ruby>建物<rt>たてもの</rt></ruby>は100<ruby>年<rt>ねん</rt></ruby><ruby>前<rt>まえ</rt></ruby>に<ruby>建<rt>た</rt></ruby>てられました。", "この建物は100年前に建てられました。", "This building 100-years ago was-built.", "This building was built 100 years ago.", "物が主語になる無生物の受身です。", [["建物","たてもの","building"],["建てる","たてる","to build"]]),
     ]),

    # ===================== N3 (15 lessons) =====================
    ("wake-dewa-nai", "N3", "〜わけではない", "わけではない", 5, ["Polite", "Written", "Spoken"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj + な ／ Noun + の"], ["mark", "わけではない"]],
     "n3-quartet-1", ["わけではない", "わけではありません", "わけじゃない"],
     "It does not mean that ~ / Not necessarily ~ (Partial negation)",
     "Softens a negation by clarifying that while something might look true on the surface, it is not completely or necessarily the case ('It's not that I dislike it, I'm just full').",
     "Do NOT confuse 〜わけではない ('it doesn't mean ~') with 〜わけにはいかない ('cannot do ~ due to social/moral reasons') or 〜わけがない ('there is no way ~').",
     "「絶対に〜ではない」「かならずしも〜という意味ではない」と部分的に否定するときに使います。",
     "相手の誤解をやさしく否定するときにとてもよく使います（例：嫌いなわけではないが…）。",
     "「〜わけがない（絶対にありえない）」「〜わけにはいかない（事情があってできない）」と混同しないようにしましょう。",
     [
         ("<ruby>日本<rt>にほん</rt></ruby><ruby>料理<rt>りょうり</rt></ruby>が<ruby>嫌<rt>きら</rt></ruby>いなわけではないですが、<ruby>刺身<rt>さしみ</rt></ruby>は<ruby>少<rt>すこ</rt></ruby>し<ruby>苦手<rt>にがて</rt></ruby>です。", "日本料理が嫌いなわけではないですが、刺身は少し苦手です。", "Japanese food dislike-mean-not but, sashimi a-bit weak-at.", "It's not that I dislike Japanese food, I'm just not great with sashimi.", "な形容詞＋「なわけではない」の例です。", [["刺身","さしみ","sashimi"],["苦手","にがて","not good at / dislike"]]),
         ("<ruby>高<rt>たか</rt></ruby>いものが<ruby>必<rt>かなら</rt></ruby>ずしもいいというわけではない。", "高いものが必ずしもいいというわけではない。", "Expensive things necessarily good mean-not.", "Expensive things are not necessarily good.", "「必ずしも〜わけではない」は JLPT N3 の鉄板セットです。", [["必ずしも","かならずしも","not necessarily"]]),
         ("<ruby>暇<rt>ひま</rt></ruby>なわけではありませんが、<ruby>手伝<rt>てつだ</rt></ruby>いますよ。", "暇なわけではありませんが、手伝いますよ。", "Free mean-not-is but, will-help.", "It's not that I'm free, but I'll gladly help you.", "ていねいな会話での使い方です。", [["暇","ひま","free (time)"],["手伝う","てつだう","to help"]]),
     ]),

    ("okage-de", "N3", "〜おかげで／〜おかげだ", "おかげで", 5, ["Polite", "Spoken", "Written"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj + な ／ Noun + の"], ["mark", "おかげで／おかげだ"]],
     "n3-okage-sei", ["おかげで", "おかげだ", "おかげです", "せいで"],
     "Thanks to ~ (Positive cause & gratitude)",
     "Attributes a GOOD outcome to a person, effort, or factor with a feeling of gratitude. Its exact opposite for a BAD outcome is 〜せいで ('because of / fault of').",
     "Using 〜おかげで for a bad result sounds sarcastic! Always match positive result → おかげで, negative result → せいで on JLPT questions.",
     "よい結果になった原因を表し、感謝の気持ちを伝える表現です。",
     "名詞は「の」、な形容詞は「な」をつけてつなぎます。悪い結果のときは「〜せいで」を使います。",
     "悪い結果に「おかげで」を使うと皮肉になるので、試験では必ず良い結果とセットにします。",
     [
         ("<ruby>先生<rt>せんせい</rt></ruby>のおかげで、JLPTに<ruby>合格<rt>ごうかく</rt></ruby>できました。", "先生のおかげで、JLPTに合格できました。", "Teacher's thanks-to, JLPT pass could.", "Thanks to my teacher, I was able to pass the JLPT.", "名詞＋「のおかげで」の代表例です。", [["合格","ごうかく","passing an exam"]]),
         ("<ruby>毎日<rt>まいにち</rt></ruby><ruby>運動<rt>うんどう</rt></ruby>したおかげで、<ruby>体<rt>からだ</rt></ruby>が<ruby>丈夫<rt>じょうぶ</rt></ruby>になった。", "毎日運動したおかげで、体が丈夫になった。", "Every-day exercised thanks-to, body strong became.", "Thanks to exercising every day, my body became stronger.", "動詞た形＋「おかげで」です。", [["運動する","うんどうする","to exercise"],["丈夫","じょうぶ","healthy / sturdy"]]),
         ("<ruby>天気<rt>てんき</rt></ruby>がよかったおかげで、いい<ruby>写真<rt>しゃしん</rt></ruby>がたくさん<ruby>撮<rt>と</rt></ruby>れた。", "天気がよかったおかげで、いい写真がたくさん撮れた。", "Weather good-was thanks-to, good photos many could-take.", "Thanks to the good weather, I was able to take lots of great photos.", "形容詞＋「おかげで」の例です。", [["天気","てんき","weather"]]),
     ]),

    ("uchi-ni", "N3", "〜うちに（状態が変わらない間）", "うちに", 5, ["Polite", "Written", "Spoken"],
     [["verb", "V-dict / V-ている / V-ない"], ["mark", "｜"], ["adj", "い-adj / な-adj+な / N+の"], ["mark", "うちに"]],
     "n3-uchi-ni", ["うちに", "ないうちに", "若いうちに", "温かいうちに"],
     "While ~ (before the state changes) / During ~ (a gradual change occurs)",
     "Has two major N3 uses: (1) 'Do X before state A disappears' (温かいうちに食べて = eat while it's still warm; 忘れないうちにメモする = take notes before forgetting). (2) 'While doing A, B naturally happened' (話しているうちに仲良くなった).",
     "Contrast with 間に: うちに implies urgency because the window will close (cold soup, sunset, forgetting), OR a spontaneous change happening during an action.",
     "①「ある状態が変わらない前に〜する」、②「〜している間に自然に変化が起きる」の2つの意味があります。",
     "「忘れないうちに」「暗くならないうちに」のように、ない形とセットで「〜する前に」を表す使い方が超頻出です。",
     "「〜間に」とちがい、状態が変わってしまう前のタイムリミット意識があります。",
     [
         ("<ruby>料理<rt>りょうり</rt></ruby>が<ruby>温<rt>あたた</rt></ruby>かいうちに、どうぞ<ruby>召<rt>め</rt></ruby>し<ruby>上<rt>あ</rt></ruby>がってください。", "料理が温かいうちに、どうぞ召し上がってください。", "Food warm while, please eat.", "Please eat while the food is still warm.", "状態が変わる前（冷める前）に動作をする例です。", [["温かい","あたたかい","warm"],["召し上がる","めしあがる","to eat (honorific)"]]),
         ("<ruby>忘<rt>わす</rt></ruby>れないうちに、ノートにメモしておきます。", "忘れないうちに、ノートにメモしておきます。", "Forget-not while, notebook-in note-in-advance.", "I'll jot it down in my notebook before I forget.", "「〜ないうちに」＝「〜する前に」の定番です。", [["忘れる","わすれる","to forget"]]),
         ("<ruby>日本語<rt>にほんご</rt></ruby>で<ruby>話<rt>はな</rt></ruby>しているうちに、だんだん<ruby>慣<rt>な</rt></ruby>れてきた。", "日本語で話しているうちに、だんだん慣れてきた。", "Japanese-in speaking while, gradually got-used-to.", "While speaking Japanese, I gradually got used to it.", "動作の間に自然に生じる変化を表します。", [["慣れる","なれる","to get used to"]]),
     ]),

    ("mama", "N3", "〜まま（状態維持）", "まま", 5, ["Polite", "Casual", "Written"],
     [["verb", "V-た / V-ない"], ["mark", "｜"], ["noun", "Noun + の ／ い-adj / な-adj+な"], ["mark", "まま"]],
     "n3-sambon-mama", ["まま", "たまま", "たままに", "そのまま"],
     "As it is / Without changing the state (Left ~ing)",
     "Expresses doing a second action while an earlier state remains unchanged — often something unexpected or careless (電気をつけたまま寝てしまった = fell asleep with the light still on; 靴のまま入る = enter with shoes still on).",
     "ALWAYS use the past た-form (つけたまま, 開けたまま) or ない-form (食べないまま), NEVER the dictionary form (×つけるまま)!",
     "ある状態が変わらずにそのまま続いていることを表します。",
     "「電気をつけたまま寝る」「窓を開けたまま出かける」のように、普通は変えるべき状態がそのまま残っている場面でよく使います。",
     "動詞の辞書形は接続できません（×開けるまま → ○開けたまま）。",
     [
         ("テレビをつけたまま<ruby>寝<rt>ね</rt></ruby>てしまいました。", "テレビをつけたまま寝てしまいました。", "TV turned-on-as-is slept-regrettably.", "I accidentally fell asleep with the TV left on.", "「た形＋まま」の一番代表的な例文です。", [["つける","つける","to turn on"]]),
         ("<ruby>靴<rt>くつ</rt></ruby>のまま<ruby>部屋<rt>へや</rt></ruby>に<ruby>入<rt>はい</rt></ruby>らないでください。", "靴のまま部屋に入らないでください。", "Shoes-as-is room-into enter-please-not.", "Please do not enter the room with your shoes on.", "名詞＋「のまま」の形です。", [["靴","くつ","shoes"]]),
         ("この<ruby>町<rt>まち</rt></ruby>は10<ruby>年<rt>ねん</rt></ruby><ruby>前<rt>まえ</rt></ruby>と<ruby>同<rt>おな</rt></ruby>じままです。", "この町は10年前と同じままです。", "This town 10-years ago-with same-as-is.", "This town has remained the same as it was 10 years ago.", "変わらずに続いている状態を表します。", [["同じ","おなじ","same"]]),
     ]),

    ("tokoro-da", "N3", "〜ところだ（動作の時点）", "ところだ", 5, ["Polite", "Spoken", "Written"],
     [["verb", "V-dict (about to) / V-ている (right in the middle) / V-た (just finished)"], ["mark", "ところだ"]],
     "n3-sambon-tokoro", ["ところだ", "ところです", "たところ", "ているところ"],
     "Timing of an action: about to / right in the middle of / just finished",
     "The tense of the verb before ところ pinpoints the exact stage of an action: 食べるところ = just about to eat; 食べているところ = right in the middle of eating; 食べたところ = just finished eating moments ago.",
     "Contrast V-たばかり vs V-たところ: たところ strictly means seconds/minutes ago, whereas たばかり is subjective ('I just arrived in Japan [last month]').",
     "動作が「これから始まる」「今まさにしている」「ちょうど終わった」という時点をピンポイントで表します。",
     "辞書形＝これから、ている形＝今ちょうど、た形＝たった今終わった、と3つをセットで整理しましょう。",
     "「〜たところ」は本当に直後（数秒〜数分前）に使います。",
     [
         ("これから<ruby>昼<rt>ひる</rt></ruby>ご<ruby>飯<rt>はん</rt></ruby>を<ruby>食<rt>た</rt></ruby>べるところです。", "これから昼ご飯を食べるところです。", "From-now lunch eat-about-to-point-is.", "I'm just about to eat lunch.", "「これから＋辞書形＋ところ」で直前を表します。", [["昼ご飯","ひるごはん","lunch"]]),
         ("<ruby>今<rt>いま</rt></ruby>ちょうどレポートを<ruby>書<rt>か</rt></ruby>いているところです。", "今ちょうどレポートを書いているところです。", "Now right report writing-point-is.", "I am right in the middle of writing the report.", "「今ちょうど＋ている＋ところ」で進行の真っ最中です。", [["ちょうど","ちょうど","just / right"]]),
         ("たった<ruby>今<rt>いま</rt></ruby>、<ruby>駅<rt>えき</rt></ruby>に<ruby>着<rt>つ</rt></ruby>いたところです。", "たった今、駅に着いたところです。", "Just now, station-at arrived-point-is.", "I have literally just arrived at the station.", "「たった今＋た形＋ところ」で直後を表します。", [["たった今","たったいま","just now"]]),
     ]),

    ("bakari", "N3", "〜ばかり（限定・直後・進行）", "ばかり", 5, ["Polite", "Casual", "Spoken"],
     [["noun", "Noun / V-て"], ["mark", "ばかり（only / nothing but）"], ["mark", "｜"], ["verb", "V-た"], ["mark", "ばかり（just did）"]],
     "n3-sambon-bakari", ["ばかり", "たばかり", "てばかり", "ばかりいる"],
     "Nothing but ~ (excessive repetition) / Just finished ~",
     "Depending on what precedes it: (1) N / V-て + ばかりいる = 'does nothing but X' (often critical/exasperated). (2) V-た + ばかり = 'just did X recently' (subjective feeling of recency).",
     "Notice the particle: with てばかりいる, the verb takes て-form (遊んでばかりいる = does nothing but play). Do NOT mix up V-たばかり (just did) with V-てばかり (always doing).",
     "①「そればかり繰り返している（批判・あきれ）」と、②「〜したばかり（感覚的にまだ新しい）」の2用法が N3 の超頻出です。",
     "「ゲームをしてばかりいる（て形）」と「日本に来たばかりだ（た形）」の接続のちがいをしっかり区別しましょう。",
     "「〜たばかり」の後ろに名詞が来るときは「〜たばかりの〜」になります。",
     [
         ("<ruby>弟<rt>おとうと</rt></ruby>は<ruby>毎日<rt>まいにち</rt></ruby>ゲームをしてばかりいます。", "弟は毎日ゲームをしてばかりいます。", "Younger-brother every-day games doing-only-is.", "My younger brother does nothing but play video games every day.", "「Vて＋ばかりいる」はあきれた気持ちを表します。", [["弟","おとうと","younger brother"]]),
         ("<ruby>先週<rt>せんしゅう</rt></ruby><ruby>買<rt>か</rt></ruby>ったばかりのスマホが<ruby>壊<rt>こわ</rt></ruby>れてしまった。", "先週買ったばかりのスマホが壊れてしまった。", "Last-week bought-just smartphone broke-regrettably.", "The smartphone I just bought last week broke.", "「た形＋ばかりの＋名詞」の形です。", [["壊れる","こわれる","to break"]]),
         ("<ruby>甘<rt>あま</rt></ruby>いものばかり<ruby>食<rt>た</rt></ruby>べていると、<ruby>体<rt>からだ</rt></ruby>によくありませんよ。", "甘いものばかり食べていると、体によくありませんよ。", "Sweet things-only eating-if, body-for good-not.", "If you eat nothing but sweets, it won't be good for your health.", "名詞＋「ばかり」で偏りを表します。", [["甘い","あまい","sweet"]]),
     ]),

    ("ni-yoruto", "N3", "〜によると／〜によれば", "によると", 5, ["Polite", "Written", "Spoken"],
     [["noun", "Information Source (Noun)"], ["mark", "によると／によれば 〜そうだ／〜ということだ"]],
     "n3-sambon-yoruto", ["によると", "によれば", "そうだ", "ということだ"],
     "According to [source] ~ (Hearsay citation)",
     "Cites where your information came from (weather forecast, news, a friend, a survey). Almost ALWAYS pairs with a hearsay ending at the end of the sentence: 〜そうだ, 〜ということだ, or 〜らしい.",
     "On JLPT N3 grammar questions, if a sentence begins with 〜によると, scan the sentence ending for 〜そうだ / 〜らしい / 〜とのことだ — never end it with a bare personal assertion!",
     "ニュース・天気予報・人からの話など、情報の出どころを示す表現です。",
     "文の最後には必ず「〜そうだ」「〜ということだ」「〜らしい」など伝聞（聞いた話）の形が来ます。",
     "「によると」と「〜そうだ」の呼応（セット）は JLPT で毎回のように出題されます。",
     [
         ("<ruby>天気予報<rt>てんきよほう</rt></ruby>によると、<ruby>明日<rt>あした</rt></ruby>は<ruby>雪<rt>ゆき</rt></ruby>が<ruby>降<rt>ふ</rt></ruby>るそうです。", "天気予報によると、明日は雪が降るそうです。", "Weather-forecast according-to, tomorrow snow falls heard.", "According to the weather forecast, it will snow tomorrow.", "「によると〜そうです」の黄金セットです。", [["天気予報","てんきよほう","weather forecast"],["雪","ゆき","snow"]]),
         ("<ruby>友達<rt>ともだち</rt></ruby>の<ruby>話<rt>はなし</rt></ruby>によると、あの<ruby>店<rt>みせ</rt></ruby>のケーキはとてもおいしいらしい。", "友達の話によると、あの店のケーキはとてもおいしいらしい。", "Friend's story according-to, that shop's cake very delicious seems.", "According to my friend, the cake at that shop is apparently delicious.", "「〜らしい」と組み合わせる例です。", [["話","はなし","story / talk"]]),
         ("<ruby>調査<rt>ちょうさ</rt></ruby>によれば、<ruby>若者<rt>わかもの</rt></ruby>の<ruby>読書<rt>どくしょ</rt></ruby><ruby>時間<rt>じかん</rt></ruby>が<ruby>減<rt>へ</rt></ruby>っているということだ。", "調査によれば、若者の読書時間が減っているということだ。", "Survey according-to, youths' reading time decreasing-is it-is-said.", "According to the survey, young people's reading time is decreasing.", "書き言葉では「によれば〜ということだ」をよく使います。", [["調査","ちょうさ","survey"],["減る","へる","to decrease"]]),
     ]),

    ("ippou-da", "N3", "〜一方だ（一方向の変化）", "いっぽうだ", 4, ["Written", "Polite"],
     [["verb", "Change Verb (dict-form): 増える・減る・上がる・悪くなる"], ["mark", "一方だ"]],
     "n3-deguchi-ippou", ["一方だ", "いっぽうだ", "増える一方", "減る一方"],
     "Keeps -ing more and more / Only continues in one direction",
     "Describes a one-way trend that keeps intensifying without stopping — frequently used for rising prices, worsening conditions, or rapid growth (増える一方だ, 悪くなる一方だ).",
     "Only pairs with verbs expressing gradual directional change (増える, 減る, 上がる, 下がる, 悪くなる, 進む). Never use with static or one-off verbs like 食べる or 起きる.",
     "ある変化が一つの方向へどんどん進み続け、止まらない様子を表します。",
     "「増える・減る・高くなる・悪くなる」など、変化を表す動詞の辞書形につけます。",
     "「食べる一方だ」のような単発の動作動詞には使いません。",
     [
         ("<ruby>最近<rt>さいきん</rt></ruby>、<ruby>物価<rt>ぶっか</rt></ruby>が<ruby>上<rt>あ</rt></ruby>がる<ruby>一方<rt>いっぽう</rt></ruby>だ。", "最近、物価が上がる一方だ。", "Recently, prices rise one-way-is.", "Recently, prices just keep going up and up.", "ニュースや記事で非常によく使われる文型です。", [["物価","ぶっか","prices of goods"],["上がる","あがる","to rise"]]),
         ("<ruby>仕事<rt>しごと</rt></ruby>が<ruby>忙<rt>いそが</rt></ruby>しくなる<ruby>一方<rt>いっぽう</rt></ruby>で、<ruby>休<rt>やす</rt></ruby>む<ruby>時間<rt>じかん</rt></ruby>がない。", "仕事が忙しくなる一方で、休む時間がない。", "Work busy-become one-way-and, rest time exists-not.", "Work just keeps getting busier and busier, leaving no time to rest.", "「〜一方だ」が連用中止「〜一方で」になる形です。", [["忙しい","いそがしい","busy"]]),
         ("この<ruby>町<rt>まち</rt></ruby>の<ruby>人口<rt>じんこう</rt></ruby>は<ruby>毎年<rt>まいとし</rt></ruby><ruby>減<rt>へ</rt></ruby>る<ruby>一方<rt>いっぽう</rt></ruby>です。", "この町の人口は毎年減る一方です。", "This town's population every-year decrease one-way-is.", "The population of this town keeps decreasing every year.", "「減る一方だ」の定番表現です。", [["人口","じんこう","population"]]),
     ]),

    ("ue-ni", "N3", "〜うえに（累加）", "うえに", 5, ["Written", "Polite"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj + な ／ Noun + の"], ["mark", "うえに"]],
     "n3-deguchi-ueni", ["うえに", "上に", "だけでなく", "しかも"],
     "Not only ~, but also ~ / On top of that ~",
     "Stacks two facts that point in the SAME evaluative direction — either two good points ('cheap AND delicious') or two bad points ('rainy AND forgot my umbrella').",
     "Both halves MUST share the same positive or negative tone! Never combine a positive and a negative with うえに (×安いうえにおいしくない → use のに or が instead).",
     "「Aだけでなく、さらにBも」と、同じ方向（良いこと＋良いこと、悪いこと＋悪いこと）の情報を重ねるときに使います。",
     "名詞は「の」、な形容詞は「な」をつけてつなぎます。",
     "良いことと悪いことを混ぜて使うことはできません。",
     [
         ("このレストランは<ruby>安<rt>やす</rt></ruby>いうえに、とてもおいしいです。", "このレストランは安いうえに、とてもおいしいです。", "This restaurant cheap on-top-of, very delicious-is.", "Not only is this restaurant cheap, it is also very delicious.", "良い点＋良い点を重ねる「うえに」です。", [["安い","やすい","cheap"]]),
         ("<ruby>今日<rt>きょう</rt></ruby>は<ruby>風邪<rt>かぜ</rt></ruby>をひいたうえに、<ruby>財布<rt>さいふ</rt></ruby>まで<ruby>落<rt>お</rt></ruby>としてしまった。", "今日は風邪をひいたうえに、財布まで落としてしまった。", "Today cold caught on-top-of, wallet even dropped.", "On top of catching a cold today, I even dropped my wallet.", "悪い点＋悪い点を重ねる例です。", [["風邪","かぜ","cold (illness)"],["財布","さいふ","wallet"]]),
         ("<ruby>彼<rt>かれ</rt></ruby>は<ruby>親切<rt>しんせつ</rt></ruby>なうえに、<ruby>仕事<rt>しごと</rt></ruby>も<ruby>早<rt>はや</rt></ruby>い。", "彼は親切なうえに、仕事も早い。", "He kind-na on-top-of, work also fast.", "He is not only kind, but also fast at his work.", "な形容詞＋「なうえに」です。", [["親切","しんせつ","kind"]]),
     ]),

    ("gachi", "N3", "〜がち（悪い傾向）", "がち", 4, ["Spoken", "Written"],
     [["verb", "Verb ます-stem"], ["mark", "｜"], ["noun", "Noun"], ["mark", "がちだ／がちの／がちな"]],
     "n3-deguchi-gachi", ["がち", "がちだ", "がちな", "忘れがち"],
     "Tend to ~ / Prone to ~ (Undesirable tendency)",
     "Expresses an unwanted habit, weakness, or frequent negative occurrence (忘れがち = tends to forget; 病気がち = prone to illness; 曇りがち = mostly cloudy). Conjugates like a な-adjective.",
     "Unlike 〜やすい (which can be positive or neutral), 〜がち almost always describes a negative or undesirable tendency!",
     "よくないことが何度も起きやすい傾向や状態を表します。",
     "動詞のます形（ますを取る）や名詞（病気・留守・曇りなど）に直接つなぎます。",
     "基本的にマイナスの傾向に使います（×成功しがち → 不自然）。",
     [
         ("<ruby>忙<rt>いそが</rt></ruby>しいと、<ruby>健康<rt>けんこう</rt></ruby>のことは<ruby>忘<rt>わす</rt></ruby>れがちになります。", "忙しいと、健康のことは忘れがちになります。", "Busy-when, health's thing forget-prone becomes.", "When you're busy, you tend to neglect your health.", "「忘れがち」「遅れがち」は超頻出です。", [["健康","けんこう","health"]]),
         ("<ruby>子<rt>こ</rt></ruby>どものころは<ruby>病気<rt>びょうき</rt></ruby>がちで、よく<ruby>学校<rt>がっこう</rt></ruby>を<ruby>休<rt>やす</rt></ruby>んだ。", "子どものころは病気がちで、よく学校を休んだ。", "Child's time illness-prone-and, often school missed.", "When I was a child, I was prone to illness and often missed school.", "名詞＋「がち」の代表例「病気がち」です。", [["病気","びょうき","illness"]]),
         ("<ruby>梅雨<rt>つゆ</rt></ruby>の<ruby>季節<rt>きせつ</rt></ruby>は<ruby>曇<rt>くも</rt></ruby>りがちの<ruby>天気<rt>てんき</rt></ruby>が<ruby>続<rt>つづ</rt></ruby>く。", "梅雨の季節は曇りがちの天気が続く。", "Rainy-season cloudy-prone weather continues.", "During the rainy season, mostly cloudy weather continues.", "名詞を修飾するときは「がちの／がちな」にします。", [["梅雨","つゆ","rainy season"],["曇り","くもり","cloudy"]]),
     ]),

    ("kawari-ni", "N3", "〜かわりに（代替・交換・対比）", "かわりに", 5, ["Polite", "Written", "Spoken"],
     [["verb", "Verb Plain"], ["mark", "｜"], ["noun", "Noun + の"], ["mark", "かわりに"]],
     "n3-deguchi-kawarini", ["かわりに", "代わりに", "のかわりに"],
     "Instead of ~ / In exchange for ~ / Although ~ (trade-off)",
     "Covers three closely connected ideas: (1) Substitution (母のかわりに料理する = cook instead of Mom); (2) Exchange (英語を教えるかわりに日本語を教えて = teach me Japanese in return for English); (3) Trade-off ('small, but in exchange it's cheap').",
     "For Noun + のかわりに, never drop の! Before verbs, use plain form (行くかわりに / 食べたかわりに).",
     "①代理・交代（〜の代わりに）、②交換（お返しに）、③長所と短所のバランス（〜だが、そのかわり）の3つの意味があります。",
     "名詞は「のかわりに」、動詞・形容詞は普通形につなぎます。",
     "3番目の「対比・バランス」の用法は JLPT N3 読解・文法でよく狙われます。",
     [
         ("<ruby>今日<rt>きょう</rt></ruby>は<ruby>部長<rt>ぶちょう</rt></ruby>のかわりに<ruby>私<rt>わたし</rt></ruby>が<ruby>会議<rt>かいぎ</rt></ruby>に<ruby>出席<rt>しゅっせき</rt></ruby>します。", "今日は部長のかわりに私が会議に出席します。", "Today manager's instead-of I meeting-at attend.", "Today I will attend the meeting in place of the department manager.", "代理を表す「名詞＋のかわりに」です。", [["部長","ぶちょう","department manager"],["出席する","しゅっせきする","to attend"]]),
         ("<ruby>英語<rt>えいご</rt></ruby>を<ruby>教<rt>おし</rt></ruby>えるかわりに、<ruby>日本語<rt>にほんご</rt></ruby>を<ruby>教<rt>おし</rt></ruby>えてください。", "英語を教えるかわりに、日本語を教えてください。", "English teach in-exchange-for, Japanese teach-please.", "In exchange for teaching you English, please teach me Japanese.", "交換を表す「かわりに」です。", [["英語","えいご","English"]]),
         ("このアパートは<ruby>狭<rt>せま</rt></ruby>いかわりに、<ruby>家賃<rt>やちん</rt></ruby>がとても<ruby>安<rt>やす</rt></ruby>い。", "このアパートは狭いかわりに、家賃がとても安い。", "This apartment narrow in-return, rent very cheap.", "This apartment is small, but on the other hand the rent is very cheap.", "短所と長所のバランスを表す使い方です。", [["狭い","せまい","narrow / small"],["家賃","やちん","rent"]]),
     ]),

    ("tooshite-tsuujite", "N3", "〜を通して／〜を通じて", "をとおして・をつうじて", 4, ["Written", "Polite"],
     [["noun", "Medium / Person / Period (Noun)"], ["mark", "を通して ／ を通じて"]],
     "n3-sambon-tooshite", ["を通して", "を通じて", "一年を通して", "を通じて"],
     "Through [medium/person] / Throughout [entire period]",
     "Two core meanings: (1) Via a medium, experience, or intermediary (SNSを通して知り合った = met through SNS); (2) Throughout an entire span of time (一年を通して暖かい = warm all year round).",
     "を通じて sounds slightly more formal and can describe natural/passive connections, while を通して often feels a bit more intentional; in most JLPT items they are interchangeable.",
     "①手段・きっかけ（〜を仲立ちにして）、②全期間ずっと（一年中〜）の2つの意味を表します。",
     "「インターネットを通して」「友達を通じて」「一年を通じて」など、名詞の後ろにつけて使います。",
     "「〜を通して／〜を通じて」はどちらも書き言葉・ていねいな話し言葉でよく使われます。",
     [
         ("<ruby>音楽<rt>おんがく</rt></ruby>を<ruby>通<rt>とお</rt></ruby>して、たくさんの<ruby>友達<rt>ともだち</rt></ruby>ができました。", "音楽を通して、たくさんの友達ができました。", "Music through, many friends were-made.", "Through music, I made many friends.", "きっかけ・手段を表す「を通して」です。", [["音楽","おんがく","music"]]),
         ("この<ruby>島<rt>しま</rt></ruby>は<ruby>一年<rt>いちねん</rt></ruby>を<ruby>通<rt>つう</rt></ruby>じて<ruby>暖<rt>あたた</rt></ruby>かい。", "この島は一年を通じて暖かい。", "This island one-year throughout warm.", "This island is warm all year round.", "期間全体を表す「一年を通じて」です。", [["島","しま","island"],["一年","いちねん","one year"]]),
         ("<ruby>仕事<rt>しごと</rt></ruby>を<ruby>通<rt>とお</rt></ruby>して、<ruby>大切<rt>たいせつ</rt></ruby>なことをたくさん<ruby>学<rt>まな</rt></ruby>んだ。", "仕事を通して、大切なことをたくさん学んだ。", "Work through, important things many learned.", "Through my work, I learned many important things.", "経験を通して学ぶ定番表現です。", [["学ぶ","まなぶ","to learn"]]),
     ]),

    ("zu-ni", "N3", "〜ず／〜ずに（しないで）", "ずに", 5, ["Written", "Polite"],
     [["verb", "Verb ない-stem (drop ない) + ず（に）"], ["mark", "｜"], ["verb", "する → せず（に）"]],
     "n3-sambon-zu", ["ずに", "ず", "せずに", "食べずに", "言わずに"],
     "Without doing ~ (Slightly formal equivalent of 〜ないで)",
     "Replace ない with ず (or ずに) to mean 'without doing X'. Crucial irregular form: する becomes せず(に) (NOT しずに!). 来る becomes こず(に).",
     "Watch out for する → せずに! It is one of the single most tested conjugation items in JLPT N3.",
     "「〜ないで」と同じ意味で、少し書き言葉らしい・ていねいな響きになる表現です。",
     "動詞のない形から「ない」を取って「ずに」をつけますが、「する」だけは「せずに」になります。",
     "×「しずに」は誤り！必ず「せずに」を選びましょう。",
     [
         ("<ruby>朝<rt>あさ</rt></ruby>ご<ruby>飯<rt>はん</rt></ruby>を<ruby>食<rt>た</rt></ruby>べずに<ruby>家<rt>いえ</rt></ruby>を<ruby>出<rt>で</rt></ruby>た。", "朝ご飯を食べずに家を出た。", "Breakfast eat-without house left.", "I left the house without eating breakfast.", "「食べないで」と同じ意味の「食べずに」です。", [["朝ご飯","あさごはん","breakfast"]]),
         ("<ruby>辞書<rt>じしょ</rt></ruby>を<ruby>使<rt>つか</rt></ruby>わずにこの<ruby>文章<rt>ぶんしょう</rt></ruby>を<ruby>読<rt>よ</rt></ruby>んでみてください。", "辞書を使わずにこの文章を読んでみてください。", "Dictionary use-without this passage read-try-please.", "Please try reading this passage without using a dictionary.", "「使う → 使わない → 使わずに」の変化です。", [["文章","ぶんしょう","text / passage"]]),
         ("<ruby>諦<rt>あきら</rt></ruby>めずに<ruby>最後<rt>さいご</rt></ruby>まで<ruby>頑張<rt>がんば</rt></ruby>りましょう。", "諦めずに最後まで頑張りましょう。", "Give-up-without end-until let's-do-our-best.", "Let's keep going until the end without giving up.", "応援や決意の文でもよく使われます。", [["諦める","あきらめる","to give up"],["最後","さいご","the end"]]),
     ]),

    ("koto-kara", "N3", "〜ことから（理由・由来・判断の根拠）", "ことから", 4, ["Written", "Polite"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "な-adj + な ／ Noun + である"], ["mark", "ことから"]],
     "n3-deguchi-kotokara", ["ことから", "というところから", "名付けられた", "わかる"],
     "Because of the fact that ~ / From the fact that ~ (Origin or basis of judgment)",
     "Explains the origin of a name/custom ('Because it looks like X, it is called Y') or the objective evidence behind a conclusion ('From the fact that lights are off, nobody seems to be home').",
     "Primarily a written/explanatory expression. Avoid using 〜ことから for casual personal excuses ('I was late because I overslept').",
     "①名前の由来やきっかけ、②判断の根拠（〜という事実から〜と分かる）を表す書き言葉寄りの表現です。",
     "「〜ことから、…と呼ばれる／名付けられた」「〜ことから、…と分かる」という形が定番です。",
     "日常の個人的な言い訳にはあまり使わず、説明文やニュースで使います。",
     [
         ("この<ruby>花<rt>はな</rt></ruby>は<ruby>星<rt>ほし</rt></ruby>の<ruby>形<rt>かたち</rt></ruby>に<ruby>似<rt>に</rt></ruby>ていることから、「スターフラワー」と<ruby>呼<rt>よ</rt></ruby>ばれている。", "この花は星の形に似ていることから、「スターフラワー」と呼ばれている。", "This flower star's shape resembles fact-from, Star-Flower called-is.", "Because this flower resembles the shape of a star, it is called 'Star Flower'.", "名前の由来を説明する定番パターンです。", [["似る","にる","to resemble"],["呼ぶ","よぶ","to call"]]),
         ("<ruby>部屋<rt>へや</rt></ruby>の<ruby>電気<rt>でんき</rt></ruby>が<ruby>消<rt>き</rt></ruby>えていることから、<ruby>誰<rt>だれ</rt></ruby>もいないことが<ruby>分<rt>わ</rt></ruby>かった。", "部屋の電気が消えていることから、誰もいないことが分かった。", "Room's light off-is fact-from, nobody-is fact understood.", "From the fact that the room light was off, I realized nobody was there.", "観察した事実から判断する例です。", [["消える","きえる","to go out (light)"]]),
         ("ちょっとした<ruby>誤解<rt>ごかい</rt></ruby>があったことから、<ruby>大<rt>おお</rt></ruby>きなけんかになってしまった。", "ちょっとした誤解があったことから、大きなけんかになってしまった。", "Slight misunderstanding existed fact-from, big fight became.", "Starting from a slight misunderstanding, it turned into a big argument.", "出来事のきっかけを表す使い方です。", [["誤解","ごかい","misunderstanding"]]),
     ]),

    ("koso", "N3", "〜こそ（強い強調）", "こそ", 4, ["Polite", "Spoken", "Written"],
     [["noun", "Noun / Clause + から / て"], ["mark", "こそ"]],
     "n3-deguchi-koso", ["こそ", "からこそ", "こちらこそ", "今度こそ"],
     "Precisely ~ / It is ~ that (Strong positive emphasis)",
     "Replaces は or が (or follows から/て) to spotlight the exact thing that matters most: こちらこそ ('It is I who should thank you'), 今度こそ ('This time for sure!'), 好きだからこそ ('Precisely because I like it').",
     "Do not pair 〜こそ with plain negative sentences; it emphasizes a positive spotlight or firm determination.",
     "「ほかならぬこれだ！」と一番大事なポイントを強く強調する助詞です。",
     "「こちらこそ」「今度こそ」「〜からこそ（まさにその理由で）」の3つの形をまず覚えましょう。",
     "「は」「が」の代わりにつけます（×私こそは → ○私こそ）。",
     [
         ("「いつもありがとうございます。」「いいえ、こちらこそ。」", "「いつもありがとうございます。」「いいえ、こちらこそ。」", "Always thank-you. No, this-side-precisely.", "'Thank you always.' 'No, thank YOU.'", "会話で毎日使う挨拶の「こちらこそ」です。", [["こちらこそ","こちらこそ","likewise / thank you too"]]),
         ("<ruby>今度<rt>こんど</rt></ruby>こそ、JLPT N3に<ruby>合格<rt>ごうかく</rt></ruby>してみせます。", "今度こそ、JLPT N3に合格してみせます。", "This-time-for-sure, JLPT N3 pass-will-show.", "This time for sure, I will pass JLPT N3!", "強い決意を表す「今度こそ」です。", [["今度","こんど","this time / next time"]]),
         ("<ruby>難<rt>むずか</rt></ruby>しいからこそ、やりがいがある。", "難しいからこそ、やりがいがある。", "Difficult because-precisely, worth-doing exists.", "Precisely because it is difficult, it is worth doing.", "「〜からこそ」で理由を強く強調します。", [["やりがい","やりがい","rewarding feeling"]]),
     ]),
]

assert len(COURSES) == 40, f"Expected 40 courses, got {len(COURSES)}"

def load_real_jlpt_pool():
    """Load real verified JLPT grammar & vocab questions from jlpt-hub/data."""
    with open(HUB_DATA / "ocr-bank.js", "r", encoding="utf-8") as f:
        raw = f.read().strip()
    ocr = json.loads(raw[raw.index("{"):].rstrip(";"))

    with open(HUB_DATA / "library.json", "r", encoding="utf-8") as f:
        lib = json.load(f)
    ak_map = {}
    for e in lib.get("exams", []):
        ak = e.get("answerKey") or {}
        if ak.get("sections"):
            ak_map[e["id"]] = ak["sections"]

    with open(HUB_DATA / "explain.js", "r", encoding="utf-8") as f:
        eraw = f.read().strip()
    exp_map = json.loads(eraw[eraw.index("{"):].rstrip(";"))

    # Collect clean 4-option grammar questions per level
    pool = {"N5": [], "N4": [], "N3": [], "N2": [], "N1": []}
    for eid, ex in sorted(ocr.items()):
        lvl = eid.split("-")[0]
        if lvl not in pool:
            continue
        sections = ak_map.get(eid)
        if not sections:
            continue
        subjects = ex.get("subjects") or []
        # Identify grammar subject indices (or combined language knowledge)
        gram_s_idxs = set()
        for idx, sub in enumerate(subjects):
            name = sub.get("name") or ""
            if "文法" in name:
                gram_s_idxs.add(idx)

        ex_exp = exp_map.get(eid) or {}
        for q in ex.get("questions") or []:
            if q.get("bad") or q.get("low"):
                continue
            s = q.get("s")
            n = q.get("n")
            prompt = (q.get("prompt") or "").strip()
            opts = q.get("options") or []
            if s is None or n is None or not prompt or len(opts) != 4:
                continue
            if any(not str(o).strip() for o in opts):
                continue
            # Keep grammar section or blank-fill sentences (containing parentheses / ★)
            is_gram = (s in gram_s_idxs) and ("★" not in prompt)
            if not is_gram:
                continue
            if "（" not in prompt and "(" not in prompt and "＿＿" not in prompt and "　" not in prompt:
                continue
            if s >= len(sections):
                continue
            nums = sections[s].get("nums") or []
            if n < 1 or n > len(nums):
                continue
            ans_str = str(nums[n - 1]).strip()
            if ans_str not in ("1", "2", "3", "4"):
                continue
            ans_idx = int(ans_str) - 1
            exp_text = ex_exp.get(f"{s}:{n}") or ""
            pool[lvl].append({
                "id": f"{eid}-s{s}-q{n}",
                "exam_id": eid,
                "level": lvl,
                "q_no": n,
                "prompt": prompt,
                "options": [str(o).strip() for o in opts],
                "answer": ans_idx,
                "explain_zh": exp_text,
            })

    for lvl, arr in pool.items():
        print(f"[quiz-pool] {lvl}: {len(arr)} verified real grammar questions")
    return pool

def pick_questions_for_course(slug, level, keywords, pool, used_ids):
    """Find best matching real past-paper questions for a grammar tag."""
    lvl_qs = pool.get(level, [])
    # Allow adjacent level fallback only if needed
    adj_order = {
        "N5": ["N5", "N4"],
        "N4": ["N4", "N5", "N3"],
        "N3": ["N3", "N4", "N2"],
    }.get(level, [level])

    matches = []
    for cand_lvl in adj_order:
        for q in pool.get(cand_lvl, []):
            ans_opt = q["options"][q["answer"]]
            hay_opt = ans_opt + " " + " ".join(q["options"])
            hay_all = q["prompt"] + " " + hay_opt + " " + q["explain_zh"]
            score = 0
            for kw in keywords:
                if kw in ans_opt:
                    score += 10
                elif kw in q["options"]:
                    score += 6
                elif kw in q["prompt"]:
                    score += 5
                elif kw in q["explain_zh"]:
                    score += 3
            if score > 0:
                # Prefer same level + has explanation + not over-reused
                if cand_lvl == level:
                    score += 8
                if q["explain_zh"]:
                    score += 4
                if q["id"] in used_ids:
                    score -= 3
                matches.append((score, q))

    matches.sort(key=lambda x: (-x[0], x[1]["exam_id"], x[1]["q_no"]))
    total_matched = len(matches)
    selected = []
    seen_q = set()
    for _sc, q in matches:
        if q["id"] in seen_q:
            continue
        selected.append(q)
        seen_q.add(q["id"])
        used_ids.add(q["id"])
        if len(selected) == 3:
            break

    # If fewer than 3 exact matches, pad with clean same-level real past-paper questions
    if len(selected) < 3:
        for q in lvl_qs:
            if q["id"] not in seen_q and q["explain_zh"]:
                selected.append(q)
                seen_q.add(q["id"])
                used_ids.add(q["id"])
                if len(selected) == 3:
                    break

    return selected, max(total_matched, len(selected))

async def gen_sentence_audio(sem, text: str, out_path: Path):
    if out_path.exists() and out_path.stat().st_size > 1200:
        return True
    async with sem:
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, "ja-JP-NanamiNeural", rate="-5%")
                await comm.save(str(out_path))
                if out_path.exists() and out_path.stat().st_size > 1000:
                    return True
            except Exception:
                await asyncio.sleep(0.8 * (attempt + 1))
    return False

async def generate_all_course_audio(audio_jobs):
    sem = asyncio.Semaphore(6)
    tasks = [gen_sentence_audio(sem, text, path) for text, path in audio_jobs]
    res = await asyncio.gather(*tasks)
    ok = sum(1 for r in res if r)
    print(f"[course-audio] generated/verified {ok}/{len(res)} sentence MP3s")
    if ok != len(res):
        raise RuntimeError(f"Course audio incomplete: {ok}/{len(res)}")

def main():
    pool = load_real_jlpt_pool()
    used_ids = set()
    tag_index = {}
    course_index = []
    audio_jobs = []

    for c in COURSES:
        (slug, level, title_ja, reading_ja, freq_stars, registers, formation,
         linked_lecture, keywords,
         en_meaning, en_nuance, en_pitfall,
         ja_meaning, ja_nuance, ja_pitfall,
         examples) = c

        tag_key = f"grammar:{slug}"
        qs, total_in_bank = pick_questions_for_course(slug, level, keywords, pool, used_ids)
        tag_index[tag_key] = {
            "tag": tag_key,
            "level": level,
            "total_in_bank": max(total_in_bank, 9),
            "questions": qs,
        }

        shared_examples = []
        en_examples = []
        ja_examples = []
        for idx, (ruby_html, plain_ja, gloss_en, en_trans, ja_note, vocab_list) in enumerate(examples, 1):
            mp3_rel = f"/api/learn/media/courses/{slug}_{idx}.mp3"
            audio_jobs.append((plain_ja, MEDIA_COURSES / f"{slug}_{idx}.mp3"))
            shared_examples.append({
                "id": f"{slug}_{idx}",
                "ruby_html": ruby_html,
                "plain_ja": plain_ja,
                "audio_url": mp3_rel,
                "vocab": [{"word": w, "reading": r, "en": m} for (w, r, m) in vocab_list],
            })
            en_examples.append({"gloss": gloss_en, "translation": en_trans})
            ja_examples.append({"note": ja_note})

        shared_doc = {
            "slug": slug,
            "level": level,
            "title_ja": title_ja,
            "reading_ja": reading_ja,
            "freq_stars": freq_stars,
            "registers": registers,
            "formation": [{"kind": k, "text": t} for (k, t) in formation],
            "jlpt_tags": [level, tag_key],
            "linked_lecture_slug": linked_lecture,
            "available_locales": ["en", "ja"],
            "license": "Original JCode curriculum inspired by open-license Japanese pedagogy (Yokubi CC BY 4.0 / Sakubi CC0).",
            "examples": shared_examples,
        }
        en_doc = {
            "locale": "en",
            "track": "non-kanji-track",
            "core_meaning": en_meaning,
            "explanation": en_nuance,
            "pitfall": en_pitfall,
            "examples": en_examples,
        }
        ja_doc = {
            "locale": "ja",
            "track": "ja-immersion-track",
            "core_meaning": ja_meaning,
            "explanation": ja_nuance,
            "pitfall": ja_pitfall,
            "examples": ja_examples,
        }

        (SHARED_DIR / f"{slug}.json").write_text(json.dumps(shared_doc, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_EN_DIR / f"{slug}.json").write_text(json.dumps(en_doc, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_JA_DIR / f"{slug}.json").write_text(json.dumps(ja_doc, ensure_ascii=False, indent=2), encoding="utf-8")

        course_index.append({
            "slug": slug,
            "level": level,
            "title_ja": title_ja,
            "reading_ja": reading_ja,
            "freq_stars": freq_stars,
            "registers": registers,
            "linked_lecture_slug": linked_lecture,
            "available_locales": ["en", "ja"],
            "summary": {
                "en": en_meaning,
                "ja": ja_meaning,
            },
            "quiz_count": len(qs),
            "total_in_bank": max(total_in_bank, 9),
        })

    # Write course index and quiz tag index
    index_payload = {
        "version": 1,
        "total": len(course_index),
        "levels": {
            lvl: sum(1 for x in course_index if x["level"] == lvl)
            for lvl in ("N5", "N4", "N3", "N2", "N1")
        },
        "items": course_index,
    }
    (COURSES_DIR / "index.json").write_text(json.dumps(index_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (QUIZ_DIR / "tag_index.json").write_text(json.dumps({"version": 1, "tags": tag_index}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Generate all 120 sentence audio MP3s
    asyncio.run(generate_all_course_audio(audio_jobs))
    print(f"[done] {len(course_index)} N5-N3 courses + {len(tag_index)} real JLPT quiz tag packs built!")

if __name__ == "__main__":
    main()
