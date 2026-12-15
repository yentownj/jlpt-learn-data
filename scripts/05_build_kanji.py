#!/usr/bin/env python3
"""
Build the complete 2,136 Joyo Kanji dataset (JLPT N5-N1) from open-license sources:
- KANJIDIC2 (CC BY-SA 4.0): grade, jlpt, freq, strokes, radical, on/kun readings, meanings
- KanjiVG (CC BY-SA 3.0): clean SVG stroke paths + kvg:element component decomposition
- JMdict Common (CC BY-SA 4.0): 4-6 high-frequency words per kanji
- Unicode Unihan: kVietnamese (Hán Việt) + kSimplifiedVariant (中日字形差异)
- Local jlpt-hub real past papers (ocr-bank.js + library.json + explain.js): up to 3 real JLPT kanji questions per kanji

Outputs (isolated open-data layer in data/kanji/):
- data/kanji/index.json          (2,136 lightweight entries for fast filtering/search/flashcards)
- data/kanji/radicals.json       (Kangxi radicals present in Joyo Kanji)
- data/kanji/buckets/{00..31}.json (32 compact deterministic buckets: ord(char) % 32)
"""
import gzip
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
OUT_DIR = ROOT / "data" / "kanji"
BUCKETS_DIR = OUT_DIR / "buckets"
HUB_DATA = Path("/Volumes/UDrive/ToolYoYo/JCode/Code/jlpt-hub/data")

OUT_DIR.mkdir(parents=True, exist_ok=True)
BUCKETS_DIR.mkdir(parents=True, exist_ok=True)

# 214 Kangxi radical characters (1-indexed)
KANGXI_RADICALS = (
    " 一丨丶丿乙亅二亠人儿入八冂冖冫几凵刀力勹匕匚匸十卜卩厂厶又"
    "口囗土士夂夊夕大女子宀寸小尢尸屮山川工己巾干幺广廴廾弋弓彐彡彳"
    "心戈戸手支攴文斗斤方无日曰月木欠止歹殳毋比毛氏气水火爪父爻爿片牙牛犬"
    "玄玉瓜瓦甘生用田疋疒癶白皮皿目矛矢石示禸禾穴立"
    "竹米糸缶网羊羽老而耒耳聿肉臣自至臼舌舛舟艮色艸虍虫血行衣襾"
    "見角言谷豆豕豸貝赤走足身車辛辰辵邑酉釆里"
    "金長門阜隶隹雨青非面革韋韭音頁風飛食首香"
    "馬骨高髟鬥鬯鬲鬼魚鳥鹵鹿麥麻黃黍黑黹黽鼎鼓鼠鼻齊齒龍龜龠"
)

# High-frequency Sino-Japanese false friends (中日同形异义词) keyed by constituent kanji
FALSE_FRIENDS = [
    ("手紙", "てがみ", "信件（并非卫生纸）"),
    ("勉強", "べんきょう", "学习（并非勉强）"),
    ("大丈夫", "だいじょうぶ", "没关系 / 不要紧（并非大丈夫）"),
    ("新聞", "しんぶん", "报纸（并非泛指新闻）"),
    ("娘", "むすめ", "女儿 / 姑娘（并非母亲）"),
    ("湯", "ゆ", "热水 / 温泉水（并非喝的汤）"),
    ("汽車", "きしゃ", "蒸汽火车（并非汽车）"),
    ("愛人", "あいじん", "情妇 / 婚外情人（慎用！爱人请说「恋人/配偶者」）"),
    ("迷惑", "めいわく", "麻烦 / 打扰（并非迷惑不解）"),
    ("真剣", "しんけん", "认真 / 严肃（并非真剑）"),
    ("得意", "とくい", "擅长 / 拿手（并非贬义洋洋得意）"),
    ("丈夫", "じょうぶ", "结实 / 身体健康（并非丈夫）"),
    ("結構", "けっこう", "足够了 / 相当不错 / 不用谢绝（并非结构）"),
    ("無理", "むり", "办不到 / 勉强（并非无理取闹）"),
    ("用意", "ようい", "准备（并非意图）"),
    ("床", "ゆか", "地板（睡觉的床是「ベッド」）"),
    ("切手", "きって", "邮票（并非切手）"),
    ("怪我", "けが", "受伤（并非责怪我）"),
    ("階段", "かいだん", "楼梯（并非阶段）"),
    ("大家", "おおや", "房东（并非所有人）"),
    ("遠慮", "えんりょ", "客气 / 谢绝（并非深谋远虑）"),
    ("関心", "かんしん", "兴趣 / 关注（并非关心照顾）"),
    ("気持", "きもち", "心情 / 感受"),
    ("演出", "えんしゅつ", "导演 / 编排效果（并非登台演出）"),
    ("便宜", "べんぎ", "便利 / 方便（并非价格便宜）"),
    ("是非", "ぜひ", "务必 / 一定（并非是非对错）"),
    ("人間", "にんげん", "人类 / 人（并非人世间）"),
    ("邪魔", "じゃま", "打扰 / 碍事（并非邪魔歪道）"),
    ("経理", "けいり", "会计 / 财务（并非经理）"),
    ("社長", "しゃちょう", "公司总裁 / 总经理"),
]
FF_BY_KANJI = defaultdict(list)
for w, rd, note in FALSE_FRIENDS:
    for ch in w:
        FF_BY_KANJI[ch].append({"word": w, "reading": rd, "note": note})

