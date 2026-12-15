#!/usr/bin/env python3
"""
Add 20 high-frequency JLPT N1 core grammar micro-lessons (zh-Hans, zh-Hant, en, ja):
- Completes the full N5-N1 5-level graded curriculum (88 + 20 = 108 lessons)
- Original premium_deep_dive (exam trap analysis + comparison table)
- Real N1 past-paper 3-question quiz matching from jlpt-hub/data
- 60 native-clarity Japanese neural audio MP3s
"""
import asyncio
import importlib.util
import json
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent
SHARED_DIR = ROOT / "data" / "shared" / "grammar"
LOC_DIRS = {loc: ROOT / "data" / "locales" / loc / "grammar" for loc in ("zh-Hans", "zh-Hant", "en", "ja")}
COURSES_DIR = ROOT / "data" / "courses"
QUIZ_DIR = ROOT / "data" / "quiz"
MEDIA_COURSES = ROOT / "data" / "media" / "courses"

spec06a = importlib.util.spec_from_file_location("m06a", ROOT / "scripts" / "06a_zh_n5_n3_data.py")
m06a = importlib.util.module_from_spec(spec06a)
spec06a.loader.exec_module(m06a)
to_zh_hant = m06a.to_zh_hant

spec06b = importlib.util.spec_from_file_location("m06b", ROOT / "scripts" / "06b_build_phase2_courses.py")
m06b = importlib.util.module_from_spec(spec06b)
spec06b.loader.exec_module(m06b)
load_real_jlpt_pool = m06b.load_real_jlpt_pool
pick_questions = m06b.pick_questions
translate_deep_dive_hant = m06b.translate_deep_dive_hant

