"""Checks that the Korean books keep to the words of their level (needs `pip install kiwipiepy`).

Usage: python tools/check_korean.py
The graded list (한국어 학습용 어휘 목록, National Institute of Korean Language) is fetched once from Wiktionary.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kiwipiepy import Kiwi
from tales3_ko import TALES3_KO
from tales4 import TALES4_KO

LIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "korean_words.json")
LONGEST = 12
# everyday words that the list leaves out or that the analysis takes apart
EASY = set("땅속 막내딸 계 못생기다 열다섯 밤새 가벼워지다 날아다니다 뛰어가다 올리다 반지의 열여섯 빨개지다 예뻐지다 집집 집주인 얼굴색 강물 초록색 회색 갈색 치즈 독일 톰 이게 돌다 뛰어나오다 뛰어다니다 뛰어내리다 뛰어들다 벌거벗다 윗옷 옷장 비다 새롭다 실 사냥 그러다 쥐이다 무서워하다 도둑들 오만 오십 수천".split())


def grades():
    if not os.path.exists(LIST):
        base, out = "Wiktionary:Basic Korean Vocabulary List", {}
        titles = "|".join([base] + [f"{base}/{n}" for n in (500, 1000, 1500, 2000, 3000, 4000, 5000, 6000, 8000, 9000, "Above 10k")])
        url = "https://en.wiktionary.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", formatversion=2, redirects=1, prop="revisions", rvprop="content", rvslots="main", titles=titles))
        pages = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "EbookReader/1.0"}), timeout=30))["query"]["pages"]
        for p in pages:
            for w, g in re.findall(r"ko-linker\|([^|}]+)(?:\|[^}]*)?\}\} - ([ABC])", p["revisions"][0]["slots"]["main"]["content"]):
                w = re.sub(r"\d+$", "", w)
                out[w] = min(out.get(w, "Z"), g)
        assert len(out) > 5000
        os.makedirs(os.path.dirname(LIST), exist_ok=True)
        with open(LIST, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)
    with open(LIST, encoding="utf-8") as f:
        return json.load(f)


def words(kiwi, text):
    tokens, out, i = kiwi.tokenize(text), [], 0
    while i < len(tokens):
        t, n = tokens[i], tokens[i + 1] if i + 1 < len(tokens) else None
        tag = t.tag.split("-")[0]
        if tag in ("NNG", "XR", "MAG") and n and n.tag.startswith(("XSV", "XSA")) and n.start == t.end:
            out.append((t.form + n.form + "다", t.start))
            i += 1
        elif tag in ("VV", "VA", "VX"):
            out.append((t.form + "다", t.start))
        elif tag in ("NNG", "NNP", "NP", "MM", "MAG", "MAJ", "NR", "IC"):
            out.append((t.form, t.start))
        i += 1
    return out


def main():
    grade, kiwi, bad = grades(), Kiwi(), 0
    for b in TALES3_KO + TALES4_KO:
        assert len(b["words"]) <= 12, b["title"]
        known = EASY | set(b["words"])
        total, hard, longest = 0, {}, 0
        for title, text, _ in b["pages"]:
            s = title + ". " + text
            for w, at in words(kiwi, s):
                total += 1
                stem = re.sub("(하다|되다)$", "", w)
                if not (w in known or stem in known or grade.get(w, "Z") < "C" or grade.get(stem, "Z") < "C"):
                    hard.setdefault(w, s[max(0, at - 6):at + 9])
            for part in re.split(r"(?<=[.!?])[”’]?\s", text):
                n = len(part.split())
                longest = max(longest, n)
                if n > LONGEST:
                    hard[f"{n} words"] = part
        bad += len(hard)
        print(f"{b['title']}: {total} words, longest sentence {longest}", *(f"\n  {w} <{c}>" for w, c in hard.items()))
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