# Simple component meanings for non-kanji learners
RADICAL_HINTS = {
    "亻": "person", "人": "person", "木": "tree / wood", "氵": "water", "水": "water",
    "火": "fire", "灬": "fire", "口": "mouth", "日": "sun / day", "月": "moon / flesh",
    "言": "speech / words", "訁": "speech", "心": "heart / mind", "忄": "heart",
    "手": "hand", "扌": "hand", "土": "earth / ground", "女": "woman", "子": "child",
    "宀": "roof / house", "竹": "bamboo", "糸": "thread / silk", "金": "metal / gold",
    "門": "gate", "雨": "rain", "食": "food / eat", "飠": "food", "車": "vehicle",
    "辶": "road / walk", "彳": "step", "目": "eye", "耳": "ear", "足": "foot",
    "田": "rice field", "山": "mountain", "石": "stone", "力": "power / strength",
    "刀": "knife / blade", "刂": "knife", "貝": "shell / money", "艸": "grass", "艹": "grass",
    "广": "shelter", "病": "illness", "疒": "sickness", "禾": "grain", "米": "rice",
    "馬": "horse", "鳥": "bird", "魚": "fish", "虫": "insect", "犬": "dog", "犭": "animal",
    "衣": "clothes", "衤": "clothes", "示": "altar / spirit", "礻": "spirit",
    "阝": "mound / village", "頁": "head / page", "見": "see", "走": "run",
}

def parse_unihan():
    """Extract kVietnamese (Hán Việt), kSimplifiedVariant (including via kJapaneseOldVariant), and kHangul from Unihan.zip."""
    viet = {}
    simp = {}
    jp_old = {}
    hangul = {}
    with zipfile.ZipFile(CACHE / "Unihan.zip") as zf:
        if "Unihan_Readings.txt" in zf.namelist():
            for line in zf.read("Unihan_Readings.txt").decode("utf-8").splitlines():
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 3:
                    continue
                ch = chr(int(parts[0][2:], 16))
                if parts[1] == "kVietnamese":
                    viet[ch] = parts[2].split()[0].upper()
                elif parts[1] == "kHangul":
                    hangul[ch] = parts[2].split()[0].split(":")[0]
        if "Unihan_Variants.txt" in zf.namelist():
            for line in zf.read("Unihan_Variants.txt").decode("utf-8").splitlines():
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 3:
                    continue
                ch = chr(int(parts[0][2:], 16))
                m = re.search(r"U\+([0-9A-F]{4,5})", parts[2])
                if not m:
                    continue
                target = chr(int(m.group(1), 16))
                if parts[1] == "kSimplifiedVariant" and target != ch:
                    simp[ch] = target
                elif parts[1] in ("kJapaneseOldVariant", "kTraditionalVariant", "kZVariant") and target != ch:
                    jp_old.setdefault(ch, target)

    # Resolve Japanese Shinjitai (e.g. 駅 -> 驛 -> 驿 & DỊCH)
    for ch, old_ch in jp_old.items():
        if ch not in simp:
            if old_ch in simp and simp[old_ch] != ch:
                simp[ch] = simp[old_ch]
        if ch not in viet and old_ch in viet:
            viet[ch] = viet[old_ch]
        if ch not in hangul and old_ch in hangul:
            hangul[ch] = hangul[old_ch]

    # Common Hán Việt overrides missing in Unihan (e.g. radical-level characters)
    for ch, hv in {"食": "THỰC", "駅": "DỊCH", "飲": "ẨM", "飯": "PHẠN", "語": "NGỮ", "読": "ĐỘC", "書": "THƯ", "話": "THOẠI", "聞": "VĂN", "見": "KIẾN", "行": "HÀNH", "来": "LAI", "学": "HỌC", "校": "HIỆU", "時": "THỜI", "間": "GIAN", "電": "ĐIỆN", "車": "XA"}.items():
        viet.setdefault(ch, hv)

    print(f"[unihan] kVietnamese={len(viet)}, kSimplifiedVariant={len(simp)}, kHangul={len(hangul)}")
    return viet, simp, hangul