N1_COURSES = [
    ("ba-koso", "N1", "grammar", "〜ばこそ（正因为……才……）", "ばこそ", 5, ["Written", "Polite"],
     [["verb", "Vば形 / い-adjければ / N・な-adjであれば"], ["mark", "こそ"]],
     "n1-mori-bakoso", ["ばこそ", "からこそ", "あればこそ"],
     "正因为……才……（极强书面因果强调）",
     "「〜からこそ」的庄重书面升级版，把原因推到极致高度，强调唯有因为前项条件，才会产生后项的结果。常以「〜であればこそ」「〜すればこそ」出现。",
     "句尾多为积极肯定或深沉感慨，不用于琐碎日常小事（×お腹がすけばこそ食べる）。",
     "Precisely because ~ (elevated written emphasis)",
     "Formal literary equivalent of からこそ, spotlighting the single indispensable reason behind a major outcome.",
     "「〜からこそ」の改まった書き言葉表現で、理由を強く強調します。",
     [
         ("あなたの<ruby>将来<rt>しょうらい</rt></ruby>を<ruby>思<rt>おも</rt></ruby>えばこそ、<ruby>厳<rt>きび</rt></ruby>しいことも<ruby>言<rt>い</rt></ruby>うのだ。", "あなたの将来を思えばこそ、厳しいことも言うのだ。", "正因为替你的将来着想，才会说这些严厉的话。", "Precisely because I care about your future, I tell you harsh truths.", [["将来","しょうらい","future"]]),
         ("みんなの<ruby>支<rt>ささ</rt></ruby>えがあればこそ、ここまで<ruby>続<rt>つづ</rt></ruby>けられた。", "みんなの支えがあればこそ、ここまで続けられた。", "正因为有大家的支持，才能坚持走到今天。", "It is only because of everyone's support that I've come this far.", [["支え","ささえ","support"]]),
         ("<ruby>努力<rt>どりょく</rt></ruby>を<ruby>重<rt>かさ</rt></ruby>ねたからこそ、<ruby>今日<rt>きょう</rt></ruby>の<ruby>栄光<rt>えいこう</rt></ruby>がある。", "努力を重ねたからこそ、今日の栄光がある。", "正因为日积月累的努力，才换来今天的荣光。", "Precisely because of sustained effort, today's glory exists.", [["栄光","えいこう","glory"]]),
     ],
     {"trap_analysis": "N1 选项中常把「〜ばこそ」与「〜からといって」并列：看句尾——肯定强调选「ばこそ」，否定推论选「からといって」！",
      "compare_table": [["句型", "接续", "语体"], ["〜ばこそ", "仮定形（ば形）+ こそ", "高阶书面/致辞"], ["〜からこそ", "普通形 + からこそ", "通用口语/书面"]]}),

    ("o-yosoni", "N1", "grammar", "〜をよそに（不顾……/置之度外）", "をよそに", 5, ["Written"],
     [["noun", "Surroundings / Worry / Opposition (Noun)"], ["mark", "をよそに"]],
     "n1-sambon-yosoni", ["をよそに", "よそに", "心配をよそに"],
     "不顾…… / 把……置之度外（我行我素）",
     "表示完全不在意周围人的担心、反对、期待或喧嚣环境，依然按自己的节奏行动或出现截然不同的走势。",
     "前面多接「周囲の心配・親の反対・世間の批判・人々の期待」等外界目光或评价类名词！",
     "Ignoring ~ / Paying no heed to ~ (acting independently of others' concerns)",
     "Shows someone or something proceeding completely unaffected by surrounding worry, opposition, or expectations.",
     "周囲の心配・反対・期待などをまったく気にせず、別の動きをすることを表す書き言葉です。",
     [
         ("<ruby>親<rt>おや</rt></ruby>の<ruby>心配<rt>しんぱい</rt></ruby>をよそに、<ruby>息子<rt>むすこ</rt></ruby>は<ruby>一人<rt>ひとり</rt></ruby>で<ruby>世界一周<rt>せかいいっしゅう</rt></ruby>の<ruby>旅<rt>たび</rt></ruby>に<ruby>出<rt>で</rt></ruby>た。", "親の心配をよそに、息子は一人で世界一周の旅に出た。", "儿子不顾父母的担忧，独自踏上了环球之旅。", "Ignoring his parents' worries, the son set off alone around the world.", [["世界一周","せかいいっしゅう","trip around the world"]]),
         ("<ruby>周囲<rt>しゅうい</rt></ruby>の<ruby>反対<rt>はんたい</rt></ruby>をよそに、<ruby>計画<rt>けいかく</rt></ruby>は<ruby>予定<rt>よてい</rt></ruby>どおり<ruby>進<rt>すす</rt></ruby>められた。", "周囲の反対をよそに、計画は予定どおり進められた。", "不顾周围的反对声，计划仍按原定推进。", "Regardless of surrounding opposition, the plan proceeded as scheduled.", [["周囲","しゅうい","surroundings"]]),
         ("<ruby>都会<rt>とかい</rt></ruby>の<ruby>騒音<rt>そうおん</rt></ruby>をよそに、この<ruby>庭園<rt>ていえん</rt></ruby>だけは<ruby>静<rt>しず</rt></ruby>かだ。", "都会の騒音をよそに、この庭園だけは静かだ。", "将都市喧嚣置之度外，唯独这座庭园宁静如初。", "Apart from the city noise, this garden remains serene.", [["騒音","そうおん","noise"]]),
     ],
     {"trap_analysis": "看到名词「親の心配・周囲の反対・人々の期待・世間の批判」后接空格，90% 直接锁定「〜をよそに」！",
      "compare_table": [["句型", "前接核心词", "例句"], ["〜をよそに", "周围人的担心/反对/期待", "親の心配をよそに遊び回っている"], ["〜をものともせず", "困难/逆境/病痛（带赞叹）", "大怪我をものともせず出場した"]]}),

    ("nari-ni", "N1", "grammar", "〜なりに／〜なりの（按照……自身的水准尽力）", "なりに", 5, ["Polite", "Spoken", "Written"],
     [["noun", "Person / Role (私・子ども・初心者)"], ["mark", "なりに／なりの + Noun"]],
     "n1-mori-fastpass", ["なりに", "なりの", "私なりに", "自分なりに"],
     "按照……自己的方式/能力（虽不完美但已尽力）",
     "表示在自身当前的立场、年龄或能力范围内，尽可能发挥出相称的水准（我按我自己的方式努力了；小孩子也有小孩子的烦恼）。",
     "带有「虽然和顶尖专业人士没法比，但在自身条件下已经很用心/很合理」的谦逊与包容语感。",
     "In one's own way / Matching one's own level or capacity",
     "Expresses doing something or holding qualities appropriate to one's own position, age, or ability ('in my own way').",
     "「完璧ではないかもしれないが、その立場・能力に合わせて精一杯〜する」という意味です。",
     [
         ("<ruby>私<rt>わたし</rt></ruby>なりに<ruby>一生懸命<rt>いっしょうけんめい</rt></ruby><ruby>考<rt>かんが</rt></ruby>えて、<ruby>答え<rt>こたえ</rt></ruby>を<ruby>出<rt>だ</rt></ruby>しました。", "私なりに一生懸命考えて、答えを出しました。", "我按照自己的方式拼尽全力思考后得出了答案。", "I thought as hard as I could in my own way and reached an answer.", [["一生懸命","いっしょうけんめい","with all one's might"]]),
         ("<ruby>子<rt>こ</rt></ruby>どもには<ruby>子<rt>こ</rt></ruby>どもなりの<ruby>悩<rt>なや</rt></ruby>みがあるものだ。", "子どもには子どもなりの悩みがあるものだ。", "小孩子也有符合小孩子身份的烦恼啊。", "Children have their own worries suited to their age.", [["悩み","なやみ","worry / trouble"]]),
         ("<ruby>初心者<rt>しょしんしゃ</rt></ruby>なりに<ruby>工夫<rt>くふう</rt></ruby>して<ruby>作品<rt>さくひん</rt></ruby>を<ruby>仕上<rt>しあ</rt></ruby>げた。", "初心者なりに工夫して作品を仕上げた。", "作为初学者，我也动了番脑筋完成了作品。", "As a beginner, I used my own ingenuity to finish the piece.", [["工夫","くふう","ingenuity"]]),
     ],
     {"trap_analysis": "N1 高频辨析「AにはAなりの〜がある（A有符合A自身条件的……）」vs「〜なりに（按自身方式尽力）」。主语和「なりに」前的名词通常是同一个对象（私→私なりに、子ども→子どもなりの）！",
      "compare_table": [["句型", "用法", "例句"], ["N + なりに", "副词：按自身水准尽力", "自分なりに頑張った"], ["N + なりの + N", "定语：符合该身份的……", "プロなりのこだわり"]]}),

    ("tomo-naruto", "N1", "grammar", "〜ともなると／〜ともなれば", "ともなると", 5, ["Written", "Polite"],
     [["noun", "High Level / Major Scale / Season (Noun)"], ["mark", "ともなると／ともなれば"]],
     "n1-mori-fastpass", ["ともなると", "ともなれば", "にもなると"],
     "一旦到了……（高阶身份/重大规模/特定时节），自然就不同凡响",
     "表示当身份、规模、季节或阶段上升到相当高的层次时，随之而来的状况、责任或待遇自然与普通层次完全不同。",
     "前面必须接「程度高、规模大、有分量」的名词（一流企业、社长、全国冠军、严冬12月等），绝不接微小普通事物！",
     "Once it reaches the level of ~ (naturally brings extraordinary scale/status)",
     "Highlights that at a high rank, large scale, or peak season, circumstances naturally become much more serious or impressive.",
     "身分・規模・時期が特別なレベルに達すると、普通とは違う状況になることを表します。",
     [
         ("<ruby>一流<rt>いちりゅう</rt></ruby><ruby>企業<rt>きぎょう</rt></ruby>の<ruby>社長<rt>しゃちょう</rt></ruby>ともなると、1<ruby>日<rt>にち</rt></ruby>のスケジュールが<ruby>分刻<rt>ふんきざ</rt></ruby>みだ。", "一流企業の社長ともなると、1日のスケジュールが分刻みだ。", "一旦当上一流企业的总裁，每天的日程都是按分钟排满的。", "Once you reach the rank of president of a top firm, your schedule is packed by the minute.", [["一流","いちりゅう","top-tier"]]),
         ("12<ruby>月<rt>がつ</rt></ruby>ともなれば、<ruby>朝晩<rt>あさばん</rt></ruby>は<ruby>息<rt>いき</rt></ruby>が<ruby>白<rt>しろ</rt></ruby>くなるほど<ruby>寒<rt>さむ</rt></ruby>い。", "12月ともなれば、朝晩は息が白くなるほど寒い。", "一到了十二月，早晚冷得哈气都能成白雾。", "Once December arrives, mornings and evenings are cold enough to see your breath.", [["息","いき","breath"]]),
         ("<ruby>世界大会<rt>せかいたいかい</rt></ruby>ともなると、<ruby>選手<rt>せんしゅ</rt></ruby>たちの<ruby>実力<rt>じつりょく</rt></ruby>は<ruby>桁違<rt>けたちが</rt></ruby>いだ。", "世界大会ともなると、選手たちの実力は桁違いだ。", "一到世界大赛这个级别，选手们的实力就完全不在一个量级了。", "When it comes to a world championship, the athletes' skill is on another level.", [["桁違い","けたちがいの","on a completely different scale"]]),
     ],
     {"trap_analysis": "看到主语是「社長・プロ・世界大会・1000人規模・真冬」这类高规格名词，后半句强调“与一般情况大不相同”，必选「〜ともなると／〜ともなれば」！",
      "compare_table": [["句型", "前接要求", "核心语气"], ["〜ともなると", "高地位/大规模/极端季节", "达到这一档次，自然非同一般"], ["〜となると", "假设进入某状况（中性广泛）", "一说到要做某事，就……"]]}),

    ("ni-itaru", "N1", "grammar", "〜に至る／〜に至るまで（直至……/连……都）", "にいたる", 5, ["Written", "Polite"],
     [["noun", "Final Stage / Extreme Detail (Noun)"], ["mark", "｜"], ["verb", "V-dict"], ["mark", "に至る（まで・経緯）"]],
     "n1-mori-fastpass", ["に至る", "に至るまで", "に至った", "に至る経緯"],
     "发展到……地步；上至……下至……（无一遗漏）",
     "N1 极高频书面句型：①「〜に至る」＝经历漫长过程最终演变成某重大结果（辞職に至る＝最终辞职；成功に至る道）；②「AからBに至るまで」＝从头到尾、甚至连极细微处都涵盖在内。",
     "「〜に至るまで」经常只强调极端细微的一端（细部细节都一丝不苟：家具から食器に至るまで）。",
     "Reach the point of ~ / All the way down to ~ (including every last detail)",
     "Formal written pattern meaning (1) culminating in a major outcome after a process, or (2) covering an extreme range right down to tiny details (〜に至るまで).",
     "①ある経過の末に重大な結果に到達する、②「〜に至るまで」で細かい部分まで全て含まれることを表します。",
     [
         ("<ruby>長<rt>なが</rt></ruby>い<ruby>議論<rt>ぎろん</rt></ruby>の<ruby>末<rt>すえ</rt></ruby>、ついに<ruby>合意<rt>ごうい</rt></ruby>に<ruby>至<rt>いた</rt></ruby>った。", "長い議論の末、ついに合意に至った。", "经过漫长讨论，最终达成了协议。", "After lengthy debate, they finally reached an agreement.", [["合意","ごうい","agreement"]]),
         ("このホテルは<ruby>内装<rt>ないそう</rt></ruby>から<ruby>食器<rt>しょっき</rt></ruby>に<ruby>至<rt>いた</rt></ruby>るまで、すべて<ruby>和風<rt>わふう</rt></ruby>で<ruby>統一<rt>とういつ</rt></ruby>されている。", "このホテルは内装から食器に至るまで、すべて和風で統一されている。", "这家酒店从装潢直至餐具，全部统一为日式风格。", "Everything in this hotel, from interior design down to tableware, is unified in Japanese style.", [["統一","とういつ","unification"]]),
         ("<ruby>事故<rt>じこ</rt></ruby>に<ruby>至<rt>いた</rt></ruby>った<ruby>経緯<rt>けいい</rt></ruby>を<ruby>詳<rt>くわ</rt></ruby>しく<ruby>調<rt>しら</rt></ruby>べている。", "事故に至った経緯を詳しく調べている。", "正在详细调查最终酿成事故的来龙去脉。", "They are thoroughly investigating the chain of events leading up to the accident.", [["経緯","けいい","circumstances / sequence of events"]]),
     ],
     {"trap_analysis": "对比「〜に至るまで（全面覆盖到最细微之处）」与「〜に至っては（说到某极端例子更是惨不忍睹）」。前者强调无一遗漏，后者专挑一个最极端的负面反例猛批！",
      "compare_table": [["句型", "语义方向", "例句"], ["〜に至るまで", "全面覆盖直至细枝末节", "細部に至るまで丁寧に作る"], ["〜に至っては", "举出最极端的反面个案", "弟に至っては名前すら書けない"]]}),

    ("ni-itatte-wa", "N1", "grammar", "〜に至っては（至于……就更别提了）", "にいたっては", 4, ["Written"],
     [["noun", "Extreme Case (Noun)"], ["mark", "に至っては"]],
     "n1-mori-fastpass", ["に至っては", "にいたっては"],
     "至于……（极端例子）更是糟糕/离谱得没法说",
     "在列举整体情况已经很糟糕之后，再单独拎出一个最极端的代表个案，表达“连前面都那样了，至于这一项更是离谱到了极点”。",
     "几乎 95% 用于「负面、极差、令人吃惊」的极端反例，后半句常带「〜すら／〜さえ（连……都）」！",
     "When it comes to ~ (singling out the most extreme/worst case)",
     "Singles out an extreme example — almost always negative — to show just how bad the situation has gotten.",
     "特に極端な例（多くはマイナス評価）を取り上げて「〜の場合はさらにひどい」と強調します。",
     [
         ("<ruby>今年<rt>ことし</rt></ruby>はどの<ruby>部門<rt>ぶもん</rt></ruby>も<ruby>赤字<rt>あかじ</rt></ruby>だが、A<ruby>支店<rt>してん</rt></ruby>に<ruby>至<rt>いた</rt></ruby>っては<ruby>売上<rt>うりあげ</rt></ruby>が<ruby>半分<rt>はんぶん</rt></ruby>以下だ。", "今年はどの部門も赤字だが、A支店に至っては売上が半分以下だ。", "今年各部门都在亏损，至于 A 分店更是销售额腰斩一半以下。", "Every division is in the red this year, and as for Branch A, sales fell by more than half.", [["赤字","あかじ","deficit"]]),
         ("<ruby>最近<rt>さいきん</rt></ruby><ruby>物忘<rt>ものわす</rt></ruby>れがひどく、<ruby>昨日<rt>きのう</rt></ruby>に<ruby>至<rt>いた</rt></ruby>っては<ruby>自宅<rt>じたく</rt></ruby>の<ruby>鍵<rt>かぎ</rt></ruby>を<ruby>職場<rt>しょくば</rt></ruby>に<ruby>忘<rt>わす</rt></ruby>れた。", "最近物忘れがひどく、昨日に至っては自宅の鍵を職場に忘れた。", "最近健忘得厉害，昨天更是把家门钥匙忘在公司了。", "My forgetfulness has been terrible lately — yesterday I even left my house keys at work.", [["物忘れ","ものわすれ","forgetfulness"]]),
         ("<ruby>彼<rt>かれ</rt></ruby>は<ruby>遅刻<rt>ちこく</rt></ruby>が多く、<ruby>今週<rt>こんしゅう</rt></ruby>に<ruby>至<rt>いた</rt></ruby>っては3<ruby>回<rt>かい</rt></ruby>も<ruby>遅<rt>おく</rt></ruby>れた。", "彼は遅刻が多く、今週に至っては3回も遅れた。", "他老是迟到，这周更是迟到了足足三次。", "He is frequently late, and this week he was late three times.", [["遅刻","ちこく","tardiness"]]),
     ],
     {"trap_analysis": "看到前半句先铺垫普遍负面现象，后半句举出「具体某人/某地/某天」更夸张的惨状，必选「〜に至っては」！",
      "compare_table": [["句型", "功能", "例句"], ["〜に至っては", "拎出最极端的负面个例", "彼に至っては連絡さえない"], ["〜をはじめ", "举出最具代表性的正面首例", "東京をはじめ各地で開催"]]}),

    ("atte-no", "N1", "grammar", "〜あっての（正是有了……才有……）", "あっての", 5, ["Written", "Polite"],
     [["noun", "Indispensable Foundation (Noun 1)"], ["mark", "あっての"], ["noun", "Noun 2"]],
     "n1-mori-bakoso", ["あっての", "健康あっての", "お客様あっての"],
     "有了……才会有……（不可或缺的根本前提）",
     "连接两个名词「N1 あっての N2」，强调 N1 是 N2 赖以存在的绝对前提——没有 N1，N2 就无从谈起。多用于表达感恩、人生感悟或服务理念。",
     "前后两端几乎固定均为名词（例：健康あっての人生、家族あっての幸せ、お客様あっての商売）。",
     "Only possible thanks to ~ / Exists solely because of ~ (N1 あっての N2)",
     "Connects two nouns to declare N1 the indispensable foundation without which N2 cannot exist.",
     "「N1が存在して初めてN2が成り立つ」という、なくてはならない大前提を表します。",
     [
         ("<ruby>健康<rt>けんこう</rt></ruby>あっての<ruby>仕事<rt>しごと</rt></ruby>ですから、<ruby>無理<rt>むり</rt></ruby>はしないでください。", "健康あっての仕事ですから、無理はしないでください。", "有了健康才谈得上工作，所以千万别硬撑。", "Work is only possible if you have your health, so don't overdo it.", [["健康","けんこう","health"]]),
         ("お<ruby>客様<rt>きゃくさま</rt></ruby>あっての<ruby>商売<rt>しょうばい</rt></ruby>だということを<ruby>忘<rt>わす</rt></ruby>れてはならない。", "お客様あっての商売だということを忘れてはならない。", "绝不能忘记，有了顾客才会有我们的生意。", "We must never forget that our business exists only thanks to our customers.", [["商売","しょうばい","business"]]),
         ("ファンの<ruby>応援<rt>おうえん</rt></ruby>あっての<ruby>私<rt>わたし</rt></ruby>たちです。", "ファンの応援あっての私たちです。", "正是有了粉丝的支持，才有今天的我们。", "We are who we are only because of our fans' support.", [["応援","おうえん","cheering / support"]]),
     ],
     {"trap_analysis": "真题结构极其好认：只要看到「名词1 ＋ ＿＿ ＋ 名词2 ＋ だ／です」且表达“没有N1就没有N2”，1 秒秒杀「あっての」！",
      "compare_table": [["句型", "结构", "例句"], ["N1 あっての N2", "N1 是 N2 存在的前提", "信頼あっての契約だ"], ["N1 ならではの N2", "唯有 N1 才具备的独特魅力", "京都ならではの風景"]]}),

    ("ikan-de", "N1", "grammar", "〜いかんで／〜いかんにかかわらず", "いかんで", 5, ["Written", "Polite"],
     [["noun", "Variable Factor (Noun + の)"], ["mark", "いかんで（は）／いかんだ／いかんにかかわらず"]],
     "n1-mori-fastpass", ["いかんで", "いかんだ", "いかんにかかわらず", "いかんによらず"],
     "取决于……（〜次第的书面高阶版）；无论……如何（いかんにかかわらず）",
     "「次第」的 N1 硬核书面版：①「〜いかんで（は）／いかんだ」＝结果视某关键变量而定（谈判结果いかんで决定）；②「〜いかんにかかわらず／によらず」＝无论结果/理由如何，一律……。",
     "接名词时可加「の」也可省略（結果いかんで／結果のいかんにかかわらず），常见于公文、法律、商务声明。",
     "Depending on ~ (formal 次第) / Regardless of ~ (いかんにかかわらず)",
     "Formal N1 counterpart of 次第. Also very frequent in the fixed phrase 〜いかんにかかわらず ('regardless of the outcome/reason').",
     "「〜次第で」の硬い書き言葉です。「〜いかんにかかわらず（〜がどうであっても関係なく）」も超頻出です。",
     [
         ("<ruby>検査<rt>けんさ</rt></ruby>の<ruby>結果<rt>けっか</rt></ruby>いかんでは、<ruby>入院<rt>にゅういん</rt></ruby>が<ruby>必要<rt>ひつよう</rt></ruby>になるかもしれない。", "検査の結果いかんでは、入院が必要になるかもしれない。", "视检查结果如何，可能需要住院治疗。", "Depending on the test results, hospitalization may become necessary.", [["検査","けんさ","medical test"]]),
         ("<ruby>理由<rt>りゆう</rt></ruby>のいかんにかかわらず、<ruby>期限<rt>きげん</rt></ruby>を<ruby>過<rt>す</rt></ruby>ぎた<ruby>申請<rt>しんせい</rt></ruby>は<ruby>受<rt>う</rt></ruby>け<ruby>付<rt>つ</rt></ruby>けません。", "理由のいかんにかかわらず、期限を過ぎた申請は受け付けません。", "无论出于何种理由，逾期申请一律不予受理。", "Regardless of the reason, applications past the deadline will not be accepted.", [["申請","しんせい","application"]]),
         ("プロジェクトが<ruby>成功<rt>せいこう</rt></ruby>するかは、<ruby>今後<rt>こんご</rt></ruby>の<ruby>対応<rt>たいおう</rt></ruby>いかんだ。", "プロジェクトが成功するかは、今後の対応いかんだ。", "项目能否成功，取决于今后的应对举措。", "Whether the project succeeds depends on how we respond going forward.", [["今後","こんご","from now on"]]),
     ],
     {"trap_analysis": "看到公文/规则句里的「理由の＿＿にかかわらず」「結果＿＿では」，100% 锁定「いかん」！",
      "compare_table": [["句型", "中文意思", "高频搭配"], ["〜いかんで（は）", "取决于……", "結果いかんで・対応いかんで"], ["〜いかんにかかわらず", "无论……如何都一律", "理由のいかんにかかわらず"]]}),

    ("o-kinji-enai", "N1", "grammar", "〜を禁じ得ない（禁不住……）", "をきんじえない", 5, ["Written"],
     [["noun", "Emotion Noun (驚き・涙・怒り・同情)"], ["mark", "を禁じ得ない"]],
     "n1-mori-fastpass", ["を禁じ得ない", "禁じ得ない", "同情を禁じ得ない", "驚きを禁じ得ない"],
     "禁不住…… / 难以抑制（某种强烈情感）",
     "字面意为“无法禁止内心的某种情绪涌上心头”，属于极高雅正式的书面语，表达发自内心的震惊、悲痛、愤怒、同情或钦佩。",
     "前面只能接「感情名词」（驚き・涙・怒り・同情・悲しみ・感動），绝不能接动作名词或食物（×笑いを…可以，×ご飯を…错）！",
     "Cannot suppress / Cannot help feeling ~ (formal emotional response)",
     "Elevated written expression meaning one cannot hold back a surge of emotion (shock, sympathy, outrage, tears).",
     "「驚き・怒り・同情・涙」などの強い感情を抑えることができないという硬い書き言葉です。",
     [
         ("<ruby>被災者<rt>ひさいしゃ</rt></ruby>の<ruby>現状<rt>げんじょう</rt></ruby>を<ruby>知<rt>し</rt></ruby>り、<ruby>同情<rt>どうじょう</rt></ruby>を<ruby>禁<rt>きん</rt></ruby>じ<ruby>得<rt>え</rt></ruby>ない。", "被災者の現状を知り、同情を禁じ得ない。", "得知受灾群众的现状，禁不住深表同情。", "Learning of the disaster victims' plight, I cannot help feeling deep sympathy.", [["同情","どうじょう","sympathy"]]),
         ("あの<ruby>事件<rt>じけん</rt></ruby>の<ruby>真相<rt>しんそう</rt></ruby>を<ruby>聞<rt>き</rt></ruby>いて、<ruby>驚<rt>おどろ</rt></ruby>きを<ruby>禁<rt>きん</rt></ruby>じ<ruby>得<rt>え</rt></ruby>なかった。", "あの事件の真相を聞いて、驚きを禁じ得なかった。", "听闻那起事件的真相，令人震惊不已。", "Hearing the truth behind that incident, I could not hide my shock.", [["真相","しんそう","the truth"]]),
         ("<ruby>無責任<rt>むせきにん</rt></ruby>な<ruby>発言<rt>はつげん</rt></ruby>に対して、<ruby>怒<rt>いか</rt></ruby>りを<ruby>禁<rt>きん</rt></ruby>じ<ruby>得<rt>え</rt></ruby>ない。", "無責任な発言に対して、怒りを禁じ得ない。", "面对如此不负责任的发言，实在令人愤慨难抑。", "I cannot suppress my anger at such an irresponsible remark.", [["無責任","むせきにん","irresponsible"]]),
     ],
     {"trap_analysis": "N1 看到「驚き・同情・怒り・涙・悲しみ＋を＿＿」的固定情感句尾，直接秒选「禁じ得ない」！",
      "compare_table": [["句型", "前接要求", "语体"], ["N + を禁じ得ない", "感情名词（驚き・同情・怒り）", "新闻/社论/高阶书面"], ["Vて + たまらない", "动词/形容词（うれしくて〜）", "通用口语/书面"]]}),

    ("o-yoginaku-sareru", "N1", "grammar", "〜を余儀なくされる（被迫不得不……）", "をよぎなくされる", 5, ["Written"],
     [["noun", "Action Noun (中止・変更・避難・撤退)"], ["mark", "を余儀なくされる"]],
     "n1-mori-fastpass", ["を余儀なくされる", "を余儀なくされた", "余儀なく"],
     "被迫不得不……（新闻公文中的「〜ざるを得ない」）",
     "表示由于天灾、危机、经济衰退等完全不可抗拒的外部压力，被迫采取某种不情愿的重大措施（被迫停业、被迫撤离、被迫修改方案）。主动使役式「〜を余儀なくさせる」意为“迫使某方不得不……”。",
     "前接两字汉字动作名词（中止・延期・閉店・変更・避難・撤退），是 N1 新闻阅读的常客！",
     "Be forced to ~ / Left with no choice but ~ (formal news phrasing)",
     "Formal news/official phrasing meaning external crises (disasters, downturns) leave no choice but to cancel, close, or retreat.",
     "やむを得ない事情により「〜せざるを得ない状況に追い込まれる」ことを表すニュース・新聞の定番表現です。",
     [
         ("<ruby>記録的<rt>きろくてき</rt></ruby>な<ruby>大雨<rt>おおあめ</rt></ruby>で、イベントは<ruby>中止<rt>ちゅうし</rt></ruby>を<ruby>余儀<rt>よぎ</rt></ruby>なくされた。", "記録的な大雨で、イベントは中止を余儀なくされた。", "受破纪录暴雨影响，活动被迫取消。", "Due to record-breaking heavy rain, the event was forced to cancel.", [["記録的","きろくてき","record-breaking"]]),
         ("<ruby>経営<rt>けいえい</rt></ruby><ruby>悪化<rt>あっか</rt></ruby>により、<ruby>老舗<rt>しにせ</rt></ruby>の<ruby>店<rt>みせ</rt></ruby>が<ruby>閉店<rt>へいてん</rt></ruby>を<ruby>余儀<rt>よぎ</rt></ruby>なくされた。", "経営悪化により、老舗の店が閉店を余儀なくされた。", "因经营恶化，这家老字号店铺被迫关门歇业。", "Due to worsening finances, the long-established shop was forced to close.", [["老舗","しにせ","long-established shop"]]),
         ("<ruby>予想外<rt>よそうがい</rt></ruby>のトラブルで、<ruby>計画<rt>けいかく</rt></ruby>の<ruby>大幅<rt>おおはば</rt></ruby>な<ruby>変更<rt>へんこう</rt></ruby>を<ruby>余儀<rt>よぎ</rt></ruby>なくされている。", "予想外のトラブルで、計画の大幅な変更を余儀なくされている。", "因突发意外故障，目前正被迫大幅修改计划。", "Unexpected trouble is forcing a major revision of the plan.", [["大幅","おおはば","drastic / large-scale"]]),
     ],
     {"trap_analysis": "对比「Vない词干＋ざるを得ない」与「动作名词＋を余儀なくされる」：含义几乎一致，纯粹靠前接词性（动词 vs 名词）一秒定胜负！",
      "compare_table": [["句型", "前接词性", "例句"], ["〜を余儀なくされる", "动作名词（中止・閉店・避難）", "撤退を余儀なくされた"], ["〜ざるを得ない", "动词ない词干（せざるを得ない）", "撤退せざるを得なかった"]]}),

    ("o-motte", "N1", "grammar", "〜をもって（以……为手段 / 以……为时间节点）", "をもって", 5, ["Written", "Polite"],
     [["noun", "Means / Deadline / Date (Noun)"], ["mark", "をもって（もちまして）"]],
     "n1-mori-fastpass", ["をもって", "をもちまして", "本日をもって"],
     "以……（郑重手段）；于……（正式截止/结束时间点）",
     "正式公告与致辞里的最高频句型：①「本日をもちまして閉店いたします」（以今日为节点正式结束）；②「誠意をもって対応する」（以诚意/书面形式正式应对）。",
     "商务致词常用敬语体「〜をもちまして」（例：以上をもちまして閉会いたします＝以上宣告闭幕）。",
     "By means of ~ / Effective as of [date] (formal announcements)",
     "Formal written/ceremonial equivalent of で: marks either an official method/attitude (書面をもって) or an official closing/ending date (本日をもって).",
     "改まったお知らせや式典で「〜の手段で」「〜を区切り（終了時点）として」を表す硬い表現です。",
     [
         ("<ruby>本日<rt>ほんじつ</rt></ruby>をもちまして、<ruby>今年度<rt>こんねんど</rt></ruby>の<ruby>受付<rt>うけつけ</rt></ruby>を<ruby>終了<rt>しゅうりょう</rt></ruby>いたします。", "本日をもちまして、今年度の受付を終了いたします。", "本年度的报名受理将于今日正式截止。", "As of today, we are closing applications for this fiscal year.", [["今年度","こんねんど","this fiscal year"]]),
         ("<ruby>試験<rt>しけん</rt></ruby>の<ruby>結果<rt>けっか</rt></ruby>は<ruby>書面<rt>しょめん</rt></ruby>をもってご<ruby>通知<rt>つうち</rt></ruby>いたします。", "試験の結果は書面をもってご通知いたします。", "考试结果将以书面形式正式通知您。", "Exam results will be notified formally in writing.", [["書面","しょめん","in writing"]]),
         ("<ruby>誠意<rt>せいい</rt></ruby>をもって<ruby>お客様<rt>きゃくさま</rt></ruby>の<ruby>要望<rt>ようぼう</rt></ruby>にお<ruby>応<rt>こた</rt></ruby>えします。", "誠意をもってお客様の要望にお応えします。", "我们将怀着诚意回应顾客的诉求。", "We will respond to customer requests with utmost sincerity.", [["誠意","せいい","sincerity"]]),
     ],
     {"trap_analysis": "看到「本日／今月末／以上＋＿＿終了いたします」或「書面／誠意／全力＋＿＿」，秒选「をもって／をもちまして」！",
      "compare_table": [["用法", "高频搭配", "含义"], ["时间节点", "本日をもって・以上をもちまして", "于此时正式结束/生效"], ["郑重手段", "書面をもって・誠意をもって", "以……方式/态度"]]}),

    ("zu-niwa-okanai", "N1", "grammar", "〜ずにはおかない（必定会……/绝不会善罢甘休）", "ずにはおかない", 5, ["Written"],
     [["verb", "Verb ない形词干 + ずにはおかない"], ["mark", "｜"], ["verb", "する → せずにはおかない"]],
     "n1-mori-fastpass", ["ずにはおかない", "ないではおかない", "せずにはおかない"],
     "必定会让…… / 绝不……不罢休（必然引起某种效果或坚定意志）",
     "两大核心义：①某作品或言行极具感染力，必然令受众产生某种反应（令人感动、发笑、深思：読む人を感動させずにはおかない）；②说话人铁了心一定要做到（绝不善罢甘休）。",
     "切勿与「〜ずにはいられない（自己忍不住想做某事）」混淆：「ずにはおかない」常接使役动词（感動させずにはおかない＝必定让人感动）或表坚决意志！同样牢记「する→せずにはおかない」。",
     "Never fails to ~ / Inevitably makes people ~ / Determined to ~",
     "Strong literary pattern meaning either something inevitably moves/impacts everyone who experiences it, or the speaker is determined to see X done.",
     "①見る人・聞く人に必ずある反応を起こさせる、②「絶対に〜してやる」という強い決意を表します。",
     [
         ("その<ruby>映画<rt>えいが</rt></ruby>のラストは、<ruby>見<rt>み</rt></ruby>る<ruby>人<rt>ひと</rt></ruby>を<ruby>感動<rt>かんどう</rt></ruby>させずにはおかない。", "その映画のラストは、見る人を感動させずにはおかない。", "那部电影的结局必定会让每位观众热泪盈眶。", "The ending of that film never fails to deeply move viewers.", [["感動","かんどう","deep emotion"]]),
         ("<ruby>彼<rt>かれ</rt></ruby>のユーモアは、<ruby>誰<rt>だれ</rt></ruby>をも<ruby>笑<rt>わら</rt></ruby>わせずにはおかない。", "彼のユーモアは、誰をも笑わせずにはおかない。", "他的幽默总能逗得每个人忍俊不禁。", "His humor never fails to make everyone laugh.", [["笑わせる","わらわせる","to make someone laugh"]]),
         ("これだけの<ruby>不正<rt>ふせい</rt></ruby>があったのだから、<ruby>真相<rt>しんそう</rt></ruby>を<ruby>明<rt>あき</rt></ruby>らかにせずにはおかない。", "これだけの不正があったのだから、真相を明らかにせずにはおかない。", "既然发生了如此严重的舞弊，我绝不查明真相不罢休。", "Given such misconduct, we will not rest until the truth is uncovered.", [["不正","ふせい","misconduct"]]),
     ],
     {"trap_analysis": "N1 双胞胎秒杀法：主语是「作品/言行」＋「使役形（〜させ）」→ 必选「ずにはおかない」；主语是「我（自己情绪失控忍不住）」→ 选「ずにはいられない」！",
      "compare_table": [["句型", "主语与视角", "例句"], ["〜ずにはおかない", "事物必然引发他人反应 / 坚定决心", "見る人を泣かせずにはおかない"], ["〜ずにはいられない", "自己克制不住内心的冲动", "その話を聞いて泣かずにはいられなかった"]]}),

    ("to-atte", "N1", "grammar", "〜とあって（正因为是特殊的……，难怪……）", "とあって", 4, ["Written", "Polite"],
     [["verb", "V / い-adj (Plain)"], ["mark", "｜"], ["noun", "Noun / な-adj (no だ)"], ["mark", "とあって"]],
     "n1-mori-fastpass", ["とあって", "とあっては", "人気とあって"],
     "正因为（罕见/特别的契机），所以理所当然地呈现出热闹/非凡的盛况",
     "常用于新闻报道或旁观描写，说明因为具备某个特别吸引人或罕见的条件（十年一遇、免费开放、人气明星登场），现场理所当然地人山人海或出现特殊反响。",
     "后半句多描述「客观盛况/普遍反响」，不用于个人琐碎借口或命令！名词和な形容词直接接「とあって」（去掉だ）。",
     "Because of the special occasion/fact that ~ (naturally drawing big reaction)",
     "Explains an extraordinary turnout or reaction by citing a special, rare, or exciting reason — common in news reporting.",
     "「〜という特別な理由があるので、当然〜という盛況・結果になっている」と客観的に述べる表現です。",
     [
         ("<ruby>人気<rt>にんき</rt></ruby><ruby>歌手<rt>かしゅ</rt></ruby>の10<ruby>年<rt>ねん</rt></ruby>ぶりのライブとあって、チケットは<ruby>一瞬<rt>いっしゅん</rt></ruby>で<ruby>売<rt>う</rt></ruby>り<ruby>切<rt>き</rt></ruby>れた。", "人気歌手の10年ぶりのライブとあって、チケットは一瞬で売り切れた。", "正因为是人气歌手睽违十年的演唱会，门票瞬间售罄。", "Being the popular singer's first concert in 10 years, tickets sold out in an instant.", [["売り切れる","うりきれる","to sell out"]]),
         ("<ruby>入場<rt>にゅうじょう</rt></ruby><ruby>無料<rt>むりょう</rt></ruby>とあって、<ruby>会場<rt>かいじょう</rt></ruby>は<ruby>多<rt>おお</rt></ruby>くの<ruby>家族連<rt>かぞくづ</rt></ruby>れでにぎわった。", "入場無料とあって、会場は多くの家族連れでにぎわった。", "因为免费入场，会场挤满了众多携家带口的游客。", "With admission being free, the venue bustled with families.", [["にぎわう","にぎわう","to be bustling"]]),
         ("<ruby>大型<rt>おおがた</rt></ruby><ruby>連休<rt>れんきゅう</rt></ruby>の<ruby>初日<rt>しょにち</rt></ruby>とあって、<ruby>高速道路<rt>こうそくどうろ</rt></ruby>は<ruby>大渋滞<rt>だいじゅうたい</rt></ruby>だ。", "大型連休の初日とあって、高速道路は大渋滞だ。", "正值长假第一天，高速公路大排长龙。", "Being the first day of the long holiday, the expressway is heavily congested.", [["連休","れんきゅう","consecutive holidays"]]),
     ],
     {"trap_analysis": "看到新闻口吻的「無料・初日・10年ぶり・限定＋＿＿、大勢の人が集まった／売り切れた」，直接锁「とあって」！",
      "compare_table": [["句型", "适用语境", "例句"], ["〜とあって", "特殊盛事/原因引发客观盛况", "最終日とあって長蛇の列ができた"], ["〜だけあって", "称赞名副其实的高品质", "有名店だけあっておいしい"]]}),

    ("ni-atte", "N1", "grammar", "〜にあって（身处……特殊时代/逆境之中）", "にあって", 4, ["Written"],
     [["noun", "Era / Crisis / Situation (Noun)"], ["mark", "にあって（も）"]],
     "n1-sambon-yosoni", ["にあって", "にあっても", "状況にあって"],
     "身处……（特殊的时代背景、严峻逆境或重要岗位）之中",
     "「〜において」的进一步深化，强调人或组织正置身于一个非常特殊、艰难或关键的时代/处境之下（身处战乱之中、面对危机依然冷静）。加「も」表让步「即便身处逆境也……」。",
     "前接抽象宏观的时代、处境或角色名词（不況・危機・現代社会・指導者の立場），不接普通物理地点（×図書館にあって本を読む）。",
     "Situated in [a special era/crisis/position] (even amid ~)",
     "Elevated equivalent of において emphasizing a remarkable era, hardship, or critical position. 〜にあっても means 'even amid such adversity'.",
     "特別な時代・厳しい状況・重要な立場の中に置かれていることを表す改まった表現です。",
     [
         ("どんなに<ruby>厳<rt>きび</rt></ruby>しい<ruby>状況<rt>じょうきょう</rt></ruby>にあっても、<ruby>希望<rt>きぼう</rt></ruby>を<ruby>捨<rt>す</rt></ruby>てなかった。", "どんなに厳しい状況にあっても、希望を捨てなかった。", "无论身处多么严峻的逆境之中，都没有放弃希望。", "No matter how harsh the circumstances, they never gave up hope.", [["希望","きぼう","hope"]]),
         ("デジタル<ruby>化<rt>か</rt></ruby>が<ruby>進<rt>すす</rt></ruby>む<ruby>現代<rt>げんだい</rt></ruby>にあって、<ruby>手書<rt>てが</rt></ruby>きの<ruby>手紙<rt>てがみ</rt></ruby>には<ruby>特別<rt>とくべつ</rt></ruby>な<ruby>温<rt>あたた</rt></ruby>かみがある。", "デジタル化が進む現代にあって、手書きの手紙には特別な温かみがある。", "在数字化飞速发展的现代社会，手写书信有着格外的温度。", "In today's increasingly digital era, handwritten letters carry a special warmth.", [["温かみ","あたたかみ","warmth"]]),
         ("<ruby>危機的<rt>ききてき</rt></ruby>な<ruby>局面<rt>きょくめん</rt></ruby>にあって、<ruby>彼女<rt>かのじょ</rt></ruby>は<ruby>冷静<rt>れいせい</rt></ruby>な<ruby>判断<rt>はんたん</rt></ruby>を<ruby>下<rt>くだ</rt></ruby>した。", "危機的な局面にあって、彼女は冷静な判断を下した。", "身处危急关头，她做出了冷静的决断。", "In a critical situation, she made a calm decision.", [["局面","きょくめん","phase / situation"]]),
     ],
     {"trap_analysis": "看到「厳しい状況・不況・現代社会・危機＋＿＿も（让步）」，必选「にあって（も）」！",
      "compare_table": [["句型", "前接范围", "例句"], ["〜にあって（も）", "时代、危机、特殊境遇", "どんな逆境にあっても諦めない"], ["〜において", "时间、场所、领域（最广泛）", "東京において開催される"]]}),

    ("naradewa-no", "N1", "grammar", "〜ならではの（唯有……才独具的魅力）", "ならではの", 5, ["Polite", "Written", "Spoken"],
     [["noun", "Unique Place / Season / Person (Noun)"], ["mark", "ならではの + Noun / ならではだ"]],
     "n1-mori-bakoso", ["ならではの", "ならでは", "ならではだ"],
     "唯有……才独有的 / 只有……才能体会到的（高度赞叹）",
     "高度称赞某种优点、风味、风景或创意是前项对象所独一无二、别处绝对体验不到的（京都独有的风情、老店独具的匠心、春天特有的美味）。",
     "几乎 100% 用于「正面高度赞美」，绝不用于贬义缺点（×田舎ならではの不便さ → 不自然）。",
     "Unique to ~ / Found nowhere else but ~ (high praise)",
     "Praises a special quality, flavor, or charm that can only be experienced through N and nowhere else.",
     "「他では味わえない、〜だからこそ生まれる特別な良さ」を褒める表現です。",
     [
         ("これは<ruby>地元<rt>じもと</rt></ruby>の<ruby>新鮮<rt>しんせん</rt></ruby>な<ruby>食材<rt>しょくざい</rt></ruby>ならではの<ruby>味<rt>あじ</rt></ruby>ですね。", "これは地元の新鮮な食材ならではの味ですね。", "这真是唯有当地新鲜食材才独具的美味啊。", "This is a flavor unique to fresh local ingredients.", [["食材","しょくざい","ingredients"]]),
         ("<ruby>老舗<rt>しにせ</rt></ruby>ならではのきめ<ruby>細<rt>こま</rt></ruby>やかなサービスに<ruby>感動<rt>かんどう</rt></ruby>した。", "老舗ならではのきめ細やかなサービスに感動した。", "被老字号独有的细致周到服务深深打动。", "I was moved by the attentive service unique to a long-established shop.", [["きめ細かい","きめこまかい","meticulous"]]),
         ("<ruby>発想<rt>はっそう</rt></ruby>の<ruby>面白<rt>おもしろ</rt></ruby>さは、やはり<ruby>彼<rt>かれ</rt></ruby>ならではだ。", "発想の面白さは、やはり彼ならではだ。", "构思之妙，果然唯有他才能想得出来。", "Such imaginative thinking is truly unique to him.", [["発想","はっそう","idea / conception"]]),
     ],
     {"trap_analysis": "对比「N1 あっての N2（没有N1就没有N2，前提）」与「N1 ならではの N2（只有N1才有的独特魅力，赞美）」。看到风景、美食、手艺、创意赞叹选「ならではの」！",
      "compare_table": [["句型", "核心关系", "例句"], ["N1 ならではの N2", "独一无二的正面魅力", "春ならではの味覚"], ["N1 あっての N2", "不可或缺的存在前提", "家族あっての幸せ"]]}),

    ("ka-to-omoikiya", "N1", "grammar", "〜かと思いきや（原以为……没想到竟然……）", "かとおもいきや", 4, ["Written", "Spoken"],
     [["verb", "Sentence Plain Form (V / Adj / Nだ)"], ["mark", "かと思いきや"]],
     "n1-mori-fastpass", ["かと思いきや", "かと思えば", "と思いきや"],
     "原以为……谁知竟然……（大出意料的反转）",
     "表示说话人刚才还笃定会朝某个方向发展，紧接着现实却来了个出乎意料的急转弯（以为雨停了结果又下起瓢泼大雨；以为会输没想到最后逆转获胜）。",
     "后半句必须是已经发生、令人意外的事实，不能接说话人自己的主观打算或命令。",
     "Just when I thought ~, unexpectedly ~ (surprising plot twist)",
     "Expresses an abrupt, unexpected twist that overturns what the speaker had just assumed was happening.",
     "「〜だと思ったのに、予想を完全に裏切る意外な展開になった」という驚きを表します。",
     [
         ("<ruby>雨<rt>あめ</rt></ruby>がやんだかと<ruby>思<rt>おも</rt></ruby>いきや、また<ruby>激<rt>はげ</rt></ruby>しく<ruby>降<rt>ふ</rt></ruby>り<ruby>出<rt>だ</rt></ruby>した。", "雨がやんだかと思いきや、また激しく降り出した。", "原以为雨停了，谁知转眼又瓢泼般下了起来。", "Just when I thought the rain had stopped, it started pouring again.", [["激しく","はげしく","intensely"]]),
         ("もう<ruby>負<rt>ま</rt></ruby>けかと<ruby>思<rt>おも</rt></ruby>いきや、<ruby>最後<rt>さいご</rt></ruby>の1<ruby>分<rt>ぷん</rt></ruby>で<ruby>逆転<rt>ぎゃくてん</rt></ruby><ruby>勝利<rt>しょうり</rt></ruby>した。", "もう負けかと思いきや、最後の1分で逆転勝利した。", "原以为输定了，没想到在最后一分钟绝地反杀获胜！", "Just when we thought we'd lost, we pulled off a comeback victory in the final minute.", [["逆転","ぎゃくてん","comeback / reversal"]]),
         ("<ruby>難<rt>むずか</rt></ruby>しい<ruby>問題<rt>もんだい</rt></ruby>かと<ruby>思<rt>おも</rt></ruby>いきや、<ruby>意外<rt>いがい</rt></ruby>と<ruby>簡単<rt>かんたん</rt></ruby>に<ruby>解<rt>と</rt></ruby>けた。", "難しい問題かと思いきや、意外と簡単に解けた。", "还以为是道难题，没想到意外地轻松解开了。", "I thought it was a tough problem, yet surprisingly I solved it easily.", [["意外と","いがいと","surprisingly"]]),
     ],
     {"trap_analysis": "看到前半句是「以为结束了/赢了/停了」，后半句出现「なんと・意外にも・また」引出反转结果，必选「〜かと思いきや」！",
      "compare_table": [["句型", "含义", "例句"], ["〜かと思いきや", "原以为A，谁料意外反转成B", "寝たかと思いきや起きてゲームをしていた"], ["〜かと思ったら", "刚发生A立刻接着B（速度快）", "家に着いたかと思ったら電話が鳴った"]]}),

    ("gotoki", "N1", "grammar", "〜ごとき／〜ごとく（像……那样 / 区区……之辈）", "ごとき", 4, ["Written"],
     [["noun", "Noun + の"], ["mark", "ごとき + Noun ／ ごとく（副词）"]],
     "n1-mori-fastpass", ["ごとき", "ごとく", "私ごとき", "嵐のごとく"],
     "如……一般（文语比喻）；区区……之流（谦虚自贬或轻蔑）",
     "源于古语「如し」的两大 N1 书面用法：①文雅比喻「〜のごとく／ごとき」（光阴似箭＝光陰矢のごとし；如暴风雨般＝嵐のごとく）；②谦抑或轻蔑「私ごときが（区区在下怎敢……）」。",
     "修饰名词用「ごとき」，修饰动词用「ごとく」，结句用「ごとし」。名词后通常带「の」，但谦卑自贬时常直接说「私ごとき」。",
     "Like ~ (literary simile) / Mere ~ like me (humble or dismissive)",
     "Classical literary pattern: (1) poetic simile 'like ~' (ごとく / ごとき); (2) humble or dismissive 'a mere ~ like me' (私ごとき).",
     "文語調の表現で、①「〜のように（比喩）」、②「〜程度のつまらないもの（謙遜・軽蔑）」の2用法があります。",
     [
         ("<ruby>私<rt>わたし</rt></ruby>ごときがこのような<ruby>大役<rt>たいやく</rt></ruby>を<ruby>務<rt>つと</rt></ruby>めてよろしいのでしょうか。", "私ごときがこのような大役を務めてよろしいのでしょうか。", "像我这样微不足道的人，担此重任真的合适吗？", "Is someone as humble as me truly worthy of such a major role?", [["大役","たいやく","major role"]]),
         ("<ruby>彼<rt>かれ</rt></ruby>は<ruby>嵐<rt>あらし</rt></ruby>のごとく<ruby>現<rt>あらわ</rt></ruby>れ、あっという<ruby>間<rt>ま</rt></ruby>に<ruby>去<rt>さ</rt></ruby>っていった。", "彼は嵐のごとく現れ、あっという間に去っていった。", "他如暴风雨般现身，转瞬间又离去了。", "He appeared like a storm and vanished in an instant.", [["嵐","あらし","storm"]]),
         ("<ruby>予言<rt>よげん</rt></ruby>どおり、すべては<ruby>計画<rt>けいかく</rt></ruby>のごとく<ruby>進<rt>すす</rt></ruby>んだ。", "予言どおり、すべては計画のごとく進んだ。", "正如预言一般，一切都如计划般顺利推进。", "Just as predicted, everything unfolded as planned.", [["予言","よげん","prediction"]]),
     ],
     {"trap_analysis": "N1 考场看形态辨功能：修饰动词（〜＿＿現れた）选「ごとく」；修饰名词或自谦作主语（私＿＿が）选「ごとき」！",
      "compare_table": [["形态", "语法功能", "例句"], ["〜ごとく", "修饰动词（如……般地）", "飛ぶがごとく走り去った"], ["〜ごとき", "修饰名词 / 自谦轻蔑", "私ごときにできる仕事ではない"]]}),

    ("soba-kara", "N1", "grammar", "〜そばから（刚……紧接着就……，白费工夫）", "そばから", 4, ["Spoken", "Written"],
     [["verb", "Verb 辞书形 / た形"], ["mark", "そばから"]],
     "n1-mori-fastpass", ["そばから", "覚えるそばから", "片付けるそばから"],
     "刚做完……转身就……（反复徒劳、白费力气）",
     "表示刚做完前项动作，紧接着马上又恢复原状或出现让人无奈的结果，而且这种令人头疼的循环不断反复（刚背完单词转身就忘、刚收拾好房间孩子又弄乱）。",
     "只能用于「反复发生的无奈负面循环」，绝不能用于一次性事件（×ドアを開けたそばから客が来た → 错，应用「とたんに」）。",
     "No sooner do I ~ than ~ (endless frustrating cycle)",
     "Describes a frustratingly repetitive cycle where your effort is undone the moment you finish (forgetting words right as you memorize them).",
     "「〜した直後にすぐ元の状態に戻ってしまう」という、何度も繰り返される徒労感を表します。",
     [
         ("<ruby>新<rt>あたら</rt></ruby>しい<ruby>単語<rt>たんご</rt></ruby>を<ruby>覚<rt>おぼ</rt></ruby>えるそばから、<ruby>次々<rt>つぎつぎ</rt></ruby>と<ruby>忘<rt>わす</rt></ruby>れてしまう。", "新しい単語を覚えるそばから、次々と忘れてしまう。", "新单词刚背下来，转身就接二连三忘光了。", "No sooner do I memorize new words than I forget them one after another.", [["次々と","つぎつぎと","one after another"]]),
         ("<ruby>部屋<rt>へや</rt></ruby>を<ruby>片付<rt>かたづ</rt></ruby>けるそばから、<ruby>子<rt>こ</rt></ruby>どもがおもちゃを<ruby>散<rt>ち</rt></ruby>らかす。", "部屋を片付けるそばから、子どもがおもちゃを散らかす。", "房间刚收拾利索，孩子转身就把玩具扔得满地都是。", "The moment I tidy the room, the kids scatter their toys all over again.", [["散らかす","ちらかす","to scatter / make a mess"]]),
         ("<ruby>給料<rt>きゅうりょう</rt></ruby>が<ruby>入<rt>はい</rt></ruby>るそばから、<ruby>生活費<rt>せいかつひ</rt></ruby>で消えていく。", "給料が入るそばから、生活費で消えていく。", "工资刚一到账，转眼就被生活费花光了。", "As fast as my paycheck comes in, it disappears on living expenses.", [["給料","きゅうりょう","salary"]]),
     ],
     {"trap_analysis": "区分「〜そばから（反复徒劳循环，接V辞书形/た形）」与「〜た途端に（单次瞬间突变，只接Vた形）」。看到「覚える・片付ける・掃除する＋忘れる・散らかす」这种循环无奈，必选「そばから」！",
      "compare_table": [["句型", "次数与语感", "例句"], ["〜そばから", "多次反复、徒劳无奈", "掃除するそばから汚される"], ["〜た途端に", "单次发生的瞬间意外", "立ち上がった途端にめまいがした"]]}),

    ("te-yamanai", "N1", "grammar", "〜てやまない（由衷……不已 / 衷心祝愿）", "てやまない", 4, ["Written", "Polite"],
     [["verb", "Emotion / Wish Verb て形 (願う・祈る・尊敬する・愛する)"], ["mark", "やまない"]],
     "n1-mori-bakoso", ["てやまない", "願ってやまない", "祈ってやまない", "尊敬してやまない"],
     "衷心……不已 / 始终深深……（庄重诚挚的情感祝愿）",
     "字面意为“某种深沉情感永不止息”，用于演讲、致辞、信函结语，表达发自肺腑的敬仰、热爱、期待或祝福（衷心祝愿贵公司繁荣昌盛）。",
     "前接动词高度固定为表达深挚情感或祝愿的动词：「願う・祈る・期待する・尊敬する・愛する・感謝する」！",
     "Deeply and endlessly ~ (sincere formal wish or admiration)",
     "Elevated ceremonial closing expression pairing exclusively with heartfelt verbs of wishing, praying, respecting, or loving.",
     "「心からずっと〜し続けている」という深い願い・尊敬・感謝を表す改まった表現です。",
     [
         ("<ruby>貴社<rt>きしゃ</rt></ruby>のますますのご<ruby>発展<rt>はってん</rt></ruby>を<ruby>心<rt>こころ</rt></ruby>よりお<ruby>祈<rt>いの</rt></ruby>りしてやみません。", "貴社のますますのご発展を心よりお祈りしてやみません。", "衷心祝愿贵公司事业蒸蒸日上。", "We sincerely pray for your company's continued prosperity.", [["貴社","きしゃ","your company (formal)"]]),
         ("<ruby>一日<rt>いちにち</rt></ruby>も<ruby>早<rt>はや</rt></ruby>い<ruby>復興<rt>ふっこう</rt></ruby>を<ruby>願<rt>ねが</rt></ruby>ってやまない。", "一日も早い復興を願ってやまない。", "由衷期盼灾区早日重建复兴。", "We earnestly hope for the earliest possible recovery.", [["復興","ふっこう","reconstruction / recovery"]]),
         ("<ruby>恩師<rt>おんし</rt></ruby>の<ruby>誠実<rt>せいじつ</rt></ruby>な<ruby>人柄<rt>ひとがら</rt></ruby>を、今でも<ruby>尊敬<rt>そんけい</rt></ruby>してやまない。", "恩師の誠実な人柄を、今でも尊敬してやまない。", "至今我仍对恩师诚挚的人品敬仰不已。", "Even today, I deeply admire my mentor's sincere character.", [["恩師","おんし","respected teacher"]]),
     ],
     {"trap_analysis": "看到句尾前出现「願って・祈って・期待して・尊敬して・愛して」，几乎 100% 锁定「〜てやまない」！",
      "compare_table": [["高频固定搭配", "中文意思"], ["願って / 祈ってやまない", "衷心祝愿/祈盼不已"], ["尊敬して / 愛してやまない", "深切敬仰/热爱不已"]]}),

    ("nashi-ni-wa", "N1", "grammar", "〜なしには〜ない（如果没有……就绝不可能……）", "なしには", 5, ["Written", "Polite"],
     [["noun", "Essential Noun"], ["mark", "｜"], ["verb", "V-dict + こと"], ["mark", "なしには 〜ない"]],
     "n1-mori-fastpass", ["なしには", "なしでは", "抜きにしては"],
     "如果没有……就绝不可能……（不可或缺的必要条件）",
     "「〜がなければ〜できない」的正式书面强调版，强调前项是达成后项不可或缺的核心条件。句尾必与否定或不可能表达呼应（できない・語れない・成り立たない）。",
     "「〜なしには」后面必须呼应否定表达；若仅表示“不带/不做某事（肯定句）”，则用「〜なしで」（例：予約なしで入れます）。",
     "Without ~, it is impossible to ~ (indispensable condition)",
     "Formal written double-negative emphasis stating that without N, the outcome cannot possibly be achieved. Must pair with a negative predicate.",
     "「〜がなければ絶対に〜できない」と必要不可欠な条件を強調する書き言葉です。後ろには否定表現が来ます。",
     [
         ("<ruby>国民<rt>こくみん</rt></ruby>の<ruby>理解<rt>りかい</rt></ruby>なしには、この<ruby>改革<rt>かいかく</rt></ruby>は<ruby>成功<rt>せいこう</rt></ruby>しないだろう。", "国民の理解なしには、この改革は成功しないだろう。", "如果没有国民的理解，这项改革恐怕难以成功。", "Without public understanding, this reform will likely not succeed.", [["改革","かいかく","reform"]]),
         ("<ruby>事前<rt>じぜん</rt></ruby>の<ruby>許可<rt>きょか</rt></ruby>なしには、ここへ<ruby>立<rt>た</rt></ruby>ち<ruby>入<rt>い</rt></ruby>ることはできない。", "事前の許可なしには、ここへ立ち入ることはできない。", "未经事先许可，绝对不得入内。", "Without prior permission, one cannot enter here.", [["立ち入る","たちいる","to enter / trespass"]]),
         ("<ruby>彼女<rt>かのじょ</rt></ruby>の<ruby>協力<rt>きょうりょく</rt></ruby>なしには、<ruby>今<rt>いま</rt></ruby>の<ruby>成果<rt>せいか</rt></ruby>は<ruby>得<rt>え</rt></ruby>られなかった。", "彼女の協力なしには、今の成果は得られなかった。", "要是没有她的协助，绝不可能取得今天的成果。", "Without her cooperation, we could never have achieved these results.", [["成果","せいか","results / achievement"]]),
     ],
     {"trap_analysis": "看到句尾是「〜できない・〜語れない・〜成り立たない」这类不可能否定，且前项为核心条件名词，首选「〜なしには」或「〜抜きにしては」！",
      "compare_table": [["句型", "句尾要求", "例句"], ["〜なしには", "必须呼应否定/不可能", "努力なしには合格できない"], ["〜なしで", "肯定句（不带/不用……）", "砂糖なしでコーヒーを飲む"]]}),
]

