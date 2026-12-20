"""Five more level 3 tales. Every page has its English and its Korean text side by side.

The rules for the Korean words are in tales3_ko.py.
"""
from tales3 import *


# ---------------------------------------------------------------- things
def turban(x, y, s=1, c=WHITE, **k):
    return g(x, y, s, person(0, 0, 1, **k), pa("M-50 -182Q-58 -240 0 -244Q58 -240 50 -182Q0 -206 -50 -182Z", c), pa("M-46 -196Q0 -232 46 -196", "none", MID, 4), el(0, -214, 8, 10, DARK))


def oil_lamp(x, y, s=1):
    return g(x, y, s, pa("M44 -34Q84 -50 78 -22Q72 -6 40 -14", "none", DARK, 8), pa("M-50 -30Q-84 -36 -96 -56Q-70 -54 -44 -46Q0 -62 46 -40Q44 -6 0 -4Q-40 -4 -50 -30Z", MID), rc(-24, -6, 48, 10, DARK, 4), pa("M-22 -50Q0 -78 22 -50Z", DARK), el(0, -70, 6, 6, WHITE))


def genie(x, y, s=1, c=MID, **k):
    tail = pa("M-34 -84H34Q52 -34 14 -14Q-12 2 22 34Q-44 30 -40 -4Q-30 -22 -42 -46Z", c)
    return g(x, y, s, turban(0, 0, 1, **dict(hair=BLACK, shirt=c, pants=c, beard=BLACK, mth="open") | k), tail)


def smoke(x, y):
    return "".join(ink(el(x + a, y - b, r, r * .7, PALE), 3) for a, b, r in ((0, 0, 16), (16, 26, 22), (-8, 56, 28), (18, 88, 32)))


def carpet(x, y, s=1):
    fringe = "".join(ln(q * 170, -14 + i * 7, q * 186, -14 + i * 7, DARK, 3) for q in (-1, 1) for i in range(5))
    return g(x, y, s, fringe, pa("M-170 -18Q-80 -44 0 -18T170 -18V18Q80 44 0 18T-170 18Z", MID), pa("M-146 -8Q-80 -28 0 -4T146 -6", "none", WHITE, 5))


def dome(x, y, s=1, c=PALE):
    """A palace of the East."""
    def top(a, w, h):
        return rc(a - w / 2, -h, w, h, c) + pa(f"M{a-w/2-8} {-h}Q{a-w*.9} {-h-w*.75} {a} {-h-w*1.15}Q{a+w*.9} {-h-w*.75} {a+w/2+8} {-h}Z", MID) + ln(a, -h - w * 1.15, a, -h - w * 1.15 - 18, DARK, 5)
    doors = "".join(pa(f"M{a-14} {b}V{b-34}Q{a} {b-56} {a+14} {b-34}V{b}Z", BLACK) for a, b in ((-140, -110), (140, -110), (-60, -90), (60, -90)))
    return g(x, y, s, top(-140, 54, 190), top(140, 54, 190), rc(-120, -150, 240, 150, c), top(0, 130, 170), doors, pa("M-26 0V-60Q0 -96 26 -60V0Z", BLACK))


def cave(*p):
    rocks = pa("M0 0H800V130L720 70L640 150L560 60L470 120L380 50L290 130L200 60L110 150L50 80L0 140Z", "#4a4a4a", BLACK, 4)
    return scene(rc(0, 0, 800, 600, "#2b2b2b"), rocks, pa("M-10 480Q200 440 420 478T810 460V610H-10Z", MID, BLACK, 4), *p)


def jewel(x, y, s=1, c=WHITE):
    return g(x, y, s, pa("M-20 -10L-10 -22H10L20 -10L0 16Z", c, BLACK, 3), strokes((-20, -10, 20, -10), w=2))


def jewel_tree(x, y, s=1):
    return put(tree, x, y, s) + "".join(jewel(x + a * s, y - b * s, s, c) for a, b, c in ((-40, 170, WHITE), (6, 210, PALE), (44, 160, WHITE), (0, 140, LIGHT)))


def rose(x, y, s=1):
    return g(x, y, s, ln(0, 0, 0, -64, DARK, 7), pa("M0 -24Q30 -52 42 -28Q24 -10 0 -24Z", MID), pa("M0 -38Q-30 -62 -42 -40Q-24 -22 0 -38Z", MID), el(0, -88, 28, 26, DARK), pa("M-14 -90Q0 -112 14 -90Q8 -72 -8 -78Q-8 -90 4 -90", "none", WHITE, 4))


def roses(x, y, n=4):
    return "".join(put(rose, x + i * 62, y + i % 2 * 14, .9) for i in range(n))


def beast(x, y, s=1, **k):
    c = "#8c8c8c"
    mane = "".join(el(math.cos(i * math.pi / 8) * 54, -160 + math.sin(i * math.pi / 8) * 50, 18, 18, "#5a5a5a") for i in range(16))
    horns = pa("M-34 -200Q-64 -222 -56 -256Q-40 -232 -14 -212Z", WHITE) + pa("M34 -200Q64 -222 56 -256Q40 -232 14 -212Z", WHITE)
    mth = k.get("mth", "smile")
    jaw = pa("M-20 -140Q0 -112 20 -140Z", BLACK) if mth == "open" else mouth(-138, mth, 14)
    teeth = pa("M-16 -139l5 -13l6 13M5 -139l6 -13l5 13", WHITE, WHITE, 2)
    return g(x, y, s, mane, person(0, 0, 1, **dict(hair=c, skin=c, shirt=DARK, pants=LIGHT) | k), horns, el(0, -158, 46, 44, c), el(0, -138, 26, 18, LIGHT), el(0, -152, 9, 6, BLACK), eyes(18, -170, k.get("eye", "open")), jaw, teeth)


def mermaid(x, y, s=1, c=DARK, **k):
    scales = "".join(pa(f"M{a-9} {b}q9 12 18 0", "none", WHITE, 3) for a, b in ((-12, -62), (10, -62), (0, -46), (-8, -30), (8, -30)))
    return g(x, y, s, person(0, 0, 1, **dict(style="girl", hair=LIGHT, shirt=WHITE, pants=c) | k), pa("M-32 -92H32Q44 -36 10 -8L48 24Q0 10 -48 24L-10 -8Q-44 -36 -32 -92Z", c), scales)


def sea(*p):
    weed = "".join(pa(f"M{x} 600Q{x-26} 540 {x} 490T{x} 400", "none", MID, 12) for x in (36, 74, 730, 768))
    bubbles = "".join(el(x, y, r, r, WHITE, f'stroke="{DARK}" stroke-width="3"') for x, y, r in ((120, 130, 9), (140, 90, 13), (690, 160, 10), (670, 110, 14), (420, 60, 9)))
    return scene(rc(0, 0, 800, 600, LIGHT), pa("M-10 540Q200 500 420 536T810 520V610H-10Z", PALE, BLACK, 4), weed, bubbles, *p)


def shell(x, y, s=1):
    return g(x, y, s, pa("M-40 0Q-56 -50 0 -62Q56 -50 40 0Z", WHITE), strokes((0, -4, 0, -56), (-10, -4, -28, -48), (10, -4, 28, -48), c=MID, w=4))


def ship(x, y, s=1):
    return g(x, y, s, ln(0, -60, 0, -270, DARK, 12), pa("M-14 -256Q-120 -190 -110 -84H-14Z", WHITE), pa("M14 -240Q110 -180 100 -84H14Z", PALE), pa("M0 -270L44 -256L0 -242Z", DARK), pa("M-170 -70H170Q150 0 110 10H-110Q-150 0 -170 -70Z", MID), rc(-174, -80, 348, 16, DARK, 6), *[el(a, -34, 11, 11, WHITE) for a in (-80, 0, 80)])


def song(x, y):
    """Notes in the night."""
    return note(x, y).replace(BLACK, WHITE)


def high_sea(*p, night=False, wild=False):
    sky = rc(0, 0, 800, 600, "#2b2b2b") if night else rc(0, 0, 800, 600, WHITE)
    top = "M-10 420Q60 330 130 420T270 420T410 420T550 420T690 420T830 420V610H-10Z" if wild else "M-10 420Q200 396 400 420T810 420V610H-10Z"
    return scene(sky, *p, pa(top, LIGHT, BLACK, 4), waves(490, 2))


def beach(*p, night=False):
    back = rc(0, 0, 800, 600, "#2b2b2b" if night else WHITE)
    return scene(back, rc(0, 300, 800, 180, LIGHT), ln(0, 300, 800, 300, BLACK, 4), waves(350, 1), pa("M-10 430Q240 390 460 430T810 410V610H-10Z", PALE, BLACK, 4), *p)


def octo(x, y, s=1):
    """The witch of the sea."""
    legs = "".join(pa(f"M{a} -60Q{a*2.2} -20 {a*2} 4T{a*3} 6", "none", DARK, 20) for a in (-40, -22, 22, 40))
    return g(x, y, s, legs, person(0, 0, 1, style="girl", hair=WHITE, shirt=DARK, gown=DARK, specs=True, mth="open", arms=("up", "out")), pa("M-70 -20Q0 -60 70 -20Q30 8 0 0Q-30 8 -70 -20Z", DARK))


def tulip(x, y, s=1, who=""):
    back = pa("M-64 -150Q-70 -230 -40 -250L-18 -206L0 -262L18 -206L40 -250Q70 -230 64 -150Z", DARK)
    front = pa("M-64 -160Q-30 -196 0 -160Q30 -196 64 -160Q60 -96 0 -90Q-60 -96 -64 -160Z", MID)
    return g(x, y, s, ink(ln(0, 0, 0, -100, DARK, 10) + pa("M0 -20Q50 -90 78 -60Q50 -14 0 -20Z", LIGHT) + pa("M0 -30Q-50 -100 -78 -70Q-50 -24 0 -30Z", LIGHT)), ink(back), g(0, -110, .5, ink(who, 6)), ink(front))


def pad(x, y, s=1):
    return ink(pa(f"M{x} {y}L{x+120*s} {y-20*s}A{130*s} {36*s} 0 1 0 {x+110*s} {y+22*s}Z", MID))


def toad(x, y, s=1, **k):
    return g(x, y, s, frog(0, 0, 1), *[el(a, b, 5, 5, BLACK) for a, b in ((-28, -42), (28, -40), (-34, -26), (33, -24))])


def beetle(x, y, s=1):
    legs = strokes(*[(q * 30, -20 - i * 14, q * 56, -10 - i * 22) for q in (-1, 1) for i in range(3)], w=5)
    return g(x, y, s, legs, el(0, -38, 38, 34, DARK), ln(0, -70, 0, -6, WHITE, 3), el(0, -80, 24, 20, BLACK), el(-9, -83, 6, 7, WHITE), el(9, -83, 6, 7, WHITE), strokes((-10, -96, -26, -118), (10, -96, 26, -118), w=4))


def mole(x, y, s=1, mth="smile"):
    return g(x, y, s, el(0, -70, 58, 72, "#4d4d4d"), el(0, -56, 34, 48, MID), el(0, -118, 46, 40, "#4d4d4d"), el(0, -108, 16, 11, WHITE), strokes((-26, -126, -12, -126), (12, -126, 26, -126), c=WHITE, w=4), mouth(-94, mth, 10),
             el(-62, -60, 16, 11, LIGHT), el(62, -60, 16, 11, LIGHT), el(-24, -2, 22, 10, LIGHT), el(24, -2, 22, 10, LIGHT), rc(-30, -190, 60, 36, BLACK), rc(-46, -160, 92, 10, BLACK))


def swallow(x, y, s=1, eye="open"):
    look = el(54, -50, 5, 6, BLACK) if eye == "open" else pa("M46 -50q8 7 16 0", "none", BLACK, 4)
    return g(x, y, s, pa("M-50 -30L-130 -54L-84 -28L-126 -4Z", BLACK), el(0, -30, 62, 30, DARK), el(14, -20, 44, 20, WHITE), el(50, -46, 27, 25, DARK), pa("M74 -52L98 -44L74 -38Z", MID), look, pa("M-30 -40Q-60 -120 -110 -126Q-50 -90 22 -40Z", "#4d4d4d"))


def butterfly(x, y, s=1):
    wings = "".join(el(q * 30, -20, 30, 26, WHITE) + el(q * 24, 20, 22, 20, PALE) + el(q * 32, -20, 10, 9, LIGHT) for q in (-1, 1))
    return g(x, y, s, wings, el(0, 0, 7, 32, DARK), strokes((-2, -30, -14, -52), (2, -30, 14, -52), w=4))