def parse_kanjidic2():
    """Parse all 2,136 Joyo Kanji (grade 1-6, 8) from kanjidic2.xml.gz."""
    items = []
    with gzip.open(CACHE / "kanjidic2.xml.gz", "rb") as f:
        for _ev, elem in ET.iterparse(f, events=("end",)):
            if elem.tag != "character":
                continue
            lit = elem.findtext("literal") or ""
            misc = elem.find("misc")
            grade_t = misc.findtext("grade") if misc is not None else None
            grade = int(grade_t) if grade_t and grade_t.isdigit() else 99
            if grade not in (1, 2, 3, 4, 5, 6, 8):
                elem.clear()
                continue

            strokes_t = misc.findtext("stroke_count") if misc is not None else "0"
            strokes = int(strokes_t) if strokes_t and strokes_t.isdigit() else 0
            freq_t = misc.findtext("freq") if misc is not None else None
            freq = int(freq_t) if freq_t and freq_t.isdigit() else 9999
            old_jlpt_t = misc.findtext("jlpt") if misc is not None else None
            old_jlpt = int(old_jlpt_t) if old_jlpt_t and old_jlpt_t.isdigit() else 0

            rad_no = 0
            rad_el = elem.find("radical")
            if rad_el is not None:
                for rv in rad_el.findall("rad_value"):
                    if rv.attrib.get("rad_type") == "classical" and rv.text and rv.text.isdigit():
                        rad_no = int(rv.text)
                        break

            on_list, kun_list = [], []
            meanings = {"en": [], "es": [], "fr": [], "pt": []}
            rm = elem.find("reading_meaning")
            if rm is not None:
                for rmg in rm.findall("rmgroup"):
                    for r in rmg.findall("reading"):
                        rt = r.attrib.get("r_type")
                        if rt == "ja_on" and r.text:
                            on_list.append(r.text)
                        elif rt == "ja_kun" and r.text:
                            kun_list.append(r.text)
                    for m in rmg.findall("meaning"):
                        mlang = m.attrib.get("m_lang", "en")
                        if mlang in meanings and m.text:
                            meanings[mlang].append(m.text)

            items.append({
                "char": lit,
                "code": f"{ord(lit):05x}",
                "grade": grade,
                "old_jlpt": old_jlpt,
                "freq": freq,
                "strokes": strokes,
                "radical_no": rad_no,
                "radical": KANGXI_RADICALS[rad_no] if 1 <= rad_no < len(KANGXI_RADICALS) else lit,
                "onyomi": on_list[:6],
                "kunyomi": kun_list[:6],
                "meanings": {k: v[:5] for k, v in meanings.items() if v},
            })
            elem.clear()

    # Assign modern 5-level JLPT (N5 ~103, N4 ~200, N3 ~350, N2 ~400, N1 ~1,083 -> total 2,136)
    # Sort deterministically by (old_jlpt priority, grade, freq, strokes)
    def priority_key(x):
        # old JLPT 4 -> N5 core, 3 -> N4/N3, 2 -> N3/N2, 1/0 -> N1
        oj = x["old_jlpt"]
        oj_rank = {4: 0, 3: 1, 2: 2, 1: 3, 0: 4}.get(oj, 4)
        return (oj_rank, x["grade"], x["freq"], x["strokes"], ord(x["char"]))

    items.sort(key=priority_key)
    for idx, it in enumerate(items):
        if idx < 103:
            it["level"] = "N5"
        elif idx < 303:
            it["level"] = "N4"
        elif idx < 653:
            it["level"] = "N3"
        elif idx < 1053:
            it["level"] = "N2"
        else:
            it["level"] = "N1"

    lvl_counts = defaultdict(int)
    for it in items:
        lvl_counts[it["level"]] += 1
    print(f"[kanjidic2] Joyo Kanji={len(items)} | levels={dict(lvl_counts)}")
    return items