assert len(N1_COURSES) == 20, f"Expected 20 N1 courses, got {len(N1_COURSES)}"

async def gen_mp3(sem, text, out_path: Path):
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

async def run_audio(jobs):
    sem = asyncio.Semaphore(6)
    res = await asyncio.gather(*[gen_mp3(sem, t, p) for t, p in jobs])
    ok = sum(1 for r in res if r)
    print(f"[n1-audio] generated/verified {ok}/{len(res)} sentence MP3s")
    if ok != len(res):
        raise RuntimeError(f"N1 audio incomplete: {ok}/{len(res)}")

def main():
    idx_doc = json.loads((COURSES_DIR / "index.json").read_text(encoding="utf-8"))
    tag_doc = json.loads((QUIZ_DIR / "tag_index.json").read_text(encoding="utf-8"))
    items = [x for x in idx_doc.get("items", []) if x["level"] != "N1"]
    tag_index = tag_doc.get("tags", {})

    pool = load_real_jlpt_pool()
    used_ids = set()
    audio_jobs = []

    for c in N1_COURSES:
        (slug, level, cat, title_ja, reading_ja, freq_stars, registers, formation, linked_lec, kws,
         zh_mean, zh_exp, zh_pit, en_mean, en_exp, ja_mean, examples, deep_dive) = c
        tag_key = f"grammar:{slug}"
        qs, total_in_bank = pick_questions(level, kws, pool, used_ids)
        tag_index[tag_key] = {"tag": tag_key, "level": level, "total_in_bank": total_in_bank, "questions": qs}

        sh_exs, zh_exs, zht_exs, en_exs, ja_exs = [], [], [], [], []
        for idx, (ruby_html, plain_ja, zh_t, en_t, vocab_list) in enumerate(examples, 1):
            mp3_rel = f"/api/learn/media/courses/{slug}_{idx}.mp3"
            audio_jobs.append((plain_ja, MEDIA_COURSES / f"{slug}_{idx}.mp3"))
            sh_exs.append({"id": f"{slug}_{idx}", "ruby_html": ruby_html, "plain_ja": plain_ja, "audio_url": mp3_rel,
                           "vocab": [{"word": w, "reading": r, "en": m} for (w, r, m) in vocab_list]})
            zh_exs.append({"translation": zh_t})
            zht_exs.append({"translation": to_zh_hant(zh_t)})
            en_exs.append({"translation": en_t})
            ja_exs.append({"note": ja_mean})

        shared_doc = {
            "slug": slug, "level": level, "category": cat, "title_ja": title_ja, "reading_ja": reading_ja,
            "freq_stars": freq_stars, "registers": registers,
            "formation": [{"kind": k, "text": t} for (k, t) in formation],
            "jlpt_tags": [level, tag_key], "linked_lecture_slug": linked_lec,
            "available_locales": ["zh-Hans", "zh-Hant", "en", "ja"],
            "has_premium_deep_dive": True,
            "license": "100% Original JCode JLPT Curriculum (All Rights Reserved).",
            "examples": sh_exs,
        }
        (SHARED_DIR / f"{slug}.json").write_text(json.dumps(shared_doc, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_DIRS["zh-Hans"] / f"{slug}.json").write_text(json.dumps({
            "locale": "zh-Hans", "track": "kanji-sphere-track", "core_meaning": zh_mean, "explanation": zh_exp,
            "pitfall": zh_pit, "examples": zh_exs, "premium_deep_dive": deep_dive,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_DIRS["zh-Hant"] / f"{slug}.json").write_text(json.dumps({
            "locale": "zh-Hant", "track": "kanji-sphere-track", "core_meaning": to_zh_hant(zh_mean),
            "explanation": to_zh_hant(zh_exp), "pitfall": to_zh_hant(zh_pit), "examples": zht_exs,
            "premium_deep_dive": translate_deep_dive_hant(deep_dive),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_DIRS["en"] / f"{slug}.json").write_text(json.dumps({
            "locale": "en", "track": "non-kanji-track", "core_meaning": en_mean, "explanation": en_exp,
            "pitfall": en_exp, "examples": en_exs,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        (LOC_DIRS["ja"] / f"{slug}.json").write_text(json.dumps({
            "locale": "ja", "track": "ja-immersion-track", "core_meaning": ja_mean, "explanation": ja_mean,
            "pitfall": "", "examples": ja_exs,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        items.append({
            "slug": slug, "level": level, "category": cat, "title_ja": title_ja, "reading_ja": reading_ja,
            "freq_stars": freq_stars, "registers": registers, "linked_lecture_slug": linked_lec,
            "available_locales": ["zh-Hans", "zh-Hant", "en", "ja"], "has_premium": True,
            "summary": {"zh-Hans": zh_mean, "zh-Hant": to_zh_hant(zh_mean), "en": en_mean, "ja": ja_mean},
            "quiz_count": len(qs), "total_in_bank": total_in_bank,
        })

    idx_out = {
        "version": 3,
        "total": len(items),
        "levels": {lvl: sum(1 for x in items if x["level"] == lvl) for lvl in ("N5", "N4", "N3", "N2", "N1")},
        "categories": {
            "grammar": sum(1 for x in items if x.get("category") != "confusable"),
            "confusable": sum(1 for x in items if x.get("category") == "confusable"),
        },
        "items": items,
    }
    (COURSES_DIR / "index.json").write_text(json.dumps(idx_out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (QUIZ_DIR / "tag_index.json").write_text(json.dumps({"version": 3, "tags": tag_index}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    asyncio.run(run_audio(audio_jobs))
    print(f"[done] total courses={len(items)} | levels={idx_out['levels']}")

if __name__ == "__main__":
    main()