def leaf(x, y, s=1):
    return ink(pa(f"M{x} {y+40*s}Q{x-34*s} {y} {x} {y-34*s}Q{x+34*s} {y} {x} {y+40*s}Z", LIGHT) + ln(x, y + 34 * s, x, y - 20 * s, DARK, 4))


def snowman(x, y, s=1):
    return g(x, y, s, el(0, -46, 54, 50, WHITE), el(0, -128, 38, 36, WHITE), eyes(13, -134, "open"), pa("M0 -126L30 -118L0 -114Z", DARK), el(0, -70, 5, 5, BLACK), el(0, -46, 5, 5, BLACK), rc(-28, -206, 56, 44, BLACK), rc(-42, -168, 84, 10, BLACK))


def tunnel(*p):
    return scene(rc(0, 0, 800, 600, "#4a4a4a"), pa("M-10 170Q200 60 400 90T810 150V540Q600 500 400 530T-10 530Z", LIGHT, BLACK, 5), *p)


def well(x, y, s=1):
    stones = "".join(rc(-100 + i * 50 + j % 2 * 25, -100 + j * 34, 46, 30, LIGHT if (i + j) % 2 else WHITE, 5) for j in range(3) for i in range(4 - j % 2))
    return g(x, y, s, rc(-92, -250, 14, 160, DARK), rc(78, -250, 14, 160, DARK), pa("M-124 -236L0 -310L124 -236Z", MID), el(0, -100, 104, 24, DARK), rc(-104, -100, 208, 100, MID, 6), stones, ln(-84, -200, 84, -200, DARK, 8), ln(0, -200, 0, -130, DARK, 4))


def gold(x, y, s=1):
    return g(x, y, s, ink(el(0, 0, 30, 30, LIGHT) + pa("M-18 -12Q-8 -24 6 -22", "none", WHITE, 6)))


def king_frog(x, y, s=1, crown=True):
    return g(x, y, s, frog(0, 0, 1), pa("M-20 -78L-24 -106L-10 -92L0 -112L10 -92L24 -106L20 -78Z", WHITE) if crown else "")


def sick_frog(x, y, s=1):
    lids = "".join(el(q * 22, -67, 10, 10, MID) + pa(f"M{q*22-8} -65q8 7 16 0", "none", BLACK, 3) for q in (-1, 1))
    return g(x, y, s, frog(0, 0, 1), el(0, -38, 30, 9, "#62b554"), lids, mouth(-42, "sad", 13))


def royal_coach(x, y, s=1):
    wheels = "".join(el(q * 62, -22, 30, 30, BLACK) + el(q * 62, -22, 20, 20, WHITE) + strokes((q * 62 - 20, -22, q * 62 + 20, -22), (q * 62, -42, q * 62, -2)) for q in (-1, 1))
    return g(x, y, s, ln(90, -44, 150, -56, DARK, 8), pa("M-104 -160H104Q108 -60 70 -40H-70Q-108 -60 -104 -160Z", MID), pa("M-112 -158Q0 -214 112 -158Z", DARK), el(0, -192, 9, 9, WHITE),
             rc(-28, -146, 56, 100, PALE, 6), rc(-86, -142, 42, 44, WHITE, 6), rc(44, -142, 42, 44, WHITE, 6), el(18, -92, 4, 4, BLACK), wheels)


def shine(x, y, r=90):
    return strokes(*[(x + math.cos(a) * r, y + math.sin(a) * r, x + math.cos(a) * (r + 34), y + math.sin(a) * (r + 34)) for a in (i * math.pi / 6 for i in range(12))], c=DARK, w=6)


# ---------------------------------------------------------------- people
ALADDIN = dict(hair=BLACK, shirt=LIGHT, pants=WHITE)
RICH = dict(hair=BLACK, shirt=DARK, pants=WHITE)
WIZARD = dict(hair=BLACK, shirt=DARK, pants=DARK, beard=BLACK, c=MID)
MOTHER = dict(style="girl", hair=MID, shirt=MID, hood=LIGHT, gown=MID)
SULTAN = dict(hair=WHITE, shirt=DARK, gown=DARK, beard=WHITE)
JASMINE = dict(style="girl", hair=BLACK, shirt=LIGHT, gown=LIGHT, crown=True)
BEAUTY = dict(style="girl", hair=DARK, shirt=LIGHT, gown=LIGHT)
MERCHANT = dict(hair=WHITE, shirt=MID, pants=DARK, beard=LIGHT)
BIG1, BIG2 = dict(style="girl", hair=BLACK, shirt=DARK, gown=DARK, bun=BLACK), dict(style="girl", hair=MID, shirt=MID, gown=MID, curls=MID)
LEGS = dict(style="girl", hair=LIGHT, shirt=WHITE, gown=WHITE)
OLD_SEA = dict(hair=WHITE, bun=WHITE, shirt=MID, specs=True, c=MID)
BRIDE = dict(style="girl", hair=BLACK, shirt=LIGHT, gown=LIGHT, crown=True)
THUMB = dict(style="girl", hair=LIGHT, shirt=WHITE, gown=WHITE)
TINY_PRINCE = dict(hair=DARK, shirt=MID, pants=LIGHT, crown=True, wings=True)
BALLGIRL = dict(style="girl", hair=MID, shirt=LIGHT, gown=LIGHT, crown=True)