def parse_kanjivg(target_codes: set):
    """Extract stroke paths and component trees for target kanji codes from kanjivg.xml.gz."""
    strokes_by_code = {}
    comps_by_code = {}
    with gzip.open(CACHE / "kanjivg.xml.gz", "rb") as f:
        for _ev, elem in ET.iterparse(f, events=("end",)):
            if elem.tag != "kanji":
                continue
            kid = elem.attrib.get("id", "")
            m = re.search(r"([0-9a-f]{4,5})$", kid)
            if not m:
                elem.clear()
                continue
            code = m.group(1).zfill(5)
            if code not in target_codes:
                elem.clear()
                continue

            paths = []
            for p in elem.iter("path"):
                d = p.attrib.get("d")
                if d:
                    paths.append(d)
            strokes_by_code[code] = paths

            # Extract immediate & major child kvg:element values excluding self
            self_ch = chr(int(code, 16))
            seen_c = []
            for g in elem.iter("g"):
                el = None
                for k, v in g.attrib.items():
                    if k.endswith("element"):
                        el = v
                        break
                if el and el != self_ch and len(el) == 1 and el not in seen_c:
                    seen_c.append(el)
            comps_by_code[code] = seen_c[:6]
            elem.clear()

    print(f"[kanjivg] matched strokes={len(strokes_by_code)}/{len(target_codes)}")
    return strokes_by_code, comps_by_code

def parse_jmdict_words(target_chars: set):
    """Map each Joyo Kanji to up to 6 high-frequency words from JMdict Common."""
    jm_file = sorted(CACHE.glob("jmdict-eng-common*.json"))[-1]
    data = json.loads(jm_file.read_text(encoding="utf-8"))
    words_by_char = defaultdict(list)

    for w in data.get("words", []):
        kanji_forms = [k["text"] for k in w.get("kanji", []) if k.get("common") or len(w.get("kanji", [])) == 1]
        if not kanji_forms:
            continue
        ktext = kanji_forms[0]
        if len(ktext) > 5:
            continue
        kana_forms = [k["text"] for k in w.get("kana", [])]
        reading = kana_forms[0] if kana_forms else ""
        senses = w.get("sense", [])
        if not senses:
            continue
        glosses = [g["text"] for g in senses[0].get("gloss", []) if g.get("lang") == "eng"][:2]
        if not glosses:
            continue
        en_meaning = "; ".join(glosses)
        is_common = any(k.get("common") for k in w.get("kanji", []))
        entry = {"word": ktext, "reading": reading, "en": en_meaning, "score": (10 if is_common else 0) + (5 if len(ktext) <= 2 else 2)}

        for ch in set(ktext):
            if ch in target_chars:
                words_by_char[ch].append(entry)

    out = {}
    for ch, arr in words_by_char.items():
        # Deduplicate & pick top 6 concise common words
        arr.sort(key=lambda x: (-x["score"], len(x["word"]), x["word"]))
        seen = set()
        picked = []
        for item in arr:
            if item["word"] in seen:
                continue
            seen.add(item["word"])
            picked.append({"word": item["word"], "reading": item["reading"], "en": item["en"]})
            if len(picked) == 6:
                break
        out[ch] = picked
    print(f"[jmdict] kanji with common vocab={len(out)}/{len(target_chars)}")
    return out

def load_real_kanji_questions(target_chars: set, char_level_map: dict):
    """Extract real JLPT Kanji reading/writing/vocab questions from jlpt-hub/data."""
    raw = (HUB_DATA / "ocr-bank.js").read_text(encoding="utf-8").strip()
    ocr = json.loads(raw[raw.index("{"):].rstrip(";"))
    lib = json.loads((HUB_DATA / "library.json").read_text(encoding="utf-8"))
    ak_map = {e["id"]: e["answerKey"]["sections"] for e in lib.get("exams", []) if (e.get("answerKey") or {}).get("sections")}
    eraw = (HUB_DATA / "explain.js").read_text(encoding="utf-8").strip()
    exp_map = json.loads(eraw[eraw.index("{"):].rstrip(";"))

    q_by_kanji = defaultdict(list)
    total_vocab_qs = 0

    for eid, ex in sorted(ocr.items()):
        lvl = eid.split("-")[0]
        if lvl not in ("N5", "N4", "N3", "N2", "N1"):
            continue
        sections = ak_map.get(eid)
        if not sections:
            continue
        subjects = ex.get("subjects") or []
        vocab_s = {i for i, s in enumerate(subjects) if "語彙" in (s.get("name") or "") or "文字" in (s.get("name") or "")}
        if not vocab_s:
            continue
        ex_exp = exp_map.get(eid) or {}

        for q in ex.get("questions") or []:
            if q.get("bad") or q.get("low"):
                continue
            s, n = q.get("s"), q.get("n")
            if s not in vocab_s or n is None or s >= len(sections):
                continue
            prompt = (q.get("prompt") or "").strip()
            opts = q.get("options") or []
            if not prompt or len(opts) != 4 or any(not str(o).strip() for o in opts):
                continue
            nums = sections[s].get("nums") or []
            if n < 1 or n > len(nums):
                continue
            ans_s = str(nums[n - 1]).strip()
            if ans_s not in ("1", "2", "3", "4"):
                continue
            ans_idx = int(ans_s) - 1
            exp_txt = ex_exp.get(f"{s}:{n}") or ""
            total_vocab_qs += 1

            # Priority weight: kanji appears in underlined/quoted target or correct option or explanation
            ans_opt = str(opts[ans_idx])
            qobj = {
                "id": f"{eid}-s{s}-q{n}",
                "exam_id": eid,
                "level": lvl,
                "q_no": n,
                "prompt": prompt,
                "options": [str(o).strip() for o in opts],
                "answer": ans_idx,
                "explain_zh": exp_txt,
            }

            # Match kanji inside answer option, prompt, or 【考点】 prefix of explanation
            focus_zone = ans_opt + " " + exp_txt[:45]
            all_chars = set(ch for ch in (prompt + ans_opt) if ch in target_chars)
            lvl_num = {"N5": 5, "N4": 4, "N3": 3, "N2": 2, "N1": 1}.get(lvl, 3)
            for ch in all_chars:
                score = 1
                if ch in ans_opt:
                    score += 10
                if ch in focus_zone:
                    score += 8
                if exp_txt:
                    score += 3
                target_lvl_num = {"N5": 5, "N4": 4, "N3": 3, "N2": 2, "N1": 1}.get(char_level_map.get(ch, "N3"), 3)
                dist = abs(lvl_num - target_lvl_num)
                if dist == 0:
                    score += 24
                elif dist == 1:
                    score += 12
                q_by_kanji[ch].append((score, qobj))

    # Deduplicate & pick up to 3 best questions per kanji
    out = {}
    for ch, pairs in q_by_kanji.items():
        pairs.sort(key=lambda x: (-x[0], x[1]["exam_id"], x[1]["q_no"]))
        seen = set()
        picked = []
        for _sc, qobj in pairs:
            if qobj["id"] in seen:
                continue
            seen.add(qobj["id"])
            picked.append(qobj)
            if len(picked) == 3:
                break
        out[ch] = {"total_in_bank": len(pairs), "questions": picked}
    print(f"[kanji-quiz] scanned {total_vocab_qs} vocab/kanji past questions -> matched {len(out)}/{len(target_chars)} Joyo Kanji")
    return out