BOOKS4 = [
    dict(level=3, slug="06-aladdin", title="Aladdin and the Magic Lamp", accent="#1c1c1c", ko="알라딘과 마법 램프",
         desc="A poor boy finds an old lamp. A very strong friend lives inside it.", ko_desc="가난한 알라딘이 낡은 램프를 찾습니다. 그 안에는 아주 힘이 센 친구가 삽니다.",
         words="사막 알라딘 램프 지니 마법 마법사 동굴 보석 공주 궁전 하인",
         cover=lambda: scene(dark(450), put(genie, 500, 450, 1.55, arms=("up", "out")), put(turban, 210, 570, 1.25, **ALADDIN, arms=("down", "out"), mth="open"), smoke(440, 545), put(oil_lamp, 420, 580, 1.0)),
         pages=[
             ("Aladdin", "Long ago, in a busy city in the East, there lived a boy called Aladdin. His father was dead, and he and his mother were so poor that they often had nothing to eat.",
              "알라딘", "옛날 동쪽 나라의 큰 도시에 알라딘이라는 아이가 살았습니다. 알라딘은 아버지가 없고 엄마와 둘이 살았습니다. 집이 가난해서 밥을 못 먹는 날도 많았습니다.",
              lambda: town(put(turban, 260, 560, 1.45, **ALADDIN), put(person, 500, 560, 1.4, **MOTHER, mth="sad"))),
             ("The Stranger", "One day, a stranger stopped Aladdin in the street. “I am your father’s brother,” he said, “and I can make you rich.” This was a lie. In fact, he was a wicked magician who needed the boy’s help.",
              "낯선 사람", "어느 날 낯선 사람이 거리에서 알라딘을 불렀습니다. “나는 네 아버지의 동생이다. 너를 부자로 만들어 주겠다.” 하지만 그 말은 거짓말이었습니다. 사실 그 사람은 나쁜 마법사였습니다.",
              lambda: town(put(turban, 530, 555, 1.65, **WIZARD, arms=("out", "up"), mth="open"), put(turban, 230, 565, 1.2, **ALADDIN))),
             ("The Door in the Ground", "The magician led Aladdin to some lonely mountains. There he lit a small fire and said some strange words. The ground shook, and a stone door opened in front of them.",
              "땅속의 문", "마법사는 알라딘을 아무도 없는 산으로 데려갔습니다. 거기에서 작은 불을 피우고 이상한 말을 했습니다. 그러자 땅이 움직이면서 돌 문이 열렸습니다.",
              lambda: scene(land(450), mountain(True), put(fire, 400, 560, .8), put(turban, 260, 560, 1.45, **WIZARD, arms=("up", "up"), mth="open"), put(turban, 100, 570, 1.1, **ALADDIN, eye="wide", mth="o"))),
             ("A Ring", "“Go down into the cave and bring me the old lamp that you will find there,” said the magician. “Don’t be afraid. Take this ring, which will protect you if anything goes wrong.”",
              "반지", "“동굴로 내려가서 낡은 램프를 가져오너라.” 마법사가 말했습니다. “무서워하지 마라. 이 반지를 손에 끼고 있으면 위험할 때 너를 도와줄 것이다.”",
              lambda: scene(land(), put(turban, 250, 555, 1.65, **WIZARD, arms=("down", "out"), mth="open"), ink(el(400, 345, 17, 17, WHITE) + el(400, 345, 9, 9, PALE) + el(400, 324, 8, 8, DARK)), put(turban, 560, 560, 1.35, **ALADDIN, arms=("out", "down")))),
             ("The Cave", "Aladdin could hardly believe his eyes. Trees grew in the cave, and instead of fruit, shining jewels hung from their branches. He filled his pockets and then took the old lamp.",
              "동굴 안에서", "알라딘은 자기 눈을 믿을 수 없었습니다. 동굴 안의 나무에는 과일이 아니라 보석이 많이 달려 있었습니다. 알라딘은 주머니에 보석을 넣고 낡은 램프도 찾았습니다.",
              lambda: cave(jewel_tree(170, 490, 1.2), jewel_tree(650, 490, 1.2), put(turban, 400, 560, 1.4, **ALADDIN, arms=("up", "up"), eye="wide", mth="open"), put(oil_lamp, 530, 560, .8))),
             ("Give Me the Lamp!", "When he came back to the door, the magician shouted, “Give me the lamp first!” “Help me out first, and then I will give it to you,” answered Aladdin, because he no longer trusted him.",
              "램프를 다오!", "알라딘이 문으로 돌아오자 마법사가 소리쳤습니다. “먼저 램프를 다오!” 알라딘은 이제 마법사를 믿지 않았습니다. “먼저 저를 밖으로 꺼내 주세요. 그러면 램프를 드릴게요.”",
              lambda: cave(ink(rc(380, -20, 260, 322, WHITE)), put(turban, 510, 290, 1.25, **WIZARD, arms=("out", "down"), mth="open"), put(turban, 250, 560, 1.4, **ALADDIN, arms=("down", "down")), put(oil_lamp, 340, 500, .8))),
             ("In the Dark", "The magician became so angry that he closed the stone door with his magic and went away. Aladdin was left alone in the dark. He called for help, but nobody could hear him.",
              "어두운 곳에서", "마법사는 화가 나서 마법으로 돌 문을 닫고 가 버렸습니다. 알라딘은 어두운 동굴 안에 혼자 남았습니다. 도와 달라고 소리쳤지만 아무도 듣지 못했습니다.",
              lambda: cave(put(turban, 400, 560, 1.5, **ALADDIN, sit=True, arms=("eyes", "eyes"), eye="none", mth="sad"), put(oil_lamp, 590, 560, .8))),
             ("The Ring’s Secret", "After a long time, Aladdin happened to rub the ring on his finger. At once a genie appeared. “I am the servant of the ring,” he said. “What do you wish?” “Please take me home!” cried Aladdin.",
              "반지의 비밀", "한참 뒤 알라딘은 손에 낀 반지를 만졌습니다. 그러자 갑자기 지니가 나타났습니다. “저는 반지의 하인입니다. 무엇을 원하십니까?” 알라딘이 얼른 말했습니다. “저를 집으로 데려가 주세요!”",
              lambda: cave(put(genie, 550, 470, 1.35, c=LIGHT, arms=("out", "up")), put(turban, 220, 560, 1.4, **ALADDIN, arms=("up", "up"), eye="wide", mth="o"))),
             ("The Dirty Lamp", "A moment later, he was standing in front of his mother. She was happy to see him, but there was no food in the house. “I can sell this old lamp,” she said, “but I should clean it first.”",
              "더러운 램프", "알라딘은 바로 엄마 앞에 서 있었습니다. 엄마는 아주 기뻐했지만 집에는 먹을 것이 없었습니다. “이 낡은 램프를 팔아야겠다.” 엄마가 말했습니다. “먼저 깨끗하게 닦아 보자.”",
              lambda: scene(inside(), put(pane, 330, 50), put(person, 230, 550, 1.5, **MOTHER, arms=("down", "out"), mth="open"), put(turban, 590, 555, 1.35, **ALADDIN), counter(310, 440, 190), put(oil_lamp, 405, 436, .9))),
             ("The Genie of the Lamp", "As soon as she rubbed the lamp, smoke poured out of it and became a huge genie. “I serve the person who holds the lamp,” he said in a voice like thunder. “Tell me what you want!”",
              "램프의 지니", "엄마가 램프를 닦자마자 하얀 연기가 나왔습니다. 연기는 아주 큰 지니로 변했습니다. “저는 램프를 가진 사람의 하인입니다.” 지니가 큰 목소리로 말했습니다. “원하는 것을 말씀하십시오!”",
              lambda: scene(inside(), put(genie, 450, 440, 1.75, arms=("up", "up")), put(person, 130, 560, 1.25, **MOTHER, arms=("up", "up"), eye="wide", mth="o"), put(turban, 690, 565, 1.2, **ALADDIN, arms=("up", "up"), eye="wide", mth="o"), put(oil_lamp, 330, 575, .8))),
             ("Dinner", "“We are hungry,” said Aladdin bravely. “Please bring us something to eat.” The genie returned with silver plates full of delicious food. From that day, they never went hungry again.",
              "맛있는 저녁", "“우리는 배가 고파요.” 알라딘이 말했습니다. “먹을 것을 좀 주세요.” 지니는 금방 맛있는 음식을 많이 가져왔습니다. 그날부터 두 사람은 배가 고프지 않았습니다.",
              lambda: scene(inside(), put(genie, 400, 420, 1.2, arms=("out", "out")), put(person, 130, 540, 1.4, **MOTHER, mth="open"), put(turban, 680, 540, 1.4, **ALADDIN, mth="open"), counter(190, 450, 420), *[put(bowl, x, 448, .7) for x in (260, 540)], put(bread, 400, 448, 1.0))),
             ("The Princess", "One morning, Aladdin saw the sultan’s daughter riding through the city. She smiled at him, and he fell in love at once. “Mother,” he said, “I want to marry the princess.”",
              "공주를 만나다", "어느 날 아침 알라딘은 거리에서 공주를 보았습니다. 공주가 알라딘을 보고 웃자 알라딘은 공주를 사랑하게 되었습니다. “엄마, 저는 공주님과 결혼하고 싶어요.”",
              lambda: town(put(horse, 560, 560, 1.4), put(person, 540, 470, 1.0, **JASMINE), put(turban, 200, 560, 1.4, **ALADDIN, eye="wide"), put(heart, 330, 200, .9))),
             ("A Present of Jewels", "His mother thought that he had gone mad, but she took the jewels from the cave to the palace. The sultan had never seen such wonderful stones, and he listened to her carefully.",
              "보석 선물", "엄마는 깜짝 놀랐지만 동굴에서 가져온 보석을 들고 궁전으로 갔습니다. 왕은 그렇게 아름다운 보석을 본 적이 없었습니다. 그래서 엄마의 이야기를 잘 들어 주었습니다.",
              lambda: hall(put(turban, 570, 550, 1.6, **SULTAN, arms=("up", "down"), eye="wide", mth="o"), put(person, 220, 555, 1.45, **MOTHER, arms=("down", "out")), *[jewel(x, y, 1.2, c) for x, y, c in ((340, 350, WHITE), (374, 366, PALE), (350, 384, LIGHT), (390, 340, WHITE))])),
             ("A Palace in One Night", "“If your son can build a palace for my daughter, he may marry her,” said the sultan. Aladdin rubbed the lamp, and the next morning a palace of white stone stood opposite the sultan’s own.",
              "하루 만에 만든 궁전", "“알라딘이 내 딸에게 궁전을 지어 주면 결혼해도 좋다.” 왕이 말했습니다. 알라딘은 램프를 닦고 지니에게 부탁했습니다. 다음 날 아침, 거기에 하얀 궁전이 서 있었습니다.",
              lambda: scene(land(), put(dome, 500, 450, 1.35), put(turban, 160, 565, 1.2, **ALADDIN, arms=("up", "up"), mth="open"), put(turban, 310, 570, 1.0, **SULTAN, eye="wide", mth="o"))),
             ("The Wedding", "Aladdin and the princess were married, and the party lasted for a whole week. Aladdin was rich now, but he stayed kind and shared his money with everyone who needed it.",
              "결혼식", "알라딘과 공주는 결혼했고, 사람들은 일주일 동안 즐겁게 놀았습니다. 알라딘은 부자가 되었지만 마음은 변하지 않았습니다. 언제나 어려운 사람들을 도와주었습니다.",
              lambda: hall(put(heart, 400, 160, 1.4), put(turban, 310, 550, 1.6, **RICH, arms=("down", "out"), mth="open"), put(person, 500, 550, 1.55, **JASMINE, arms=("out", "down"), mth="open"))),
             ("New Lamps for Old!", "When the magician heard about Aladdin’s luck, he dressed up as a lamp seller. “New lamps for old ones!” he called under the palace window. The princess, who did not know the secret, gave him the magic lamp.",
              "새 램프로 바꾸세요!", "마법사는 이 이야기를 듣고 다시 찾아왔습니다. “낡은 램프를 새 램프로 바꿔 드려요!” 마법사가 궁전 앞에서 소리쳤습니다. 비밀을 모르는 공주는 마법 램프를 주고 말았습니다.",
              lambda: hall(put(person, 580, 550, 1.55, **JASMINE, arms=("out", "down")), put(turban, 210, 555, 1.5, **WIZARD, arms=("up", "out"), mth="open"), put(oil_lamp, 400, 370, .9), put(oil_lamp, 90, 575, .7), put(oil_lamp, 330, 580, .7))),
             ("The Flying Palace", "That night, the magician ordered the genie to carry the palace, with the princess inside, to a distant desert. When Aladdin came home from a hunting trip, he found nothing but an empty field.",
              "사라진 궁전", "그날 밤 마법사는 지니에게 궁전을 먼 사막으로 옮기라고 했습니다. 궁전 안에는 공주도 있었습니다. 알라딘이 집에 돌아왔을 때, 그곳에는 아무것도 없었습니다.",
              lambda: scene(dark(470), put(moon, 110, 110, 44), put(dome, 480, 330, .95), swoosh(250, 260), "".join(ink(el(x, 350, 46, 20, PALE), 3) for x in (360, 430, 500, 570, 620)), put(turban, 160, 575, 1.0, **RICH, arms=("up", "up"), eye="wide", mth="o"))),
             ("On the Carpet", "Then Aladdin remembered the ring. “I cannot bring the palace back,” said the genie of the ring, “but I can take you there.” He gave Aladdin a flying carpet, which carried him over the mountains.",
              "하늘을 날아서", "알라딘은 다시 반지를 만졌습니다. “저는 궁전을 가져올 수 없습니다.” 반지의 지니가 말했습니다. “하지만 주인님을 그곳으로 보내 드리겠습니다.” 알라딘은 하늘을 날아 산을 넘어갔습니다.",
              lambda: scene(dark(520), put(moon, 660, 110, 50), pa("M-10 530L140 400L260 510L420 380L580 520L700 430L810 520V610H-10Z", "#4a4a4a", BLACK, 4), put(carpet, 380, 330, 1.2), put(turban, 380, 330, 1.05, **RICH, sit=True, arms=("out", "out"), mth="open"), swoosh(150, 330))),
             ("The Plan", "The princess was overjoyed to see him. While the magician was having dinner, she put some sleeping powder into his cup. As soon as he fell asleep, Aladdin took back the lamp.",
              "공주의 계획", "공주는 알라딘을 보고 아주 기뻐했습니다. 저녁을 먹을 때 공주는 마법사의 컵에 잠이 오는 약을 넣었습니다. 마법사가 잠들자마자 알라딘이 램프를 다시 가져왔습니다.",
              lambda: scene(inside(), put(turban, 400, 520, 1.45, **WIZARD, eye="shut"), counter(260, 440, 290), put(bowl, 350, 438, .6, steam=False), g(480, 220, 1, zzz(0, 0, DARK)), put(turban, 660, 560, 1.4, **RICH, arms=("up", "down"), mth="open"), put(oil_lamp, 560, 290, .8), put(person, 130, 560, 1.4, **JASMINE, arms=("up", "up"), mth="open"))),
             ("Home", "“Take us home, please, and take him far away!” said Aladdin to the genie. The palace flew back before sunrise. Years later, Aladdin became sultan himself, and he always kept the old lamp in a safe place.",
              "집으로", "“우리를 집으로 데려가고, 마법사는 먼 곳으로 보내 주세요!” 알라딘이 말했습니다. 궁전은 아침이 되기 전에 돌아왔습니다. 나중에 알라딘은 왕이 되었고 두 사람은 행복하게 살았습니다.",
              lambda: scene(land(), sunny(110, 110), put(dome, 400, 440, 1.2), put(turban, 300, 570, 1.25, **RICH, arms=("up", "out"), mth="open"), put(person, 480, 570, 1.2, **JASMINE, arms=("out", "up"), mth="open"), put(person, 680, 570, 1.1, **MOTHER, arms=("up", "down"), mth="open"), put(oil_lamp, 130, 580, .8))),
         ]),
    dict(level=3, slug="07-beauty-and-the-beast", title="Beauty and the Beast", accent="#1c1c1c", ko="미녀와 야수",
         desc="A girl goes to live with a frightening beast who has a gentle heart.", ko_desc="벨은 무섭게 생긴 야수와 함께 살게 됩니다. 하지만 야수의 마음은 따뜻합니다.",
         words="미녀 야수 벨 장미 왕자 마법",
         cover=lambda: hall(put(beast, 270, 555, 1.65), put(person, 540, 555, 1.5, **BEAUTY), put(rose, 410, 560, 1.3), put(heart, 410, 190, 1.0)),
         pages=[
             ("The Merchant", "Once there was a rich merchant who had three daughters. One terrible day, he heard that all his ships had been lost in a storm. The family had to sell their big house and move to a small farm.",
              "아버지와 세 딸", "옛날에 큰 배를 가진 아버지가 세 딸과 살았습니다. 그런데 어느 날 배가 모두 바다에서 사라졌습니다. 가족은 큰 집을 팔고 시골의 작은 집으로 갔습니다.",
              lambda: scene(land(), put(home, 130, 440, 1.05), put(person, 300, 560, 1.4, **MERCHANT, mth="sad"), put(person, 440, 560, 1.25, **BIG1, mth="sad"), put(person, 570, 565, 1.2, **BIG2, mth="sad"), put(person, 700, 565, 1.15, **BEAUTY))),
             ("Beauty", "The two older girls complained all day long. But the youngest, who was called Beauty, got up early, cooked, and cleaned. “We still have each other,” she told her father, “and that is what matters.”",
              "막내딸 벨", "언니들은 날마다 힘들다는 말만 했습니다. 하지만 막내딸 벨은 일찍 일어나서 밥도 하고 청소도 했습니다. “우리 가족이 같이 있으니까 괜찮아요.” 벨이 아버지에게 말했습니다.",
              lambda: scene(inside(), put(pane, 330, 50), put(person, 480, 555, 1.5, **dict(BEAUTY, apron=True), arms=("up", "down"), mth="open"), put(person, 640, 560, 1.3, **MERCHANT), put(chair, 170, 560, 1.0), put(person, 110, 560, 1.25, **BIG1, mth="sad"), put(person, 250, 565, 1.2, **BIG2, mth="sad"))),
             ("Three Presents", "One day, news came that one ship had been found. Before the merchant left for the harbor, he asked his daughters what they wanted. The older girls asked for dresses, but Beauty only wished for a rose.",
              "세 가지 선물", "어느 날 배 한 척을 찾았다는 소식이 왔습니다. 아버지는 떠나기 전에 딸들에게 무슨 선물을 받고 싶은지 물었습니다. 언니들은 비싼 옷을 말했지만, 벨은 장미 한 송이면 된다고 했습니다.",
              lambda: scene(land(), put(horse, 610, 550, 1.3), put(person, 590, 465, .95, **MERCHANT, sit=True), put(person, 110, 560, 1.3, **BIG1, arms=("up", "up"), mth="open"), put(person, 250, 565, 1.25, **BIG2, arms=("up", "up"), mth="open"), put(person, 390, 565, 1.2, **BEAUTY, arms=("down", "up")))),
             ("Lost in the Snow", "The ship was empty, and the merchant started home with no money at all. On the way, he lost his path in a snowstorm. Just when he thought that he would freeze, he saw the lights of a castle.",
              "눈 속에서", "배에는 아무것도 없었습니다. 아버지는 돈도 없이 집으로 돌아오다가 눈 때문에 길을 잃었습니다. 너무 추워서 더 걸을 수 없을 때, 멀리 성의 불빛이 보였습니다.",
              lambda: scene(winter(), put(castle, 590, 440, .95), put(person, 240, 560, 1.5, **MERCHANT, arms=("up", "down"), mth="o"), "".join(el(30 + i * 97 % 760, 40 + i * i * 61 % 520, 6, 6, WHITE, f'stroke="{DARK}" stroke-width="2"') for i in range(28)))),
             ("An Empty Castle", "The door opened by itself. Inside, a fire was burning, and dinner for one person stood on the table. “Is anybody here?” he called. Nobody answered, so he ate, lay down, and fell asleep.",
              "아무도 없는 성", "성의 문이 혼자 열렸습니다. 안은 따뜻했고 식탁 위에는 저녁 식사가 있었습니다. “아무도 안 계세요?” 대답이 없었습니다. 아버지는 밥을 먹고 침대에서 잠이 들었습니다.",
              lambda: hall(put(fire, 170, 540, 1.3), put(person, 560, 530, 1.45, **MERCHANT, eye="wide"), counter(330, 450, 330), put(bowl, 420, 448, .8), put(bread, 530, 448, .8), candle(660, 446), candle(360, 446))),
             ("The Rose", "In the morning, he saw a beautiful rose in the garden and remembered Beauty’s wish. But as soon as he picked it, he heard a terrible roar. A huge beast was standing in front of him!",
              "장미 한 송이", "아침에 아버지는 정원에서 아름다운 장미를 보고 벨의 말이 생각났습니다. 그런데 장미를 따자마자 무서운 소리가 들렸습니다. 아주 큰 야수가 아버지 앞에 서 있었습니다!",
              lambda: scene(land(), roses(420, 560, 6), put(beast, 590, 550, 1.75, arms=("up", "up"), mth="open"), put(person, 190, 560, 1.35, **MERCHANT, arms=("up", "up"), eye="wide", mth="o"), put(rose, 300, 560, .9))),
             ("The Beast’s Anger", "“I gave you food and a warm bed,” roared the Beast, “and you steal my roses! You must stay here forever, unless one of your daughters comes to live here in your place.”",
              "화가 난 야수", "“나는 너에게 음식과 침대를 주었다!” 야수가 화를 냈습니다. “그런데 너는 내 장미를 땄다! 이제 너는 여기에서 살아야 한다. 아니면 네 딸이 여기로 와야 한다.”",
              lambda: hall(put(beast, 530, 555, 1.85, arms=("out", "up"), mth="open"), put(person, 190, 560, 1.4, **MERCHANT, sit=True, arms=("up", "up"), eye="wide", mth="sad"))),
             ("Beauty Decides", "The merchant went home to say goodbye to his family. When he had told them everything, Beauty stood up. “You picked the rose for me, Father,” she said, “so I will go.” He could not change her mind.",
              "벨의 대답", "아버지는 집으로 돌아와서 모든 이야기를 했습니다. 벨이 일어나서 말했습니다. “아버지는 저 때문에 장미를 따셨어요. 그러니까 제가 갈게요.” 아버지가 안 된다고 했지만 벨은 생각을 바꾸지 않았습니다.",
              lambda: scene(inside(), put(pane, 330, 50), put(person, 230, 555, 1.5, **MERCHANT, arms=("down", "out"), mth="sad"), put(person, 450, 555, 1.5, **BEAUTY, arms=("down", "up"), mth="open"), put(rose, 345, 560, .9), put(person, 650, 560, 1.2, **BIG1, eye="wide", mth="o"))),
             ("Into the Castle", "Beauty’s heart beat fast when she rode through the castle gate. The Beast looked even more frightening than she had expected, but he bowed politely. “Welcome,” he said. “Everything here is yours.”",
              "성 안으로", "벨은 성 앞에 도착하자 아주 무서웠습니다. 야수는 생각보다 더 크고 무섭게 생겼습니다. 하지만 야수는 조용히 인사했습니다. “어서 와요. 여기 있는 것은 모두 당신 것이에요.”",
              lambda: hall(put(beast, 270, 555, 1.75, arms=("down", "out")), put(person, 570, 555, 1.45, **BEAUTY, eye="wide", mth="o"))),
             ("A Room Full of Books", "He showed her a room with her name on the door. It was full of books, flowers, and pretty dresses. “If he wanted to hurt me,” thought Beauty, “he would not do all this.” She felt a little better.",
              "책이 많은 방", "벨의 이름이 있는 방이 있었습니다. 방 안에는 책과 꽃과 예쁜 옷이 많았습니다. ‘야수는 나쁜 사람이 아닐지도 몰라.’ 벨은 이렇게 생각하고 마음이 조금 편해졌습니다.",
              lambda: scene(inside(), ink(rc(60, 60, 300, 380, LIGHT)), "".join(ink(rc(76 + i * 34, 80 + j * 92, 26, 70, (DARK, WHITE, MID)[(i + j) % 3]), 3) for i in range(8) for j in range(4)), put(person, 520, 555, 1.6, **BEAUTY, arms=("up", "up"), mth="open"), flowers(630, 560))),
             ("Dinner with the Beast", "That evening, the Beast asked if he might sit with her. “Do you think that I am ugly?” he said quietly. “Yes,” answered Beauty, who could not lie, “but I also think that you are very kind.”",
              "야수와 저녁을", "그날 저녁 야수는 벨과 같이 식탁에 앉았습니다. “내가 못생겼지요?” 야수가 작은 목소리로 물었습니다. “네.” 벨은 거짓말을 하지 못했습니다. “하지만 마음은 아주 좋은 분 같아요.”",
              lambda: hall(put(beast, 190, 530, 1.5, mth="sad"), put(person, 610, 530, 1.4, **BEAUTY, mth="open"), counter(240, 450, 320), candle(400, 446), put(bowl, 310, 448, .7), put(bowl, 490, 448, .7))),
             ("Good Friends", "Weeks passed. They read stories by the fire, walked in the snow, and laughed together. Beauty stopped noticing his teeth and his claws, and she began to look forward to their evenings.",
              "좋은 친구", "몇 주가 지났습니다. 두 사람은 같이 책을 읽고, 눈 위를 걷고, 크게 웃었습니다. 벨은 이제 야수의 얼굴이 무섭지 않았습니다. 그리고 야수와 만나는 저녁 시간을 기다렸습니다.",
              lambda: scene(winter(), put(beast, 280, 555, 1.6, arms=("down", "out"), mth="open"), put(person, 530, 560, 1.45, **dict(BEAUTY, hood=MID), arms=("out", "up"), mth="open"), put(snowman, 690, 560, .8))),
             ("The Same Question", "Every night, the Beast asked the same question: “Beauty, will you marry me?” And every night she answered, “No, dear Beast. I am your friend, but I cannot marry you.” Then he sighed and went away.",
              "날마다 같은 질문", "야수는 밤마다 같은 질문을 했습니다. “벨, 나와 결혼해 줄래요?” 벨은 언제나 똑같이 대답했습니다. “미안해요. 우리는 좋은 친구지만 결혼은 할 수 없어요.” 야수는 슬프게 돌아갔습니다.",
              lambda: hall(put(beast, 260, 560, 1.65, arms=("down", "out"), mth="sad"), put(rose, 420, 420, .9), put(person, 590, 555, 1.5, **BEAUTY, mth="sad"))),
             ("The Magic Mirror", "In Beauty’s room there was a mirror that showed her whatever she wished to see. One day, she saw her father lying ill in bed. “Please let me visit him,” she begged the Beast.",
              "마법 거울", "벨의 방에는 보고 싶은 것을 보여 주는 거울이 있었습니다. 어느 날 거울 속에서 아버지가 아파서 누워 계셨습니다. “아버지를 만나러 가게 해 주세요.” 벨이 야수에게 부탁했습니다.",
              lambda: hall(put(mirror, 560, 570, 1.6), g(552, 350, .5, put(bed, 0, 0, 1, over=False), g(-120, -32, .75, ink(person(0, 0, 1, **MERCHANT, eye="shut", mth="sad"), 7))), put(person, 230, 555, 1.6, **BEAUTY, arms=("up", "up"), eye="wide", mth="o"))),
             ("One Week", "“Go,” said the Beast, “but come back in a week, or I shall die of a broken heart.” He gave her a magic ring. “When you want to return, turn it on your finger.” In a moment, Beauty was at home.",
              "일주일의 약속", "“가도 좋아요. 하지만 일주일 안에 꼭 돌아와요. 당신이 없으면 나는 살 수 없어요.” 야수는 벨에게 마법 반지를 주었습니다. 벨은 반지를 끼자마자 집에 도착했습니다.",
              lambda: hall(put(beast, 250, 560, 1.65, arms=("down", "out"), mth="sad"), ink(el(405, 342, 17, 17, WHITE) + el(405, 342, 9, 9, PALE) + el(405, 321, 8, 8, DARK)), put(person, 560, 555, 1.5, **BEAUTY, arms=("out", "down")))),
             ("Too Long", "Her father was so happy that he soon got better. But her sisters, who were jealous of her fine clothes, pretended to cry and asked her to stay longer. A week passed, and then another.",
              "너무 긴 시간", "아버지는 벨을 보고 기뻐서 금방 건강해졌습니다. 하지만 언니들은 예쁜 옷을 입은 벨이 미웠습니다. 그래서 우는 얼굴로 더 있다가 가라고 말했습니다. 그렇게 두 주가 지났습니다.",
              lambda: scene(inside(), put(pane, 330, 50), put(person, 400, 555, 1.5, **BEAUTY, mth="sad"), put(person, 220, 560, 1.4, **BIG1, arms=("eyes", "eyes"), eye="none", mth="sad"), put(person, 580, 560, 1.4, **BIG2, arms=("eyes", "eyes"), eye="none", mth="sad"), put(person, 90, 565, 1.2, **MERCHANT))),
             ("A Dream", "One night, Beauty dreamed that the Beast was lying among his roses and calling her name. She woke up in tears. “How could I forget my promise?” she cried, and she turned the ring.",
              "벨의 꿈", "어느 날 밤 벨은 꿈을 꾸었습니다. 꿈속에서 야수는 장미 옆에 누워 벨의 이름을 부르고 있었습니다. 벨은 울면서 일어났습니다. “내가 왜 약속을 잊었을까?” 벨은 얼른 반지를 끼었습니다.",
              lambda: scene(dark(), put(moon, 660, 110, 44), in_bed(330, 560, 1.35, person(0, 0, 1, **BEAUTY, eye="wide", mth="o")), ink(pa("M420 260Q400 130 540 130Q700 120 720 220Q720 320 570 310Q440 320 420 260Z", WHITE) + el(392, 300, 12, 10, WHITE) + el(370, 326, 8, 7, WHITE)), g(580, 300, .62, ink(beast(0, 0, 1, eye="shut", mth="sad"), 6)))),
             ("In the Garden", "She ran through the dark castle and out into the garden. There lay the Beast, cold and still. “Please don’t die!” she cried, and held his big hand. “I cannot live without you. I love you!”",
              "정원에서", "벨은 어두운 성을 지나 정원으로 달려갔습니다. 야수는 바닥에 누워서 움직이지 않았습니다. “죽지 마세요!” 벨은 야수의 큰 손을 잡고 울었습니다. “저도 당신을 사랑해요!”",
              lambda: scene(dark(), roses(60, 470, 3), roses(590, 470, 3), g(590, 482, 1.2, ink(beast(0, 0, 1, eye="shut", mth="sad")), rot=-90), put(person, 620, 560, 1.35, **BEAUTY, arms=("out", "down"), eye="shut", mth="sad"), tears(600, 350))),
             ("The Light", "When her tears fell on his face, light filled the whole garden. The Beast was gone, and a young prince stood in front of her. “Where is my Beast?” asked Beauty. “I was the Beast,” he said with a smile.",
              "밝은 빛", "벨의 눈물이 야수의 얼굴에 떨어지자 정원이 갑자기 밝아졌습니다. 야수는 사라지고 젊은 왕자가 서 있었습니다. “제 친구 야수는 어디 있어요?” 벨이 물었습니다. “내가 바로 그 야수예요.” 왕자가 웃었습니다.",
              lambda: scene(land(), shine(290, 310, 220), put(person, 290, 560, 1.6, **PRINCE, arms=("out", "out"), mth="open"), put(person, 590, 560, 1.45, **BEAUTY, arms=("up", "up"), eye="wide", mth="o"), roses(660, 480, 2))),
             ("The Magic Is Broken", "“A witch changed me because I had been proud and cruel,” he explained. “Only someone who loved me as a beast could save me.” They were married in spring, and roses bloomed all over the castle.",
              "마법이 풀리다", "“나는 옛날에 나쁜 왕자라서 야수로 변했어요. 야수를 사랑해 주는 사람만 나를 도울 수 있었지요.” 두 사람은 봄에 결혼했습니다. 성의 정원에는 장미가 많이 피었습니다.",
              lambda: scene(land(), put(castle, 400, 440, 1.1), put(heart, 400, 70, .8), put(person, 310, 565, 1.4, **PRINCE, arms=("down", "out"), mth="open"), put(person, 480, 565, 1.35, **dict(BEAUTY, crown=True), arms=("out", "down"), mth="open"), roses(40, 560, 3), roses(610, 560, 3))),
         ]),
    dict(level=3, slug="08-the-little-mermaid", title="The Little Mermaid", accent="#1c1c1c", ko="인어 공주",
         desc="A young mermaid gives up her voice because she loves a prince.", ko_desc="막내 인어 공주는 왕자를 사랑해서 목소리를 포기합니다.",
         words="인어 공주 왕자 마녀 마법 꼬리 궁전 바닷속 돌멩이",
         cover=lambda: sea(put(mermaid, 400, 540, 1.75, arms=("up", "out"), mth="open"), put(fish, 170, 260, 1.1), put(fish, 640, 320, .9, flip=True), shell(180, 560), shell(640, 565, .8)),
         pages=[
             ("Under the Sea", "Far out in the ocean, where the water is as blue as the sky, stood the palace of the Sea King. He lived there with his old mother and his six daughters, who were all mermaids.",
              "바닷속 궁전", "아주 깊은 바다에 바다 왕의 궁전이 있었습니다. 왕은 나이 많은 어머니와 딸 여섯 명과 함께 살았습니다. 딸들은 모두 다리 대신 꼬리가 있는 인어였습니다.",
              lambda: sea(put(castle, 400, 530, 1.25), put(mermaid, 170, 520, .9), put(mermaid, 640, 520, .9, hair=DARK, c=MID), put(fish, 250, 180, .8), put(fish, 600, 130, .7, flip=True))),
             ("The Youngest", "The youngest princess was quiet and had the sweetest voice in the sea. She loved to hear her grandmother’s stories about ships, towns, and people who walked on two legs.",
              "막내 공주", "막내 공주는 조용했고, 바다에서 노래를 가장 잘했습니다. 막내는 할머니의 이야기를 아주 좋아했습니다. 할머니는 배와 도시, 그리고 두 다리로 걷는 사람들 이야기를 해 주었습니다.",
              lambda: sea(put(mermaid, 560, 530, 1.5, **OLD_SEA, arms=("up", "down"), mth="open"), put(mermaid, 250, 530, 1.35), shell(400, 560), put(fish, 400, 160, .9))),
             ("Fifteen", "“When you are fifteen,” said her grandmother, “you may swim up and look at the world above.” The little mermaid had to wait for years. One by one, her sisters went up before her.",
              "열다섯 살이 되면", "“열다섯 살이 되면 바다 위로 올라가도 좋다.” 할머니가 말했습니다. 막내는 오랫동안 기다려야 했습니다. 언니들이 한 명씩 먼저 바다 위로 올라갔습니다.",
              lambda: sea(put(mermaid, 190, 540, 1.3, arms=("up", "down")), put(mermaid, 440, 360, .9, hair=DARK, c=MID, arms=("up", "up"), mth="open"), put(mermaid, 620, 260, .75, hair=BLACK, c=MID, arms=("up", "up"), mth="open"))),
             ("The Ship", "At last, her birthday came. She put her head out of the water and saw a great ship with music and lights. A young prince stood on it. It was his birthday, too, and she could not look away from him.",
              "큰 배", "몇 년이 지나 막내의 생일이 되었습니다. 막내는 물 밖으로 얼굴을 내밀고 큰 배를 보았습니다. 배 위에는 젊은 왕자가 있었습니다. 막내는 왕자의 얼굴을 오랫동안 보았습니다.",
              lambda: high_sea(put(moon, 110, 110, 44), put(ship, 520, 420, 1.15), put(person, 520, 352, .5, **PRINCE, arms=("up", "down")), put(mermaid, 190, 500, 1.1), song(680, 130), song(350, 110), night=True)),
             ("The Storm", "Suddenly, the sky turned black, and a storm began. The waves were as high as mountains. The ship broke in two, and the prince fell into the dark water.",
              "무서운 바다", "갑자기 하늘이 어두워지고 바람이 많이 불었습니다. 파도는 산처럼 높았습니다. 배는 둘로 깨졌고, 왕자는 어두운 바다에 빠졌습니다.",
              lambda: high_sea(g(520, 440, 1.05, ink(ship(0, 0, 1)), rot=28), pa("M170 20L120 130H165L130 240L240 100H190L230 20Z", WHITE, BLACK, 4), put(person, 260, 500, .95, **PRINCE, arms=("up", "up"), eye="wide", mth="o"), strokes(*[(40 + i * 80, 30 + i % 3 * 50, 24 + i * 80, 80 + i % 3 * 50) for i in range(10)], c=LIGHT, w=4), night=True, wild=True)),
             ("She Saves Him", "The little mermaid knew that people could not live under water. She swam between the broken pieces of the ship, caught the prince, and held his head above the waves all night long.",
              "왕자를 구하다", "막내는 사람이 물속에서 살 수 없다는 것을 알았습니다. 그래서 얼른 왕자에게 수영해 갔습니다. 막내는 밤새 왕자를 잡고 왕자의 얼굴이 물 밖에 있게 해 주었습니다.",
              lambda: high_sea(put(moon, 660, 110, 44), put(mermaid, 330, 510, 1.35, arms=("down", "out")), put(person, 480, 520, 1.25, **PRINCE, eye="shut"), night=True)),
             ("On the Beach", "In the morning, she laid him on the warm sand and hid behind a rock. A girl found him there. He opened his eyes and smiled at the girl, because he did not know who had really saved him.",
              "바닷가에서", "아침에 막내는 왕자를 따뜻한 바닷가로 데려가고 큰 돌 뒤로 갔습니다. 그때 한 여자가 왕자를 보고 달려왔습니다. 왕자는 눈을 뜨고 그 여자를 보며 웃었습니다. 막내가 구해 준 것을 몰랐기 때문입니다.",
              lambda: beach(put(mermaid, 110, 450, .85, mth="sad"), ink(pa("M-10 480Q20 370 90 390Q160 380 190 480Z", MID)), g(690, 520, 1.15, ink(person(0, 0, 1, **PRINCE)), rot=-90), put(person, 640, 470, .95, **BRIDE, arms=("out", "up"), mth="open"))),
             ("A Sad Heart", "Back at home, she could not forget him. “Can I ever live with people?” she asked. “No,” said her grandmother, “unless you have legs, and only the sea witch knows that kind of magic.”",
              "슬픈 마음", "막내는 집에 돌아와서도 왕자를 잊을 수 없었습니다. “저도 사람들과 살 수 있을까요?” 막내가 물었습니다. “다리가 있어야 하지. 그런 마법은 바다 마녀만 할 수 있단다.” 할머니가 대답했습니다.",
              lambda: sea(put(mermaid, 260, 540, 1.5, mth="sad", eye="shut"), put(mermaid, 560, 540, 1.4, **OLD_SEA, mth="sad", arms=("out", "down")), put(heart, 410, 170, .8))),
             ("The Sea Witch", "The way to the witch’s house was dark and full of danger, but the little mermaid swam on. “I know what you want,” laughed the witch, “and it is very foolish of you, my pretty princess.”",
              "바다 마녀", "마녀의 집으로 가는 길은 어둡고 위험했습니다. 하지만 막내는 계속 수영해서 갔습니다. “네가 무엇을 원하는지 알고 있다.” 마녀가 웃었습니다. “너는 정말 바보구나, 예쁜 공주야.”",
              lambda: scene(rc(0, 0, 800, 600, "#4a4a4a"), pa("M-10 530Q200 490 420 526T810 510V610H-10Z", MID, BLACK, 4), put(octo, 540, 540, 1.65), put(mermaid, 200, 530, 1.25, eye="wide", mth="o"), put(pot, 350, 570, .8))),
             ("The Price", "“This drink will give you legs, but every step will hurt,” said the witch. “If the prince marries another girl, you will turn into foam on the sea. And in return, I want your voice.” “Take it,” she whispered.",
              "목소리를 주다", "“이 약을 마시면 다리가 생긴다. 하지만 걸을 때마다 아플 것이다. 왕자가 다른 여자와 결혼하면 너는 사라진다. 그리고 네 목소리를 나에게 다오.” 막내는 작은 소리로 대답했습니다. “그렇게 할게요.”",
              lambda: scene(rc(0, 0, 800, 600, "#4a4a4a"), pa("M-10 530Q200 490 420 526T810 510V610H-10Z", MID, BLACK, 4), put(octo, 560, 540, 1.6), put(mermaid, 210, 530, 1.4, arms=("down", "out")), ink(rc(352, 330, 34, 50, WHITE, 8) + rc(360, 312, 18, 22, LIGHT)), song(300, 230))),
             ("Two Legs", "She swam to the prince’s castle and drank. When she woke up, the prince was looking at her. She had two pretty legs! “Who are you?” he asked. She opened her mouth, but no sound came out.",
              "두 다리", "막내는 왕자의 성 앞에서 약을 마셨습니다. 눈을 뜨니 왕자가 막내를 보고 있었습니다. 막내에게는 예쁜 두 다리가 있었습니다! “당신은 누구예요?” 왕자가 물었지만 목소리가 나오지 않았습니다.",
              lambda: beach(put(castle, 640, 330, .7), put(person, 260, 560, 1.4, **LEGS, sit=True, eye="wide", mth="o"), put(person, 500, 560, 1.5, **PRINCE, arms=("out", "down"), mth="open"))),
             ("The Dance", "The prince took her into his castle. She could not speak or sing, but she danced more beautifully than anyone else. Every step hurt like a knife, but she smiled, because he was watching her.",
              "아름다운 춤", "왕자는 막내를 성으로 데려갔습니다. 막내는 말도 노래도 할 수 없었지만 춤을 아주 잘 추었습니다. 걸을 때마다 발이 아팠습니다. 하지만 왕자가 보고 있어서 웃으며 춤을 추었습니다.",
              lambda: hall(put(person, 400, 545, 1.65, **LEGS, arms=("up", "out")), put(person, 150, 560, 1.35, **PRINCE, mth="open"), put(person, 660, 560, 1.3, **LORD, arms=("up", "up"), mth="open"), note(270, 180), note(540, 180))),
             ("Good Friends", "They rode through the woods and climbed high hills together. “You remind me of a girl who once saved my life on the beach,” the prince told her. “I could only marry someone like her.”",
              "좋은 친구", "두 사람은 같이 말을 타고 숲에도 가고 산에도 갔습니다. 왕자가 말했습니다. “바닷가에서 나를 구해 준 여자가 있었어요. 나는 꼭 그 사람과 결혼하고 싶어요.”",
              lambda: scene(woods(), put(horse, 290, 560, 1.35), put(person, 270, 475, .98, **PRINCE, sit=True, mth="open"), put(person, 560, 560, 1.4, **LEGS))),
             ("No Words", "“It was I who saved you!” she wanted to say, but she had no voice. At night, she sat by the sea and cooled her tired feet in the water. Far away, she could hear her sisters singing.",
              "말할 수 없어요", "‘왕자님을 구한 사람은 바로 저예요!’ 막내는 이렇게 말하고 싶었지만 목소리가 없었습니다. 밤이 되면 막내는 바닷가에 앉았습니다. 멀리에서 언니들의 슬픈 노래가 들렸습니다.",
              lambda: beach(put(moon, 130, 110, 44), put(mermaid, 170, 400, .6, hair=DARK, mth="sad"), put(mermaid, 280, 380, .55, hair=BLACK, mth="sad"), put(person, 560, 560, 1.5, **LEGS, sit=True, eye="shut", mth="sad"), song(330, 200), song(230, 190), night=True)),
             ("The Other Princess", "One day, the prince had to visit the daughter of another king. When he saw her, he cried, “It’s you! You are the girl who found me on the beach!” He was so happy that he asked her to marry him.",
              "다른 나라의 공주", "어느 날 왕자는 다른 나라의 공주를 만나러 갔습니다. 왕자는 공주를 보고 깜짝 놀랐습니다. “바로 당신이군요! 바닷가에서 나를 구해 준 사람!” 왕자는 기뻐서 공주에게 결혼하자고 했습니다.",
              lambda: hall(put(person, 320, 550, 1.6, **PRINCE, arms=("down", "out"), mth="open"), put(person, 530, 550, 1.5, **BRIDE, arms=("out", "down"), mth="open"), put(heart, 425, 170, .9), put(person, 120, 565, 1.2, **LEGS, mth="sad"))),
             ("The Wedding Ship", "The wedding was held on a beautiful ship. Everybody laughed and danced until midnight. The little mermaid danced, too, although she knew that this was her last night in the world.",
              "배 위의 결혼식", "결혼식은 아름다운 배 위에서 했습니다. 모두 밤늦게까지 웃고 춤을 추었습니다. 막내도 같이 춤을 추었습니다. 하지만 막내는 이것이 자기의 마지막 밤이라는 것을 알고 있었습니다.",
              lambda: high_sea(put(moon, 110, 110, 44), put(ship, 430, 440, 1.5), put(person, 350, 345, .62, **PRINCE, arms=("up", "out"), mth="open"), put(person, 450, 345, .6, **BRIDE, arms=("out", "up"), mth="open"), put(person, 590, 345, .58, **LEGS, mth="sad"), night=True)),
             ("The Sisters", "Before sunrise, her sisters came up out of the water. Their long hair was gone. “We gave it to the witch for this black stone,” they said. “Put it on the prince’s heart. He will never wake up, but you will live!”",
              "언니들의 선물", "아침이 되기 전에 언니들이 왔습니다. 언니들의 긴 머리가 없었습니다. “머리를 마녀에게 주고 이 검은 돌멩이를 받았어. 이것을 왕자의 가슴에 놓아라. 그러면 왕자는 죽고 너는 살 수 있어!”",
              lambda: high_sea(put(mermaid, 200, 500, 1.2, style="boy", hair=DARK, arms=("down", "up"), mth="open"), put(mermaid, 380, 510, 1.2, style="boy", hair=BLACK, arms=("up", "down"), mth="open"), el(290, 250, 20, 17, BLACK, f'stroke="{WHITE}" stroke-width="4"'), ink(pa("M560 260H810V600H600Z", MID) + rc(540, 250, 270, 18, DARK)), put(person, 680, 256, .85, **LEGS, eye="wide", mth="o"), night=True)),
             ("Her Choice", "She looked at the prince, who was sleeping and smiling in a happy dream. The stone shook in her hand. She loved him too much to hurt him, and she threw it far out into the sea.",
              "막내의 선택", "막내는 자고 있는 왕자를 보았습니다. 왕자는 행복한 꿈을 꾸는 것처럼 웃고 있었습니다. 막내는 왕자를 정말 사랑했습니다. 그래서 돌멩이를 바다로 멀리 던졌습니다.",
              lambda: scene(inside(), ink(window(480, 50, 260, 190, "#2b2b2b", "")), in_bed(230, 560, 1.15, person(0, 0, 1, **PRINCE, eye="shut")), put(person, 590, 555, 1.5, **LEGS, arms=("down", "up"), mth="sad"), ink(el(700, 160, 15, 13, MID)), swoosh(650, 190))),
             ("Into the Light", "As the sun rose, she jumped into the water. But she did not turn into foam. She felt warm and light, and kind voices said, “You have a good heart. Come with us. We are the daughters of the air.”",
              "밝은 빛 속으로", "해가 뜨자 막내는 바다로 뛰어들었습니다. 그런데 막내는 사라지지 않았습니다. 몸이 따뜻하고 가벼워졌습니다. “너는 마음이 정말 착하구나. 이제 우리와 함께 가자.” 하늘에서 목소리가 들렸습니다.",
              lambda: high_sea(sunny(400, 390), put(person, 400, 330, 1.15, **LEGS, wings=True, arms=("up", "up"), mth="open"), put(person, 170, 260, .8, **FAIRY), put(person, 640, 260, .8, **FAIRY))),
             ("The Wind", "Now she flies over the world with the wind. She brings cool air to people who are hot and tired, and rain to dry fields. And sometimes, on summer evenings, you can hear her sing again.",
              "바람이 된 공주", "막내는 이제 바람과 함께 온 세상을 날아다닙니다. 더운 사람에게는 시원한 바람을 주고, 꽃에게는 비를 줍니다. 여름 저녁에 귀를 열면 막내의 아름다운 노래가 들릴지도 모릅니다.",
              lambda: scene(land(), put(person, 420, 340, 1.25, **LEGS, wings=True, arms=("out", "out"), mth="open"), swoosh(230, 260), note(600, 170), note(660, 250), flowers(120, 560), flowers(520, 565), put(person, 330, 580, .6, **JACK, arms=("up", "up"), mth="open"))),
         ]),
    dict(level=3, slug="09-thumbelina", title="Thumbelina", accent="#1c1c1c", ko="엄지공주",
         desc="A girl no bigger than a thumb travels through a very big world.", ko_desc="손가락만큼 작은 엄지공주가 아주 큰 세상을 여행합니다.",
         words="엄지 공주 두꺼비 나비 두더지 제비 왕자 씨앗 연못 벌레 꽃잎",
         cover=lambda: scene(land(460), sunny(120, 110), tulip(400, 590, 1.95, person(0, 0, 1, **THUMB, arms=("up", "up"), mth="open")), put(butterfly, 620, 220, 1.2), put(butterfly, 180, 300, 1.0)),
         pages=[
             ("A Magic Seed", "There was once a woman who wanted a child more than anything else. She went to a kind old witch, who gave her a small seed. “Plant it in a pot,” said the witch, “and you will see what happens.”",
              "이상한 씨앗", "옛날에 아이를 아주 갖고 싶어 하는 아주머니가 있었습니다. 마음이 따뜻한 할머니가 아주머니에게 작은 씨앗을 주었습니다. “이것을 땅에 심어 보세요. 좋은 일이 생길 거예요.”",
              lambda: scene(inside(), put(pane, 330, 50), put(pointed, 230, 555, 1.5, **WITCH, arms=("down", "out")), put(person, 540, 555, 1.5, **WOMAN, arms=("out", "down"), mth="open"), ink(el(400, 330, 11, 8, DARK)), strokes((400, 300, 400, 280), (376, 308, 362, 292), (424, 308, 438, 292), w=5))),
             ("The Flower Opens", "The seed grew into a red flower. When the woman kissed it, the flower opened with a little pop. Inside sat a beautiful girl who was no bigger than a thumb, so she was called Thumbelina.",
              "꽃에서 나온 아이", "씨앗에서 빨간 꽃이 자랐습니다. 아주머니가 꽃에 입을 맞추자 꽃이 열렸습니다. 꽃 안에는 손가락만큼 작은 여자아이가 앉아 있었습니다. 아주머니는 아이를 엄지공주라고 불렀습니다.",
              lambda: scene(inside(), tulip(480, 560, 1.6, person(0, 0, 1, **THUMB, arms=("up", "up"), mth="open")), put(person, 180, 555, 1.6, **WOMAN, arms=("up", "up"), eye="wide", mth="o"))),
             ("A Tiny Bed", "She slept in half a walnut shell under a blanket made of a rose leaf. During the day, she played on the table, where she sailed across a plate of water in a boat made from a flower.",
              "작은 침대", "엄지공주는 작은 그릇에서 자고 꽃잎을 이불로 썼습니다. 낮에는 식탁 위에서 놀았습니다. 접시에 물을 넣고 꽃잎을 배처럼 타면서 재미있게 놀았습니다.",
              lambda: scene(inside(), put(pane, 330, 40), counter(60, 420, 680, 190), ink(el(540, 396, 170, 30, WHITE) + el(540, 392, 130, 18, LIGHT)), ink(pa("M460 390Q540 420 620 390Q600 350 620 340Q540 372 460 340Q480 362 460 390Z", MID)), g(540, 372, .62, ink(person(0, 0, 1, **THUMB, arms=("out", "out"), mth="open"), 6)), ink(pa("M100 360Q110 424 200 420Q290 424 300 360Z", MID) + pa("M100 360Q200 330 300 360Q200 386 100 360Z", PALE)))),
             ("The Toad", "One night, an ugly toad hopped in through the window. “She would be a lovely wife for my son!” she said. She picked up the shell in which Thumbelina was sleeping and carried it off to her pond.",
              "두꺼비가 오다", "어느 날 밤 큰 두꺼비가 창문으로 들어왔습니다. “참 예쁜 아이구나! 내 아들이 좋아하겠어.” 두꺼비는 자고 있는 엄지공주를 데리고 연못으로 갔습니다.",
              lambda: scene(rc(0, 0, 800, 600, "#4a4a4a"), ink(window(440, 40, 280, 260, "#2b2b2b", el(650, 110, 24, 24, WHITE))), counter(60, 440, 680), put(toad, 560, 436, 2.0), ink(pa("M130 360Q140 444 240 440Q340 444 350 360Z", MID)), g(240, 420, .55, ink(person(0, 0, 1, **THUMB, eye="shut"), 6)), ink(pa("M130 372Q240 350 350 372Q340 444 240 440Q140 444 130 372Z", LIGHT)))),
             ("On the Leaf", "Thumbelina woke up on a leaf in the middle of the water, and she could not get away. “This is my son,” said the old toad. “You will soon live with him in the mud.” Thumbelina cried bitterly.",
              "잎 위에서", "엄지공주가 눈을 뜨니 연못 가운데의 큰 잎 위였습니다. 물이 많아서 도망갈 수 없었습니다. “이 아이가 내 아들이다. 너는 여기에서 같이 살아야 한다.” 엄지공주는 무서워서 울었습니다.",
              lambda: scene(lake(330), pad(390, 470, 1.4), put(person, 380, 470, 1.15, **THUMB, arms=("eyes", "eyes"), eye="none", mth="sad"), put(toad, 140, 560, 1.5), put(toad, 660, 560, 1.8))),
             ("The Kind Fish", "The fish in the pond had heard everything, and they felt sorry for her. They bit through the stem of the leaf, and it floated down the river, far away from the toads.",
              "친절한 물고기", "연못의 물고기들이 이 말을 모두 들었습니다. 물고기들은 엄지공주를 도와주고 싶었습니다. 그래서 잎을 물에서 끊어 주었습니다. 잎은 강을 따라 두꺼비에게서 멀리 갔습니다.",
              lambda: scene(lake(300), pad(400, 420, 1.4), put(person, 390, 420, 1.1, **THUMB, arms=("up", "up"), mth="open"), put(fish, 200, 530, 1.2), put(fish, 420, 550, 1.1), put(fish, 630, 520, 1.2, flip=True))),
             ("The Butterfly", "A white butterfly landed on the leaf. Thumbelina tied one end of a long grass to it and the other end to the leaf, and the butterfly pulled her along. The sun shone, and the water looked like gold.",
              "하얀 나비", "하얀 나비가 잎 위에 앉았습니다. 엄지공주는 긴 풀로 나비와 잎을 묶었습니다. 나비가 날자 잎은 더 빨리 갔습니다. 해가 밝고 물은 금처럼 아름다웠습니다.",
              lambda: scene(lake(320), sunny(110, 100), pad(280, 470, 1.3), put(person, 270, 470, 1.15, **THUMB, arms=("down", "up"), mth="open"), ln(346, 290, 560, 230, DARK, 4), put(butterfly, 610, 220, 1.5))),
             ("The Beetle", "Then a big beetle caught her and carried her up into a tree. “How ugly she is!” said the other beetles. “She has only two legs!” So he put her down on a flower and left her there alone.",
              "큰 벌레", "그때 큰 벌레가 엄지공주를 잡아서 나무 위로 데려갔습니다. “아이고, 못생겼네! 다리가 두 개밖에 없어!” 다른 벌레들이 말했습니다. 벌레는 엄지공주를 꽃 위에 두고 가 버렸습니다.",
              lambda: scene(land(520), ink(pa("M-10 420Q300 380 810 440V480Q300 430 -10 470Z", MID)), put(person, 390, 425, 1.15, **THUMB, mth="sad"), put(beetle, 180, 420, 1.3), put(beetle, 580, 432, 1.3), put(beetle, 710, 442, 1.1), leaf(60, 360, 2), leaf(300, 360, 2))),
             ("A Summer Alone", "All summer long, Thumbelina lived alone in the forest. She made a bed out of grass, ate honey from the flowers, and drank the water that lay on the leaves every morning.",
              "혼자 보낸 여름", "엄지공주는 여름 동안 숲에서 혼자 살았습니다. 풀로 침대를 만들고, 꽃에서 달고 맛있는 것을 먹었습니다. 아침마다 잎 위에 있는 깨끗한 물을 마셨습니다.",
              lambda: scene(land(460), sunny(120, 110), flowers(60, 560), flowers(560, 560), put(person, 390, 560, 1.4, **THUMB, arms=("up", "down"), mth="open"), put(bee, 560, 220, 1.2), put(bird, 250, 250, .9))),
             ("Winter", "But then the cold winter came. The birds flew away, the flowers died, and snow began to fall. For somebody so small, every snowflake was like a whole bucket of snow.",
              "추운 겨울", "그런데 추운 겨울이 왔습니다. 새들은 멀리 날아가고 꽃은 모두 죽었습니다. 하늘에서는 눈이 내렸습니다. 작은 엄지공주에게는 눈 하나도 아주 크고 무거웠습니다.",
              lambda: scene(winter(), put(person, 400, 555, 1.35, **dict(THUMB, hood=LIGHT), mth="sad", eye="shut"), "".join(el(40 + i * 137 % 740, 50 + i * i * 83 % 300, 15, 17, WHITE, f'stroke="{DARK}" stroke-width="4"') for i in range(14)))),
             ("The Field Mouse", "Hungry and shaking with cold, she knocked at the door of a field mouse. “You poor little thing!” said the mouse kindly. “Come into my warm room. You may stay if you keep it clean and tell me stories.”",
              "쥐 할머니", "엄지공주는 춥고 배가 고파서 쥐 할머니의 집을 찾아갔습니다. “아이고, 불쌍해라!” 할머니가 말했습니다. “따뜻한 방으로 들어와라. 청소를 하고 재미있는 이야기를 해 주면 같이 살아도 좋다.”",
              lambda: tunnel(put(mouse, 530, 500, 2.4, flip=True), put(person, 240, 520, 1.2, **dict(THUMB, hood=LIGHT), mth="open"), put(fire, 680, 510, .9))),
             ("The Rich Mole", "A neighbor often came to visit. He was a rich mole in a black coat who hated the sun and the flowers, although he had never seen them. When he heard Thumbelina sing, he wanted to marry her.",
              "부자 두더지", "옆집에는 돈이 많은 두더지가 살았습니다. 두더지는 해도 꽃도 본 적이 없었지만 아주 싫어했습니다. 어느 날 두더지는 엄지공주의 노래를 듣고 결혼하고 싶어졌습니다.",
              lambda: tunnel(put(mole, 570, 510, 1.65), put(person, 320, 515, 1.2, **THUMB, arms=("up", "down"), mth="open"), put(mouse, 130, 515, 1.6), note(420, 220), note(250, 210))),
             ("The Swallow", "One day, the mole showed them a long tunnel under the ground. A swallow was lying there. “It is only a dead bird,” said the mole. But Thumbelina felt so sorry for it that she could not sleep.",
              "제비를 만나다", "어느 날 두더지는 땅속의 긴 길을 보여 주었습니다. 거기에 제비 한 마리가 누워 있었습니다. “그냥 죽은 새야.” 두더지가 말했습니다. 하지만 엄지공주는 제비가 불쌍해서 잠을 잘 수 없었습니다.",
              lambda: tunnel(put(swallow, 250, 510, 1.7, eye="shut"), put(person, 480, 510, 1.15, **THUMB, mth="sad"), put(mole, 660, 515, 1.4))),
             ("A Warm Blanket", "That night, she made a blanket of grass and put it over the bird. Then she laid her head on its chest. Something was beating inside! The swallow was not dead. It had only been frozen with cold.",
              "따뜻한 이불", "그날 밤 엄지공주는 풀로 이불을 만들어 제비에게 덮어 주었습니다. 그리고 제비의 가슴에 귀를 가까이 했습니다. 작은 소리가 들렸습니다! 제비는 죽은 것이 아니라 너무 추웠던 것입니다.",
              lambda: tunnel(put(swallow, 380, 510, 2.0, eye="shut"), ink(pa("M240 500Q250 400 350 410Q440 400 450 500Z", MID)), strokes(*[(262 + i * 26, 490, 272 + i * 26, 430) for i in range(7)], c=WHITE, w=4), put(person, 640, 515, 1.2, **THUMB, arms=("out", "down")), put(heart, 420, 220, .7))),
             ("Spring", "She secretly took care of the swallow all winter. When spring came, it said, “Sit on my back and fly with me!” But Thumbelina knew that the old mouse would be sad, and she stayed.",
              "봄이 오다", "엄지공주는 겨울 동안 제비를 잘 돌보아 주었습니다. 봄이 오자 제비가 말했습니다. “내 등에 타고 같이 가요!” 하지만 엄지공주는 할머니가 걱정되어서 가지 않았습니다.",
              lambda: scene(land(460), sunny(680, 110), put(swallow, 310, 400, 1.6), put(person, 560, 560, 1.25, **THUMB, arms=("up", "down"), mth="sad"), flowers(100, 565), flowers(620, 570))),
             ("You Must Marry Him", "“You are going to marry the mole in autumn,” said the field mouse. “He is rich, and his house is warm.” Thumbelina cried. If she married him, she would never see the sun again.",
              "두더지와 결혼하라고요?", "“가을에 두더지와 결혼해라.” 할머니가 말했습니다. “두더지는 부자고 집도 따뜻하단다.” 엄지공주는 울었습니다. 두더지와 결혼하면 땅속에서만 살아야 하기 때문입니다.",
              lambda: tunnel(put(mouse, 150, 515, 1.9), put(person, 400, 515, 1.25, **THUMB, arms=("eyes", "eyes"), eye="none", mth="sad"), put(mole, 620, 515, 1.55))),
             ("Goodbye, Sun", "On the day of the wedding, she went outside for the last time. “Goodbye, bright sun!” she called, and lifted her arms. Suddenly she heard a voice above her. It was the swallow!",
              "잘 있어, 해야", "결혼하는 날 엄지공주는 마지막으로 밖에 나갔습니다. “잘 있어, 밝은 해야!” 엄지공주가 하늘을 보며 말했습니다. 그때 위에서 반가운 목소리가 들렸습니다. 바로 제비였습니다!",
              lambda: scene(land(460), wheat(540), sunny(130, 110), put(person, 300, 560, 1.4, **THUMB, arms=("up", "up"), eye="wide", mth="open"), put(swallow, 580, 250, 1.4, flip=True))),
             ("Over the Mountains", "“Winter is coming, and I am flying to the warm countries,” said the swallow. “Come with me!” This time Thumbelina said yes. They flew over forests, over the sea, and over mountains covered with snow.",
              "산을 넘어서", "“곧 겨울이 와요. 나는 따뜻한 나라로 가요. 같이 가요!” 제비가 말했습니다. 이번에는 엄지공주도 좋다고 했습니다. 둘은 숲과 바다와 눈이 쌓인 높은 산을 넘어갔습니다.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), pa("M-10 560L150 380L270 500L430 350L600 520L700 430L810 540V610H-10Z", LIGHT, BLACK, 4), pa("M430 350L388 390L420 384L440 404L474 390Z", WHITE, BLACK, 3), put(swallow, 400, 300, 2.2), put(person, 370, 238, .8, **THUMB, sit=True, arms=("up", "up"), mth="open"), swoosh(120, 240))),
             ("The Flower Prince", "In a sunny land, the swallow put her down on a large white flower. To her surprise, a little man with wings was standing there. He was the prince of the flowers, and he was as small as she was.",
              "꽃의 왕자", "따뜻한 나라에서 제비는 엄지공주를 하얀 꽃 위에 내려 주었습니다. 그런데 꽃 안에 날개가 있는 작은 남자가 서 있었습니다. 꽃의 왕자였습니다. 왕자는 엄지공주만큼 작았습니다.",
              lambda: scene(land(470), sunny(400, 90), tulip(250, 590, 1.7, person(0, 0, 1, **TINY_PRINCE, arms=("down", "out"), mth="open")), tulip(550, 590, 1.7, person(0, 0, 1, **THUMB, eye="wide", mth="o")), put(swallow, 690, 190, .8))),
             ("Wings of Her Own", "“Will you be my queen?” asked the prince, and Thumbelina happily said yes. The flower people gave her a pair of wings, and at last she could fly. The swallow sang the most beautiful song at their wedding.",
              "날개를 받다", "“나와 결혼해 주세요.” 왕자가 말했습니다. 엄지공주는 기쁘게 좋다고 대답했습니다. 꽃의 나라 사람들은 엄지공주에게 날개를 선물했습니다. 이제 엄지공주는 하늘을 날 수 있습니다.",
              lambda: scene(land(470), put(heart, 400, 110, 1.2), put(person, 300, 420, 1.3, **TINY_PRINCE, arms=("down", "out"), mth="open"), put(person, 500, 420, 1.25, **THUMB, crown=True, wings=True, arms=("out", "up"), mth="open"), flowers(80, 570), flowers(330, 580), flowers(580, 570), put(swallow, 660, 190, .8, flip=True))),
         ]),
    dict(level=3, slug="10-the-frog-prince", title="The Frog Prince", accent="#1c1c1c", ko="개구리 왕자",
         desc="A princess makes a promise to a frog. Does she have to keep it?", ko_desc="공주가 개구리와 약속을 합니다. 공주는 그 약속을 지킬까요?",
         words="개구리 왕자 공주 우물 마녀 하인 마차",
         cover=lambda: scene(woods(), put(well, 260, 540, 1.15), put(king_frog, 260, 432, 1.1), put(person, 570, 560, 1.5, **BALLGIRL, arms=("up", "out"), mth="open"), gold(410, 560, 1.1)),
         pages=[
             ("The Golden Ball", "In the old days, there lived a king whose youngest daughter loved to play alone. On hot days, she sat by a deep well in the forest and threw a golden ball into the air. It was her favorite toy.",
              "금으로 만든 공", "옛날에 한 임금님에게 예쁜 막내 공주가 있었습니다. 공주는 더운 날이면 숲에 있는 우물 옆에서 놀았습니다. 공주가 가장 좋아하는 장난감은 금으로 만든 공이었습니다.",
              lambda: scene(woods(), put(well, 570, 550, 1.1), put(person, 270, 560, 1.55, **BALLGIRL, arms=("up", "up"), mth="open"), gold(270, 130, 1.1), swoosh(300, 170))),
             ("Splash!", "One afternoon, the ball did not fall into her hands. It hit the ground, rolled toward the well, and disappeared into the water with a splash. The well was so deep that she could not see the bottom.",
              "공이 빠졌어요", "어느 날 오후 공주는 공을 놓쳤습니다. 공은 땅에 떨어져서 우물 쪽으로 갔습니다. 그리고 물속으로 들어가 버렸습니다. 우물은 너무 깊어서 바닥이 보이지 않았습니다.",
              lambda: scene(woods(), put(well, 520, 550, 1.2), gold(500, 350, 1.0), speed(360, 470), put(person, 200, 560, 1.45, **BALLGIRL, arms=("out", "out"), eye="wide", mth="o"))),
             ("A Voice", "The princess began to cry, louder and louder. Suddenly somebody said, “What is the matter, Princess? Your tears would move a stone.” She looked around and saw a frog, who had put his head out of the water.",
              "누구의 목소리일까?", "공주는 큰 소리로 울기 시작했습니다. 그때 누가 말했습니다. “공주님, 왜 그렇게 우세요?” 공주는 여기저기 보았습니다. 개구리 한 마리가 우물 위에 앉아 있었습니다.",
              lambda: scene(woods(), put(well, 540, 550, 1.2), put(king_frog, 540, 436, 1.0, crown=False), put(person, 220, 560, 1.5, **BALLGIRL, arms=("eyes", "eyes"), eye="none", mth="sad"))),
             ("The Frog’s Offer", "“I am crying because my golden ball has fallen into the well,” she explained. “I can bring it back,” said the frog, “but what will you give me?” “Anything you want! My dresses, my jewels, even my crown!”",
              "개구리의 질문", "“금 공이 우물에 빠졌어.” 공주가 말했습니다. “제가 가져올 수 있어요. 그러면 저에게 무엇을 주시겠어요?” “네가 원하는 것은 모두 줄게! 예쁜 옷도 좋고 비싼 반지도 좋아!”",
              lambda: scene(woods(), put(well, 560, 550, 1.2), put(king_frog, 560, 436, 1.1, crown=False), put(person, 240, 560, 1.55, **BALLGIRL, arms=("down", "out"), mth="open"))),
             ("What the Frog Wanted", "“I don’t need jewels,” answered the frog. “I want to be your friend. Let me sit next to you at the table, eat from your plate, and sleep in your room. If you promise me that, I will get your ball.”",
              "개구리가 원하는 것", "“저는 옷도 반지도 필요 없어요.” 개구리가 대답했습니다. “저는 공주님의 친구가 되고 싶어요. 공주님 옆에서 밥을 먹고, 공주님 방에서 자고 싶어요. 약속하시면 공을 가져올게요.”",
              lambda: scene(woods(), put(king_frog, 290, 560, 2.3, crown=False), put(person, 580, 560, 1.4, **BALLGIRL, eye="wide"), put(heart, 400, 240, .6))),
             ("A Promise", "“Yes, yes, I promise!” said the princess. But she thought, “What a silly frog! He lives in the water with the other frogs. He can never be a friend to a human being.”",
              "쉬운 약속", "“그래, 약속할게!” 공주가 얼른 말했습니다. 하지만 속으로는 다르게 생각했습니다. ‘바보 같은 개구리네! 개구리가 어떻게 사람의 친구가 될 수 있어?’",
              lambda: scene(woods(), put(king_frog, 180, 560, 1.5, crown=False), put(person, 510, 560, 1.65, **BALLGIRL, arms=("down", "up")))),
             ("Up Again", "The frog jumped into the dark water and went down, down, down. After a while, he came up again with the ball in his mouth and dropped it on the grass. The princess picked it up and danced with joy.",
              "다시 찾은 공", "개구리는 깊은 물속으로 들어갔습니다. 조금 뒤 개구리가 공을 가지고 올라왔습니다. 공주는 공을 받고 너무 기뻐서 춤을 추었습니다.",
              lambda: scene(woods(), put(well, 560, 550, 1.2), g(560, 420, 1.1, ink(frog(0, 0, 1, jump=True))), gold(470, 380, .9), put(person, 230, 560, 1.5, **BALLGIRL, arms=("up", "up"), mth="open"))),
             ("Wait for Me!", "Then she ran home as fast as she could. “Wait! Wait!” called the frog. “I can’t run like you!” But she did not listen, and by dinner time she had forgotten him completely.",
              "같이 가요!", "공주는 공을 들고 빨리 집으로 뛰어갔습니다. “같이 가요! 저는 그렇게 빨리 갈 수 없어요!” 개구리가 소리쳤습니다. 하지만 공주는 듣지 않았고, 개구리를 금방 잊어버렸습니다.",
              lambda: scene(woods(), put(king_frog, 170, 560, 1.5, crown=False), speed(370, 470), put(person, 560, 555, 1.45, **BALLGIRL, arms=("out", "up"), mth="open"), gold(690, 300, .9))),
             ("Somebody Knocks", "The next day, while the princess was having dinner with the king, something came up the stairs. Splish, splash, splish, splash! Then there was a knock, and a voice cried, “Princess, open the door for me!”",
              "문을 두드리는 소리", "다음 날 공주는 임금님과 저녁을 먹고 있었습니다. 그때 계단에서 이상한 소리가 들렸습니다. 누가 문을 두드리며 말했습니다. “공주님, 문을 열어 주세요!”",
              lambda: hall(put(person, 180, 530, 1.4, **KING), put(person, 380, 530, 1.35, **BALLGIRL, eye="wide", mth="o"), counter(90, 450, 400), put(bowl, 180, 448, .7), put(bowl, 380, 448, .7), ink(rc(570, 190, 150, 300, MID) + el(594, 350, 8, 8, BLACK)), strokes((546, 300, 520, 290), (546, 340, 516, 340), (546, 380, 520, 390), w=6))),
             ("At the Door", "She ran to see who it was. When she saw the frog on the floor, she shut the door quickly and sat down again. Her heart was beating fast. “Why are you so pale?” asked the king. “Is there a giant outside?”",
              "문 앞의 개구리", "공주는 문을 열고 깜짝 놀랐습니다. 문 앞에 그 개구리가 앉아 있었습니다! 공주는 얼른 문을 닫고 자리로 돌아왔습니다. “왜 그러니? 밖에 무서운 사람이 있니?” 임금님이 물었습니다.",
              lambda: hall(ink(rc(90, 130, 230, 400, MID) + rc(110, 150, 190, 380, WHITE)), put(king_frog, 205, 530, 1.4, crown=False), put(person, 500, 555, 1.6, **BALLGIRL, arms=("up", "up"), eye="wide", mth="o"))),
             ("The Whole Story", "“No, Father, it’s only a horrible frog,” she said. Then she had to tell him about the well, the ball, and the promise. “I never thought that he would leave the water and come here,” she added.",
              "모든 이야기", "“아니요, 그냥 개구리예요.” 공주는 우물과 공과 약속 이야기를 모두 했습니다. “개구리가 정말 우리 집까지 올 줄은 몰랐어요.” 공주가 작은 소리로 말했습니다.",
              lambda: hall(put(person, 260, 550, 1.6, **KING), put(person, 540, 550, 1.5, **BALLGIRL, arms=("down", "up"), mth="sad"))),
             ("Keep Your Promise", "The king looked at her seriously. “If you make a promise, you must keep it,” he said, “even if you made it to a frog. He helped you when you were in trouble. Now go and let him in.”",
              "약속은 지켜야 한다", "임금님이 공주에게 말했습니다. “약속을 했으면 꼭 지켜야 한다. 개구리와 한 약속도 똑같이 중요하다. 네가 어려울 때 도와준 친구가 아니냐? 어서 문을 열어 주어라.”",
              lambda: hall(put(person, 280, 550, 1.75, **KING, arms=("down", "up"), mth="open"), put(person, 570, 555, 1.4, **BALLGIRL, mth="sad"))),
             ("From One Plate", "The frog hopped in and followed her to her chair. “Lift me up, please,” he said, “and push your plate closer.” The frog enjoyed his dinner very much, but the princess could hardly eat anything.",
              "같은 접시로", "개구리는 공주를 따라 들어왔습니다. “저를 식탁 위에 올려 주세요. 그리고 접시를 이쪽으로 주세요.” 개구리는 맛있게 먹었습니다. 하지만 공주는 거의 먹지 못했습니다.",
              lambda: hall(put(person, 210, 530, 1.45, **KING), put(person, 590, 530, 1.4, **BALLGIRL, mth="sad"), counter(120, 450, 560), ink(el(460, 444, 60, 12, WHITE)), put(king_frog, 440, 444, 1.05, crown=False), put(bowl, 250, 448, .7))),
             ("Up the Stairs", "“Thank you. Now I am tired,” said the frog. “Please take me to your room.” The princess picked him up with two fingers, carried him upstairs, and put him down in the farthest corner.",
              "공주의 방으로", "“고마워요. 이제 피곤하네요. 공주님 방으로 데려가 주세요.” 개구리가 말했습니다. 공주는 개구리를 손가락 두 개로 들었습니다. 그리고 방에서 가장 먼 곳에 내려놓았습니다.",
              lambda: scene(inside(), ink("".join(rc(420 + i * 64, 500 - i * 62, 400, 70 + i * 62, LIGHT if i % 2 else WHITE) for i in range(6))), put(person, 260, 555, 1.5, **BALLGIRL, arms=("down", "out"), mth="sad"), put(king_frog, 390, 372, .85, crown=False))),
             ("It Is Cold Here", "“It’s cold on the floor,” said a small voice in the dark. “In the well, I was always alone, too.” The princess lay awake for a while. Then she got up and gave the frog her softest pillow.",
              "바닥이 추워요", "“바닥이 추워요.” 어두운 방에서 작은 목소리가 들렸습니다. “우물에서도 저는 언제나 혼자였어요.” 공주는 잠이 오지 않았습니다. 그래서 일어나서 개구리에게 따뜻한 베개를 주었습니다.",
              lambda: scene(rc(0, 0, 800, 600, "#4a4a4a"), ink(window(320, 40, 170, 170, "#2b2b2b", el(440, 100, 20, 20, WHITE))), rc(0, 440, 800, 160, MID), put(person, 280, 555, 1.5, **BALLGIRL, arms=("down", "out")), ink(rc(450, 510, 200, 56, WHITE, 24)), put(king_frog, 550, 520, 1.2, crown=False))),
             ("Stories at Night", "The frog began to tell her funny stories about fish, kings, and faraway countries. The princess laughed until her stomach hurt. The next day, she showed him the garden, and he sat on her shoulder.",
              "재미있는 이야기", "개구리는 물고기와 먼 나라의 재미있는 이야기를 해 주었습니다. 공주는 배가 아플 때까지 웃었습니다. 다음 날 공주는 개구리를 어깨 위에 앉게 하고 정원을 보여 주었습니다.",
              lambda: scene(land(), sunny(120, 110), put(tree, 680, 440, 1.2), put(person, 380, 560, 1.65, **BALLGIRL, arms=("out", "up"), mth="open"), put(king_frog, 262, 372, .75, crown=False), flowers(60, 565), flowers(530, 570))),
             ("The Third Morning", "On the third morning, the frog lay on his pillow and did not move. “Please wake up!” cried the princess. “You are my best friend!” And without thinking, she kissed him on his cold, green head.",
              "셋째 날 아침", "셋째 날 아침 개구리는 누워서 움직이지 않았습니다. “일어나! 너는 나의 가장 좋은 친구야!” 공주가 울면서 말했습니다. 그리고 개구리의 차가운 머리에 입을 맞추었습니다.",
              lambda: scene(inside(), put(pane, 330, 40), ink(rc(330, 500, 240, 60, WHITE, 24)), put(sick_frog, 450, 512, 1.3), put(person, 220, 555, 1.5, **BALLGIRL, arms=("down", "out"), eye="shut", mth="sad"), tears(192, 330), put(heart, 460, 320, .8))),
             ("No Frog at All", "There was a flash of light, and the frog was gone. In his place stood a young prince with kind, friendly eyes. The princess was so surprised that she could not say a word.",
              "개구리가 사라지다", "갑자기 방이 밝아지고 개구리가 사라졌습니다. 그 자리에는 눈이 따뜻한 젊은 왕자가 서 있었습니다. 공주는 너무 놀라서 아무 말도 하지 못했습니다.",
              lambda: scene(inside(), shine(500, 310, 220), put(person, 500, 555, 1.65, **PRINCE, arms=("out", "out"), mth="open"), put(person, 190, 560, 1.4, **BALLGIRL, arms=("up", "up"), eye="wide", mth="o"))),
             ("The Witch’s Spell", "“A wicked witch turned me into a frog,” he told her. “I had to stay in that well until a princess became my friend. You kept your promise, and that has saved me.”",
              "왕자의 이야기", "“나쁜 마녀가 저를 개구리로 만들었어요.” 왕자가 말했습니다. “공주님과 친구가 될 때까지 저는 우물에서 살아야 했어요. 공주님이 약속을 지켜서 제가 돌아올 수 있었어요.”",
              lambda: scene(inside(), put(person, 560, 555, 1.6, **PRINCE, arms=("up", "down"), mth="open"), put(person, 320, 555, 1.5, **BALLGIRL), ink(pa("M30 190Q30 50 160 50Q290 60 280 180Q270 290 150 290Q40 290 30 190Z", WHITE)), g(120, 268, .62, ink(pointed(0, 0, 1, **WITCH, arms=("down", "up"), mth="open"), 6)), put(king_frog, 215, 262, .6))),
             ("Faithful Henry", "They were married a year later. A coach with white horses came to take them to his kingdom, driven by his old servant Henry, who had never stopped looking for him. And the golden ball went with them.",
              "행복한 두 사람", "일 년 뒤 두 사람은 결혼했습니다. 왕자의 나라에서 마차가 왔습니다. 왕자를 오랫동안 찾던 하인이 마차를 가져왔습니다. 두 사람은 금 공도 가지고 왕자의 나라로 떠났습니다.",
              lambda: scene(land(), put(castle, 160, 430, .8), put(royal_coach, 470, 560, 1.15), put(horse, 680, 560, .95), put(person, 130, 565, 1.2, **PRINCE, arms=("down", "up"), mth="open"), put(person, 270, 565, 1.15, **BALLGIRL, arms=("up", "down"), mth="open"), gold(350, 560, .9))),
         ]),
]

TALES4 = [b | dict(pages=[(t, x, art) for t, x, _, _, art in b["pages"]]) for b in BOOKS4]
TALES4_KO = [b | dict(slug=b["slug"] + "-ko", lang="ko", words=b["words"].split(), title=b["ko"], desc=b["ko_desc"], pages=[(t, x, art) for _, _, t, x, art in b["pages"]]) for b in BOOKS4]