def main():
    viet_map, simp_map, hangul_map = parse_unihan()
    items = parse_kanjidic2()
    target_codes = {it["code"] for it in items}
    target_chars = {it["char"] for it in items}
    char_level_map = {it["char"]: it["level"] for it in items}

    strokes_map, comps_map = parse_kanjivg(target_codes)
    words_map = parse_jmdict_words(target_chars)
    quiz_map = load_real_kanji_questions(target_chars, char_level_map)

    # Also build level fallback quiz pool for rare N1 kanji that haven't appeared in OCR vocab yet
    level_fallback_qs = defaultdict(list)
    for it in items:
        ch = it["char"]
        if ch in quiz_map and quiz_map[ch]["questions"]:
            if len(level_fallback_qs[it["level"]]) < 12:
                level_fallback_qs[it["level"]].append(quiz_map[ch]["questions"][0])

    buckets = defaultdict(dict)
    index_entries = []
    rad_counts = defaultdict(int)

    for it in items:
        ch = it["char"]
        code = it["code"]
        bkey = f"{ord(ch) % 32:02d}"
        rad_counts[it["radical_no"]] += 1

        hv = viet_map.get(ch, "")
        zh_s = simp_map.get(ch, "")
        comps = [{"char": c, "hint": RADICAL_HINTS.get(c, "")} for c in comps_map.get(code, [])]
        qpack = quiz_map.get(ch)
        if not qpack:
            fb = level_fallback_qs.get(it["level"], [])[:3]
            qpack = {"total_in_bank": len(fb), "questions": fb, "is_level_sample": True}

        detail = {
            "char": ch,
            "code": code,
            "level": it["level"],
            "grade": it["grade"],
            "freq": it["freq"] if it["freq"] < 9999 else None,
            "strokes": it["strokes"],
            "radical": it["radical"],
            "radical_no": it["radical_no"],
            "onyomi": it["onyomi"],
            "kunyomi": it["kunyomi"],
            "meanings": it["meanings"],
            "han_viet": hv,
            "hangul": hangul_map.get(ch, ""),
            "zh_simplified": zh_s,
            "zh_false_friends": FF_BY_KANJI.get(ch, [])[:3],
            "components": comps,
            "stroke_paths": strokes_map.get(code, []),
            "words": words_map.get(ch, []),
            "quiz": qpack,
        }
        buckets[bkey][ch] = detail

        index_entries.append({
            "c": ch,
            "l": it["level"],
            "s": it["strokes"],
            "r": it["radical"],
            "rn": it["radical_no"],
            "on": it["onyomi"][:2],
            "kun": it["kunyomi"][:2],
            "en": (it["meanings"].get("en") or [])[:2],
            "vi": hv,
            "zh": zh_s,
        })

    # Write 32 buckets
    for bkey, bdict in sorted(buckets.items()):
        (BUCKETS_DIR / f"{bkey}.json").write_text(
            json.dumps(bdict, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    # Write radicals summary
    rad_list = []
    for rn, cnt in sorted(rad_counts.items()):
        if 1 <= rn < len(KANGXI_RADICALS):
            rc = KANGXI_RADICALS[rn]
            rad_list.append({"no": rn, "char": rc, "hint": RADICAL_HINTS.get(rc, ""), "count": cnt})
    (OUT_DIR / "radicals.json").write_text(
        json.dumps({"version": 1, "radicals": rad_list}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Write compact index
    idx_payload = {
        "version": 1,
        "total": len(index_entries),
        "levels": {lvl: sum(1 for x in index_entries if x["l"] == lvl) for lvl in ("N5", "N4", "N3", "N2", "N1")},
        "radicals": rad_list,
        "items": index_entries,
    }
    (OUT_DIR / "index.json").write_text(
        json.dumps(idx_payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"[done] 2,136 Joyo Kanji packaged into index.json + radicals.json + 32 buckets!")

if __name__ == "__main__":
    main()
