"""Level 3: five classic tales in long, connected sentences, 20 pages each, with ink pictures."""
from tales2 import *


# ---------------------------------------------------------------- places and things
def town(*p, night=False):
    back = dark(430) if night else land(430)
    return scene(back, *[home(x, 430, s) for x, s in ((90, 1.0), (290, .85), (480, 1.05), (690, .9))], *p)


def hall(*p):
    """A room in a castle."""
    pillars = "".join(rc(x, 0, 46, 430, LIGHT) + rc(x - 10, 400, 66, 30, MID) + rc(x - 10, 8, 66, 22, MID) for x in (14, 740))
    return scene(inside(), ink(pillars, 3), ink(pa("M150 10Q280 110 400 10Q520 110 650 10Z", MID), 3), *p)


def mirror(x, y, s=1):
    return g(x, y, s, rc(-10, -40, 20, 40, DARK), rc(-60, -12, 120, 14, DARK, 6), el(0, -190, 92, 154, DARK), el(0, -190, 76, 136, WHITE), pa("M-40 -230L10 -290M-30 -190L40 -270", "none", LIGHT, 7))


def loom(x, y, s=1):
    bars = rc(-130, -250, 16, 250, MID) + rc(114, -250, 16, 250, MID) + rc(-140, -256, 280, 18, LIGHT) + rc(-130, -90, 260, 18, LIGHT)
    return g(x, y, s, bars)


def sack(x, y, s=1, c=MID):
    return g(x, y, s, pa("M-40 0Q-64 -56 -18 -84L-30 -108H30L18 -84Q64 -56 40 0Z", c), ln(-20, -84, 20, -84, DARK, 7))


def candle(x, y):
    return ink(rc(x - 7, y - 50, 14, 50, WHITE)) + ink(pa(f"M{x} {y-84}q-14 18 0 28q14 -10 0 -28Z", WHITE), 3)


def scissors(x, y, s=1):
    return g(x, y, s, ln(-6, -10, 44, -70, LIGHT, 9), ln(6, -10, -44, -70, LIGHT, 9), el(-18, 6, 13, 13, DARK), el(18, 6, 13, 13, DARK), el(-18, 6, 5, 5, WHITE), el(18, 6, 5, 5, WHITE))


def apple(x, y, s=1, half=False):
    white = pa("M0 -30Q-34 -44 -34 -6Q-28 26 0 22Z", WHITE) if half else ""
    return g(x, y, s, pa("M0 -30Q-34 -44 -34 -6Q-28 26 0 22Q28 26 34 -6Q34 -44 0 -30Z", DARK), white, pa("M0 -30Q2 -44 10 -50", "none", MID, 5))


def thorns(y=600):
    s = ""
    for i in range(9):
        x = -20 + i * 100
        s += pa(f"M{x} {y}Q{x+30} {y-130} {x+90} {y-60}T{x+170} {y-20}", "none", DARK, 10)
        s += "".join(pa(f"M{x+a} {y-b}l8 -24l10 20Z", DARK) for a, b in ((22, 70), (58, 88), (92, 60)))
    return ink(s, 2)


def keep(x, y, girl="", braid=0):
    """Rapunzel's tower; `braid` is how far the hair hangs down."""
    s = rc(-80, -380, 160, 380, PALE) + rc(-96, -400, 192, 30, LIGHT) + pa("M-112 -400L0 -540L112 -400Z", MID)
    bricks = strokes(*[(a + b % 2 * 24, -60 - b * 50, a + b % 2 * 24 + 26, -60 - b * 50) for b in range(6) for a in (-66, -14, 30)], c=MID, w=3)
    gap = pa("M-40 -230V-310Q0 -360 40 -310V-230Z", BLACK)
    hair = "".join(el(0, -222 + i * 22, 13, 14, LIGHT) for i in range(int(braid / 22)))
    return g(x, y, 1, ink(s), bricks, gap, g(0, -186, .52, ink(girl, 6)) if girl else "", ink(rc(-52, -236, 104, 14, LIGHT, 3) + rc(-46, -224, 92, 44, PALE)) if girl else "", ink(hair, 3))


def mountain(opened=False):
    s = pa("M300 470L560 60L640 150L820 -20V470Z", LIGHT, BLACK, 5) + pa("M560 60L520 124L556 110L580 140L602 108Z", WHITE, BLACK, 3) + strokes((440, 380, 480, 320), (700, 260, 740, 200), (420, 440, 445, 400), c=MID, w=5)
    door = pa("M520 480V350Q590 270 660 350V480Z", BLACK if opened else MID, BLACK, 6)
    return s + door + ("" if opened else ln(590, 312, 590, 478, BLACK, 4))


def wheat(y=560):
    return "".join(pa(f"M{20+i*31} {y}q4 -40 0 -76", "none", MID, 4) + el(20 + i * 31, y - 84, 6, 15, LIGHT, f'stroke="{DARK}" stroke-width="2"') for i in range(26))


def glass_bed(x, y, who=""):
    return (ink(rc(x - 220, y - 60, 440, 46, LIGHT, 6) + rc(x - 190, y - 14, 24, 40, DARK) + rc(x + 166, y - 14, 24, 40, DARK)) + g(x - 130, y - 92, 1, who)
            + pa(f"M{x-214} {y-62}V{y-190}Q{x-210} {y-206} {x-190} {y-206}H{x+190}Q{x+210} {y-206} {x+214} {y-190}V{y-62}Z", "none", DARK, 6)
            + strokes((x - 60, y - 190, x - 90, y - 150), (x + 60, y - 190, x + 10, y - 124), c=LIGHT, w=6))


# ---------------------------------------------------------------- animals
def rat(x, y, s=1):
    return mouse(x, y, s).replace(LIGHT, MID).replace(f'ry="13.0" fill="{MID}"', f'ry="13.0" fill="{DARK}"')


def rats(*at, flip=False):
    return "".join(put(rat, x, y, s, flip=flip) for x, y, s in at)


def puss(x, y, s=1, arms=("down", "down"), mth="smile", eye="open", boots=True, bag=False):
    c, d = "#b0b0b0", DARK
    p = [pa("M30 -60Q92 -60 84 -130", "none", c, 14), rc(-27, -70, 22, 60, c, 8), rc(5, -70, 22, 60, c, 8)]
    if boots:
        p += [rc(-32, -46, 28, 44, d, 6), rc(4, -46, 28, 44, d, 6), el(-24, -4, 24, 10, d), el(24, -4, 24, 10, d), rc(-35, -52, 33, 13, MID, 4), rc(2, -52, 33, 13, MID, 4)]
    else:
        p += [el(-18, -5, 18, 9, c), el(18, -5, 18, 9, c)]
    p += [el(0, -98, 36, 46, c), el(0, -94, 20, 32, WHITE), rc(-35, -78, 70, 11, d if boots else c, 3)]
    paths = {"down": ("M28 -122Q48 -104 46 -82", 46, -80), "up": ("M28 -124Q54 -138 62 -170", 63, -172), "out": ("M28 -122Q52 -118 76 -120", 78, -120)}
    for side, a in ((-1, arms[0]), (1, arms[1])):
        m, hx, hy = paths[a]
        p.append(f'<g transform="scale({side} 1)">' + pa(m, "none", c, 17) + el(hx, hy, 10, 10, WHITE) + "</g>")
    p.append(cat(0, -52, 1, c=c, d=d, pose="head", mth=mth, eye=eye))
    if boots:
        p += [pa("M-36 -196Q-30 -236 0 -236Q32 -236 38 -196Z", d), el(0, -196, 66, 11, d), pa("M30 -204Q60 -262 92 -250Q70 -240 40 -200Z", WHITE)]
    if bag:
        p += [ln(-28, -134, 30, -84, DARK, 6), g(44, -40, .55, sack(0, 0))]
    return g(x, y, s, *p)


def lion(x, y, s=1):
    mane = "".join(el(math.cos(i * math.pi / 7) * 48, -110 + math.sin(i * math.pi / 7) * 44, 20, 20, DARK) for i in range(14))
    return g(x, y, s, mane, cat(0, 0, 1, c="#c4c4c4", d="#b0b0b0", mth="open", eye="open"), pa("M-20 -100Q0 -66 20 -100Z", BLACK), pa("M-12 -98l5 11l5 -11M2 -98l5 11l5 -11", WHITE, WHITE, 2), strokes((-28, -134, -8, -126), (28, -134, 8, -126), w=5))


# ---------------------------------------------------------------- people
def dwarf(x, y, s=1, i=0, **k):
    return pointed(x, y, s, cap=(DARK, MID, "#858585")[i % 3], **dict(hair=WHITE, shirt=(MID, DARK, LIGHT)[i % 3], pants=DARK, beard=WHITE) | k)


def dwarfs(x, y, s=.62, n=7, d=104, **k):
    return "".join(put(dwarf, x + i * d, y + i % 2 * 14, s, i=i, **k) for i in range(n))


def piper(x, y, s=1, play=True, **k):
    tune = pa("M6 -140L62 -112", "none", WHITE, 11) + "".join(el(24 + i * 11, -131 + i * 5.5, 2.5, 2.5, BLACK) for i in range(4)) if play else ""
    half = pa("M0 -117Q14 -116 28 -112L30 -44Q15 -41 0 -41Z", LIGHT)
    arms = ("down", "front") if play else ("down", "down")
    return g(x, y, s, person(0, 0, 1, **dict(hair=BLACK, shirt=DARK, pants=LIGHT, hat=DARK, arms=arms, mth="o" if play else "smile") | k), half, pa("M30 -206Q64 -262 96 -246Q72 -240 40 -202Z", WHITE), tune,
             el(58, -110, 10, 10, WHITE) if play else "")


def bare_king(x, y, s=1, **k):
    dots = "".join(el(a, b, 4, 4, MID) for a, b in ((-20, -44), (-10, -30), (10, -44), (20, -30), (-14, -18), (14, -18)))
    return g(x, y, s, person(0, 0, 1, **dict(hair=LIGHT, shirt=WHITE, pants=WHITE, beard=LIGHT, crown=True) | k), dots, ln(-28, -52, 28, -52, DARK, 5), ln(0, -50, 0, -30, MID, 3), ln(-12, -110, -12, -86, MID, 3), ln(12, -110, 12, -86, MID, 3))


def crowd(y=560, s=.9, n=7, **k):
    looks = (dict(hair=DARK, shirt=LIGHT), dict(style="girl", hair=MID, shirt=DARK), dict(hair=BLACK, shirt=MID, hat=DARK), dict(style="girl", hair=LIGHT, shirt=LIGHT, bun=LIGHT), dict(hair=WHITE, shirt=DARK, beard=WHITE),
             dict(style="girl", hair=BLACK, shirt=MID), dict(hair=MID, shirt=DARK))
    return "".join(put(person, 70 + i * 660 / (n - 1), y + i % 2 * 16, s, **looks[i % 7] | k) for i in range(n))


def lying(x, y, s=1, **k):
    return g(x, y, s, ink(person(0, 0, 1, **k)), rot=-90)


KING = dict(hair=LIGHT, shirt=DARK, gown=DARK, beard=LIGHT, crown=True)
EMPEROR = dict(hair=LIGHT, shirt=MID, gown=MID, beard=LIGHT, crown=True)
THIEF1, THIEF2 = dict(hair=BLACK, shirt=DARK, pants=MID, hat=DARK), dict(hair=DARK, shirt=LIGHT, pants=DARK, hat=MID)
MINISTER = dict(hair=WHITE, shirt=DARK, pants=DARK, beard=WHITE, specs=True)
OFFICER = dict(hair=BLACK, shirt=LIGHT, pants=DARK, hat=BLACK)
TOMMY = dict(hair=MID, shirt=LIGHT, pants=DARK)
LORD = dict(hair=MID, shirt=DARK, pants=LIGHT)
PRINCESS = dict(style="girl", hair=DARK, shirt=LIGHT, gown=LIGHT, crown=True)
OGRE = dict(hair=BLACK, shirt=MID, pants=DARK, beard=DARK)
MAYOR = dict(hair=WHITE, shirt=DARK, pants=MID, hat=BLACK)
RAPUNZEL = dict(style="girl", hair=LIGHT, shirt=MID, gown=MID)
SHORN = dict(hair=LIGHT, shirt=MID, gown=MID)
HUSBAND, WOMAN = dict(hair=DARK, shirt=LIGHT, pants=DARK), dict(style="girl", hair=DARK, shirt=LIGHT, apron=True)
SNOW = dict(style="girl", hair=BLACK, shirt=WHITE, gown=WHITE)
QUEEN = dict(style="girl", hair=MID, shirt=DARK, gown=DARK, crown=True)
HAG = dict(style="girl", hair=LIGHT, shirt=MID, hood=DARK, apron=True)


TALES3 = [
    dict(level=3, slug="01-the-emperors-new-clothes", title="The Emperor’s New Clothes", accent="#1c1c1c",
         desc="Two strangers promise an emperor a suit that foolish people cannot see.",
         cover=lambda: town(put(bare_king, 400, 560, 1.6, arms=("out", "up")), put(person, 170, 565, 1.0, **MINISTER, eye="wide", mth="o"), put(person, 630, 565, .95, **JACK, arms=("up", "down"), mth="open")),
         pages=[
             ("The Emperor", "Many years ago, there lived an emperor who loved new clothes more than anything else in the world. He had a different coat for every hour of the day, and he spent most of his time in front of the mirror.",
              lambda: hall(put(mirror, 570, 560, 1.25), put(person, 270, 550, 1.6, **EMPEROR, arms=("out", "up"), mth="open"))),
             ("Two Strangers", "One day, two strangers arrived in the city. They told everyone that they were the best weavers in the country. In fact, they were only clever thieves who had never made a piece of cloth in their lives.",
              lambda: town(put(person, 270, 560, 1.4, **THIEF1, arms=("down", "up"), mth="open"), put(person, 500, 560, 1.4, **THIEF2, arms=("out", "down")), put(sack, 650, 570, 1.0))),
             ("Magic Cloth", "“Our cloth is not only beautiful,” they explained to the emperor. “It is also magic. People who are foolish, or who are not good enough for their jobs, cannot see it at all.”",
              lambda: hall(put(person, 600, 550, 1.6, **EMPEROR, eye="wide"), put(person, 160, 555, 1.3, **THIEF1, arms=("down", "up"), mth="open"), put(person, 340, 555, 1.3, **THIEF2, arms=("up", "out"), mth="open"), *[star(x, y, 11, MID) for x, y in ((250, 190), (430, 220), (340, 160))])),
             ("A Useful Suit", "“How useful!” thought the emperor. “If I wear clothes like that, I will know which of my men are foolish.” He gave the two strangers a large bag of gold and ordered them to begin at once.",
              lambda: hall(put(person, 250, 550, 1.6, **EMPEROR, arms=("down", "out")), put(sack, 400, 430, .9), put(person, 540, 555, 1.35, **THIEF1, arms=("out", "down"), mth="open"), put(person, 680, 555, 1.3, **THIEF2, arms=("up", "up"), mth="open"))),
             ("The Empty Loom", "The thieves set up a loom and pretended to work until late at night. They asked for the finest silk and gold thread, but they hid all of it in their own bags. The loom stayed completely empty.",
              lambda: scene(inside(), ink(window(320, 40, 160, 120, "#2b2b2b")), put(loom, 400, 560, 1.3), put(person, 130, 555, 1.35, **THIEF1, arms=("down", "out")), put(person, 670, 555, 1.35, **THIEF2, arms=("out", "down")), put(sack, 60, 580, .8), put(sack, 745, 580, .8))),
             ("The Old Minister", "After a week, the emperor wanted to know how the work was going. He felt a little nervous about going himself, so he sent his honest old minister, who was known to be very wise.",
              lambda: hall(put(person, 230, 550, 1.65, **EMPEROR, arms=("down", "out"), mth="open"), put(person, 560, 550, 1.45, **MINISTER))),
             ("Nothing to See", "The minister opened his eyes as wide as he could, but he saw nothing. “Oh dear!” he thought. “Am I foolish? Nobody must ever find out that I cannot see the cloth!”",
              lambda: scene(inside(), put(loom, 500, 550, 1.4), put(person, 180, 555, 1.6, **MINISTER, arms=("up", "up"), mth="o"))),
             ("A Lie", "“What do you think of it?” asked one of the thieves. “It is wonderful!” answered the minister quickly. “I will tell the emperor how much I like the colors.” The thieves smiled and asked for more gold.",
              lambda: scene(inside(), put(loom, 620, 520, 1.05), put(person, 180, 555, 1.5, **MINISTER, arms=("down", "up"), mth="open"), put(person, 420, 555, 1.35, **THIEF1, arms=("out", "out"), mth="open"), put(person, 690, 565, 1.3, **THIEF2, arms=("out", "down")))),
             ("Another Visitor", "Soon another officer was sent to look at the cloth. He could not see anything either, but he was afraid of losing his job. So he also praised the pattern that was not there.",
              lambda: scene(inside(), put(loom, 300, 540, 1.2), put(person, 610, 550, 1.6, **OFFICER, arms=("up", "down"), eye="wide", mth="open"), put(person, 110, 560, 1.3, **THIEF1, arms=("down", "out")))),
             ("The Talk of the Town", "Before long, the whole city was talking about the magic cloth. Everybody wanted to know whether their neighbors were foolish, but nobody said that they were worried about themselves.",
              lambda: town(crowd(555, 1.0, 6, mth="open"))),
             ("The Emperor Looks", "At last, the emperor went to see the cloth himself. “What is this?” he thought. “I see nothing at all! Am I not fit to be emperor?” But he nodded and said aloud, “It is magnificent!”",
              lambda: scene(inside(), put(loom, 540, 550, 1.35), put(person, 210, 550, 1.7, **EMPEROR, arms=("up", "out"), eye="wide", mth="o"))),
             ("Good Advice?", "His men looked and looked, and although they saw nothing, they all agreed with him. “Your Majesty should wear clothes made of this cloth in the great parade next week,” one of them suggested.",
              lambda: hall(put(person, 400, 545, 1.6, **EMPEROR), put(person, 170, 555, 1.4, **MINISTER, arms=("down", "up"), mth="open"), put(person, 630, 555, 1.4, **OFFICER, arms=("up", "down"), mth="open"))),
             ("Sixteen Candles", "The night before the parade, the thieves burned sixteen candles so that people could see how hard they were working. They cut the air with big scissors and sewed with needles that had no thread.",
              lambda: scene(inside(), ink(window(325, 40, 150, 120, "#2b2b2b")), put(person, 230, 530, 1.4, **THIEF1, arms=("down", "up")), put(person, 560, 530, 1.4, **THIEF2, arms=("out", "down")), put(scissors, 322, 310, .9), counter(40, 440, 720), *[candle(70 + i * 94, 436) for i in range(8)])),
             ("The Clothes Are Ready", "“The clothes are ready!” they announced in the morning. “Here are the trousers, and here is the coat. They are as light as air. You will feel as if you are wearing nothing.”",
              lambda: hall(put(person, 180, 555, 1.45, **THIEF1, arms=("out", "out"), mth="open"), put(person, 400, 555, 1.45, **THIEF2, arms=("out", "out"), mth="open"), put(person, 640, 550, 1.55, **EMPEROR, arms=("down", "up")))),
             ("A Perfect Fit", "The emperor took off his clothes and stood in front of the mirror while the thieves pretended to dress him. “How well they fit!” cried everyone in the room. Nobody told him the truth.",
              lambda: hall(put(mirror, 650, 560, 1.1), put(bare_king, 400, 550, 1.6, arms=("out", "out")), put(person, 180, 560, 1.3, **THIEF1, arms=("down", "out")), put(person, 80, 570, 1.1, **MINISTER, arms=("up", "down"), mth="open"))),
             ("The Parade", "Then the emperor walked proudly through the streets. Two servants followed him, holding up a long train that did not exist. They did not dare to show that their hands were empty.",
              lambda: town(put(bare_king, 560, 555, 1.6, arms=("down", "up")), put(person, 130, 560, 1.15, **OFFICER, arms=("down", "out")), put(person, 310, 560, 1.15, **LORD, arms=("down", "out")))),
             ("Beautiful!", "“What beautiful clothes!” people shouted from the windows. “How perfectly they fit him!” Nobody wanted to admit that they could not see anything, because they were afraid of looking foolish.",
              lambda: town(put(bare_king, 400, 500, 1.3, arms=("out", "up")), crowd(590, .8, 7, arms=("up", "up"), mth="open"))),
             ("A Small Voice", "Then a small child, who was sitting on his father’s shoulders, pointed at the emperor. “But he isn’t wearing anything!” he said in a clear voice.",
              lambda: town(put(person, 230, 325, .85, **JACK, sit=True, arms=("down", "out"), mth="open"), put(person, 230, 560, 1.4, **HUSBAND, arms=("up", "up"), eye="wide"), put(bare_king, 580, 555, 1.5, eye="wide"))),
             ("The Whole Crowd", "People began to whisper the child’s words to one another. Soon the whole crowd was shouting, “The child is right! The emperor isn’t wearing anything at all!”",
              lambda: town(crowd(500, .85, 7, mth="open", eye="wide"), crowd(590, .95, 6, mth="open", arms=("up", "down")))),
             ("The Truth", "The emperor’s face turned red, because he knew that they were right. But he walked on until the end of the parade. From that day, he listened to people who told him the truth, even when it hurt.",
              lambda: hall(put(person, 270, 550, 1.6, **EMPEROR, arms=("down", "out"), mth="open"), put(person, 560, 560, 1.15, **JACK, arms=("out", "up"), mth="open"), put(heart, 420, 170, 1.2))),
         ]),
    dict(level=3, slug="02-puss-in-boots", title="Puss in Boots", accent="#1c1c1c",
         desc="A poor young man owns nothing but a cat. Luckily, it is a very clever cat.",
         cover=lambda: scene(land(), put(castle, 620, 440, .9), put(puss, 340, 570, 1.7, arms=("out", "up"), mth="open")),
         pages=[
             ("Three Sons", "When an old miller died, he left everything he owned to his three sons. The oldest got the mill, the second got the donkey, and the youngest, whose name was Tom, got only the cat.",
              lambda: scene(land(), home(130, 440, 1.1), put(person, 130, 560, 1.4, **CUTTER), put(person, 290, 560, 1.35, **HUSBAND), put(donkey, 440, 520, .9), put(person, 640, 560, 1.3, **TOMMY, mth="sad"), put(cat, 740, 570, .8))),
             ("Only a Cat", "“What can I do with a cat?” Tom said sadly. “My brothers can earn money together, but I will surely go hungry.” He did not know that the cat understood every word.",
              lambda: scene(inside(), put(pane, 60, 60), put(person, 300, 550, 1.6, **TOMMY, sit=True, mth="sad"), put(cat, 560, 550, 1.5, c="#b0b0b0", d=DARK))),
             ("A Talking Cat", "“Don’t worry, master,” said the cat. “Just give me a bag and a pair of boots, and you will see that you are luckier than you think.” Tom was so surprised that he could hardly speak.",
              lambda: scene(inside(), put(pane, 320, 50), put(person, 220, 550, 1.6, **TOMMY, arms=("up", "up"), eye="wide", mth="o"), put(puss, 550, 550, 1.5, boots=False, arms=("down", "up"), mth="open"))),
             ("The New Boots", "Although Tom had very little money left, he bought the cat a fine pair of boots. The cat put them on, hung the bag over his shoulder, and walked into the forest like a gentleman.",
              lambda: scene(woods(), put(person, 170, 555, 1.3, **TOMMY, arms=("down", "up")), put(puss, 480, 560, 1.6, arms=("out", "down"), bag=True))),
             ("A Trick", "There he put some carrots in the open bag and lay down beside it, as still as a stone. Before long, a young rabbit that did not know about tricks jumped right into the bag.",
              lambda: scene(woods(), put(rabbit, 230, 560, 1.2, eye="open", flip=True), ink(pa("M380 570Q350 470 440 480Q470 530 440 570Z", MID) + el(392, 526, 18, 40, BLACK)), g(690, 515, 1.0, ink(puss(0, 0, 1, eye="shut")), rot=-90))),
             ("At the Castle", "Instead of taking the rabbit home, the cat went straight to the king’s castle. “Your Majesty,” he said with a deep bow, “this is a present from my master, the Marquis of Carabas.”",
              lambda: hall(put(person, 580, 550, 1.6, **KING, eye="wide"), put(puss, 230, 555, 1.4, arms=("down", "out"), mth="open"), put(rabbit, 400, 560, .7, eye="open"))),
             ("Many Presents", "For several months, the cat kept bringing presents to the king. The king had never met the Marquis of Carabas, but he began to think that he must be a rich and generous man.",
              lambda: hall(put(person, 400, 545, 1.6, **KING, arms=("up", "up"), mth="open"), put(puss, 160, 560, 1.3, arms=("up", "down")), put(basket, 600, 570, 1.2), put(hen, 700, 570, .9), put(fish, 290, 570, .7))),
             ("A Plan", "One morning, the cat heard that the king was going to drive along the river with his daughter. “Master,” he said to Tom, “if you follow my advice, your life will change today. Go and swim in the river!”",
              lambda: scene(lake(460), put(person, 220, 500, 1.3, **TOMMY, eye="wide", mth="o"), put(puss, 470, 500, 1.3, arms=("down", "out"), mth="open"))),
             ("Help!", "While Tom was swimming, the cat hid his old clothes under a rock. When the king’s coach came near, he shouted, “Help! The Marquis of Carabas is drowning, and thieves have stolen his clothes!”",
              lambda: scene(land(400), put(coach, 620, 410, .9), put(puss, 420, 430, 1.1, arms=("up", "up"), mth="open", eye="wide"), put(person, 170, 620, 1.2, **dict(TOMMY, shirt=WHITE), arms=("up", "up"), mth="o"), pa("M-10 520Q200 480 420 530T810 520V610H-10Z", LIGHT, BLACK, 4), waves(560, 1))),
             ("A New Suit", "The king recognized the cat at once and ordered his men to help. They pulled Tom out of the water and gave him a suit that was made for a prince. He looked very handsome in it.",
              lambda: scene(land(), put(tree, 90, 440, 1.0), put(person, 400, 555, 1.65, **LORD, arms=("out", "out")), put(person, 190, 560, 1.4, **KING, arms=("down", "up")), put(puss, 630, 560, 1.3, arms=("up", "up"), mth="open"))),
             ("In the Coach", "The king invited Tom to ride in the coach, and the princess smiled at him. Tom was so shy that he hardly said a word, which made her like him even more.",
              lambda: scene(inside(440), ink(rc(60, 50, 180, 170, LIGHT, 16) + rc(560, 50, 180, 170, LIGHT, 16)), put(person, 190, 540, 1.5, **KING), put(person, 410, 540, 1.45, **PRINCESS), put(person, 620, 540, 1.5, **LORD, eye="shut"), put(heart, 515, 160, .9), ink(rc(-10, 520, 820, 90, MID)))),
             ("The Farmers", "Meanwhile, the cat ran ahead and met some farmers who were working in a huge field. “When the king asks who owns this land,” he told them, “say that it belongs to the Marquis of Carabas!”",
              lambda: scene(land(), wheat(500), put(person, 500, 555, 1.35, **CUTTER, eye="wide"), put(person, 670, 560, 1.3, **WOMAN, eye="wide"), put(puss, 230, 560, 1.5, arms=("down", "up"), mth="open"))),
             ("Wonderful Land", "The farmers did as they were told. “You have wonderful land,” said the king. Tom only smiled politely, because he was just as surprised as everybody else.",
              lambda: scene(land(), put(coach, 560, 500, 1.3), put(person, 170, 560, 1.35, **CUTTER, arms=("down", "out"), mth="open"), put(person, 320, 565, 1.2, **WOMAN, arms=("up", "down"), mth="open"), wheat(590))),
             ("The Ogre", "In fact, all the land belonged to a terrible ogre who lived in a great castle. The cat had learned that this ogre could change himself into any animal, and this gave him an idea.",
              lambda: scene(land(), put(castle, 520, 470, 1.6, c=LIGHT, t="8"), put(puss, 160, 565, 1.2, arms=("down", "up")))),
             ("Is It True?", "“I have heard that you can turn into a lion,” said the cat politely, “but I find it hard to believe.” “Do you?” laughed the ogre. “Then watch me!”",
              lambda: hall(put(person, 540, 640, 2.4, **OGRE, arms=("up", "down"), mth="open"), put(puss, 190, 560, 1.2, arms=("down", "out"), mth="open"))),
             ("A Lion!", "In a moment, an enormous lion was standing in front of him and roaring. The cat was so frightened that he jumped onto the top of a cupboard, which was not easy in boots.",
              lambda: hall(put(lion, 480, 560, 2.3), ink(rc(90, 300, 170, 260, LIGHT, 4) + rc(104, 316, 66, 228, WHITE) + rc(180, 316, 66, 228, WHITE)), put(puss, 175, 296, .95, arms=("up", "up"), eye="wide", mth="o"))),
             ("Something Tiny", "“That was amazing!” said the cat when the ogre had changed back. “But a big ogre like you could never become something tiny, such as a mouse. That must be impossible.”",
              lambda: hall(put(person, 560, 640, 2.4, **OGRE, arms=("down", "down")), put(puss, 220, 560, 1.3, arms=("up", "out"), mth="open"))),
             ("The End of the Ogre", "“Impossible?” shouted the ogre, and he turned into a little mouse that ran across the floor. The cat had been waiting for this. He jumped, and that was the end of the ogre.",
              lambda: hall(put(mouse, 590, 560, 1.3), speed(440, 500), put(puss, 270, 470, 1.4, arms=("up", "up"), mth="open", eye="wide"))),
             ("Welcome!", "Just then, the king’s coach arrived. The cat ran out and opened the gate. “Welcome to the castle of the Marquis of Carabas!” he called. Even Tom could not believe his eyes.",
              lambda: scene(land(), put(castle, 230, 450, 1.2), put(puss, 250, 570, 1.2, arms=("up", "out"), mth="open"), put(coach, 600, 540, 1.15))),
             ("A Happy Wedding", "Tom told the princess the truth about himself, but she loved him anyway, and they were married that summer. The cat became a great lord, and after that he only chased mice for fun.",
              lambda: hall(put(heart, 400, 160, 1.4), put(person, 300, 550, 1.55, **LORD, arms=("down", "out"), mth="open"), put(person, 480, 550, 1.5, **PRINCESS, arms=("out", "down"), mth="open"), put(puss, 670, 560, 1.15, arms=("up", "up"), mth="open"), put(mouse, 120, 560, .9))),
         ]),
    dict(level=3, slug="03-the-pied-piper", title="The Pied Piper", accent="#1c1c1c",
         desc="A stranger with a magic pipe saves a town. But will the town keep its promise?",
         cover=lambda: town(put(piper, 480, 560, 1.7), rats((90, 560, 1.2), (200, 580, 1.3), (310, 560, 1.2)), note(620, 260), note(690, 330), night=True),
         pages=[
             ("Hamelin", "Long ago, the town of Hamelin stood beside a wide river in Germany. It had strong walls, busy streets, and pretty houses, and the people who lived there should have been happy.",
              lambda: scene(land(360), *[home(x, 360, s) for x, s in ((100, 1.0), (290, .9), (480, 1.1), (690, .95))], pa("M-10 460Q400 420 810 470V610H-10Z", LIGHT, BLACK, 4), waves(510, 2))),
             ("Rats Everywhere", "But Hamelin had a terrible problem: rats! There were thousands of them. They ate the cheese in the kitchens, slept in the beds, and even made their nests inside people’s hats.",
              lambda: scene(inside(), put(pane, 60, 50), counter(260, 400, 440), ink(pa("M400 396V350L520 330V396Z", LIGHT) + el(450, 372, 7, 7, WHITE)), rats((330, 396, 1.0), (600, 396, 1.1), (130, 560, 1.4), (380, 570, 1.3), (620, 575, 1.4)), rats((250, 520, 1.1), (520, 530, 1.1), flip=True))),
             ("Nothing Helped", "The people had tried everything. They had set traps and bought cats, but the rats were so big and so many that even the cats ran away from them.",
              lambda: town(put(cat, 600, 550, 1.4, eye="wide", mth="o"), put(cat, 730, 565, 1.0, eye="wide", mth="o"), speed(480, 460), rats((110, 560, 1.7), (270, 570, 1.8), (400, 545, 1.5)))),
             ("Angry People", "At last, the angry people marched to the town hall. “If you don’t get rid of these rats,” they told the mayor, “we will find a new mayor!” The mayor had no idea what to do.",
              lambda: scene(inside(), put(person, 640, 550, 1.6, **MAYOR, arms=("up", "up"), eye="wide", mth="o"), put(person, 120, 560, 1.4, **CUTTER, arms=("down", "up"), mth="open"), put(person, 270, 560, 1.35, **WOMAN, arms=("up", "down"), mth="open"), put(person, 410, 565, 1.3, **HUSBAND, arms=("down", "up"), mth="open"))),
             ("A Tall Stranger", "Just then, someone knocked at the door, and a tall stranger walked in. He wore a long coat that was half dark and half light, and he carried a silver pipe.",
              lambda: scene(inside(), ink(rc(110, 120, 230, 420, MID) + rc(128, 138, 194, 402, WHITE)), put(piper, 225, 550, 1.75, play=False), ink(pa("M290 378L370 350", "none", WHITE, 11)), put(person, 600, 550, 1.5, **MAYOR, eye="wide", mth="o"))),
             ("An Offer", "“I can lead away any creature with my music,” said the stranger. “People call me the Pied Piper. If I take away all your rats, will you give me a thousand gold coins?”",
              lambda: scene(inside(), put(pane, 325, 50), put(piper, 240, 550, 1.7, play=False, arms=("out", "up"), mth="open"), put(person, 570, 550, 1.5, **MAYOR, mth="open"), rats((420, 570, .9)))),
             ("A Promise", "“A thousand?” cried the mayor. “We would gladly pay you fifty thousand!” They shook hands, and the piper smiled, because he believed that a promise was a promise.",
              lambda: scene(inside(), put(pane, 325, 50), put(piper, 270, 550, 1.7, play=False, arms=("down", "out")), put(person, 530, 550, 1.65, **MAYOR, arms=("out", "up"), mth="open"))),
             ("The Pipe", "The piper stepped into the street, put the pipe to his lips, and began to play a strange tune. Before he had played three notes, there was a noise like distant thunder.",
              lambda: town(put(piper, 380, 560, 1.8), *[note(x, y) for x, y in ((560, 300), (640, 220), (710, 330))])),
             ("Here They Come", "Out of the houses came the rats! Big rats, small rats, gray rats, and brown rats ran after the piper. They followed him from street to street as if they were dancing.",
              lambda: town(put(piper, 610, 550, 1.6), note(730, 260), rats((60, 490, 1.0), (170, 500, 1.1), (300, 490, 1.0), (420, 510, 1.1), (80, 570, 1.5), (230, 580, 1.4), (380, 580, 1.5)))),
             ("Into the River", "The piper walked down to the river and stepped into the water, still playing. The rats jumped in after him, and the strong water carried them all away. Not a single rat was left.",
              lambda: scene(land(400), put(piper, 590, 560, 1.5), rats((90, 450, 1.0), (200, 470, 1.1)), pa("M-10 500Q200 470 400 505T810 500V610H-10Z", LIGHT, BLACK, 4), waves(545, 2), g(330, 505, 1, rats((0, 14, 1.0))), g(440, 525, 1, rats((0, 14, 1.0))), pa("M280 522q30 -12 60 0t60 0t60 0t60 0", "none", WHITE, 6), note(700, 230))),
             ("A Good Night", "The people cheered and rang the church bells. They cleaned their houses, closed the holes, and danced in the streets. That night, everyone slept well for the first time in years.",
              lambda: town(crowd(565, 1.0, 6, arms=("up", "up"), mth="open"), note(200, 200), note(400, 160), note(600, 200))),
             ("The Money", "The next morning, the piper came back to the town hall. “The rats are gone,” he said quietly. “Now, please give me my thousand gold coins.”",
              lambda: scene(inside(), put(person, 600, 530, 1.5, **MAYOR), counter(420, 440, 340), coins(500, 430, 8), put(sack, 700, 438, .8), put(piper, 220, 550, 1.7, play=False, arms=("down", "out"), mth="open"))),
             ("A Broken Promise", "The mayor looked at the money and thought how much he would like to keep it. “The rats are dead, and they cannot come back,” he laughed. “Take fifty coins and be happy.”",
              lambda: scene(inside(), put(person, 520, 550, 1.7, **MAYOR, arms=("out", "up"), mth="open"), put(sack, 680, 560, 1.3), coins(360, 385, 3), put(piper, 200, 550, 1.6, play=False, mth="sad"))),
             ("A Warning", "The piper’s face became serious. “You gave me your word,” he said. “People who break their promises may hear me play a different tune.” “Play whatever you like!” said the mayor.",
              lambda: scene(inside(), put(piper, 270, 560, 1.95, play=False, arms=("down", "up"), mth="sad"), put(person, 620, 550, 1.4, **MAYOR, arms=("up", "out"), mth="open"))),
             ("A New Tune", "So the piper went out into the street again and lifted his pipe. This time the tune was sweet and gentle, like a summer morning, and it made you think of games and laughter.",
              lambda: town(put(piper, 300, 560, 1.75), sunny(400, 100), put(heart, 560, 250, .6), note(480, 320), note(640, 320), put(heart, 710, 230, .6))),
             ("The Children", "Doors opened everywhere, and children came running out. Laughing and dancing, they followed the piper down the street. Their parents could not move or speak. They could only watch.",
              lambda: town(put(piper, 660, 555, 1.5), *[put(person, x, y, .95, **k, arms=("up", "up"), mth="open") for x, y, k in ((80, 550, JACK), (200, 570, GOLDI), (320, 550, HANSEL), (440, 570, GRETEL))])),
             ("The Mountain", "The piper led the children away from the river and toward a high mountain. When they reached it, a great door opened in the rock, and they all walked inside.",
              lambda: scene(land(460), mountain(True), put(piper, 440, 560, 1.15), *[put(person, x, y, .75, **k, arms=("up", "up"), mth="open") for x, y, k in ((60, 570, JACK), (160, 580, GOLDI), (255, 570, HANSEL), (345, 582, GRETEL))])),
             ("One Boy", "Only one boy was left behind, because he had hurt his leg and could not walk fast. “The music told us about a land full of flowers and toys,” he said sadly. “I arrived too late.”",
              lambda: scene(land(460), mountain(), ink(ln(318, 400, 330, 570, MID, 10) + ln(304, 402, 336, 398, MID, 10)), put(person, 220, 565, 1.4, **JACK, arms=("down", "out"), mth="sad"))),
             ("We Were Wrong", "The whole town cried. The mayor finally understood what he had done. He climbed the mountain with a cart full of gold and called, “Piper, we were wrong! We will keep our promise!”",
              lambda: scene(land(460), mountain(), put(person, 180, 560, 1.35, **MAYOR, arms=("up", "up"), mth="open"), coins(345, 476, 7), ink(rc(330, 490, 170, 50, MID, 4) + ln(330, 510, 270, 480, DARK, 8)), ink(el(380, 556, 24, 24, WHITE) + el(460, 556, 24, 24, WHITE)))),
             ("Home Again", "For a long time, nothing happened. Then they heard soft music, and the door in the mountain opened. The children ran into their parents’ arms, and the people of Hamelin never broke a promise again.",
              lambda: scene(land(460), mountain(True), put(piper, 590, 478, .7), put(person, 90, 560, 1.25, **HUSBAND, arms=("down", "out"), mth="open"), put(person, 210, 565, .85, **JACK, arms=("up", "up"), mth="open"), put(person, 340, 565, .85, **GOLDI, arms=("up", "up"), mth="open"), put(person, 460, 560, 1.25, **WOMAN, arms=("out", "down"), mth="open"), put(heart, 270, 250, 1.1))),
         ]),
    dict(level=3, slug="04-rapunzel", title="Rapunzel", accent="#1c1c1c",
         desc="A girl with very long hair lives in a tower without a door.",
         cover=lambda: scene(woods(), keep(430, 560, person(0, 0, 1, **RAPUNZEL, arms=("down", "up"), mth="open"), 215), put(person, 210, 570, 1.0, **PRINCE, arms=("down", "up"))),
         pages=[
             ("The High Wall", "A man and his wife lived in a small house next to a garden with a high wall. The garden belonged to a witch, and nobody dared to go in. More than anything, the couple wished for a child.",
              lambda: scene(land(), home(150, 440, 1.15), ink(rc(400, 320, 420, 200, LIGHT) + rc(390, 300, 430, 26, MID)), strokes(*[(410 + a * 70 + b % 2 * 35, 360 + b * 40, 450 + a * 70 + b % 2 * 35, 360 + b * 40) for a in range(6) for b in range(4)], c=MID), put(tree, 600, 300, .9), put(person, 200, 565, 1.2, **HUSBAND), put(person, 320, 565, 1.15, **WOMAN))),
             ("Green Leaves", "One day, the wife looked out of the window and saw some fresh green plants called rapunzel. She wanted to eat them so badly that she became pale and weak.",
              lambda: scene(inside(), ink(window(380, 60, 330, 300, WHITE, "".join(g(x, 350, 1.3, sprout(0, 0)) for x in (430, 520, 620)))), put(person, 210, 550, 1.6, **WOMAN, arms=("down", "up"), mth="sad"))),
             ("Over the Wall", "“If she doesn’t get some, she may die,” thought her husband. When it was dark, he climbed over the wall and picked a handful of leaves. His wife ate them at once and wanted more.",
              lambda: scene(dark(), put(moon, 660, 100, 44), put(person, 300, 380, 1.25, **HUSBAND, arms=("out", "out"), eye="wide"), ink(rc(180, 330, 250, 220, LIGHT) + rc(170, 310, 270, 26, MID)), *[put(sprout, x, 560, 1.4) for x in (520, 620, 720)])),
             ("Caught!", "The next night, he climbed over the wall again, but this time the witch was waiting for him. “How dare you steal from my garden!” she shouted, and her eyes shone in the dark.",
              lambda: scene(dark(), put(pointed, 560, 555, 1.65, **WITCH, arms=("up", "up"), mth="open"), put(person, 200, 555, 1.35, **HUSBAND, arms=("up", "up"), eye="wide", mth="o"), *[put(sprout, x, 580, 1.1) for x in (330, 400)])),
             ("A Terrible Bargain", "When the man explained why he had done it, the witch became quieter. “You may take as much as you want,” she said, “but when you have a child, you must give it to me.” He was so afraid that he agreed.",
              lambda: scene(dark(), put(moon, 110, 100, 40), put(pointed, 530, 555, 1.65, **WITCH, arms=("out", "down")), put(person, 220, 555, 1.4, **HUSBAND, mth="sad"), put(sprout, 365, 420, 1.0))),
             ("The Baby", "Soon afterward, a baby girl was born. The witch appeared on the same day, gave the child the name Rapunzel, and carried her away, although her parents cried and begged.",
              lambda: scene(inside(), put(pointed, 590, 550, 1.6, **WITCH, arms=("down", "down")), ink(el(590, 430, 70, 34, WHITE) + el(540, 418, 26, 25, WHITE)) + g(540, 424, .5, eyes(16, 0, "shut"), mouth(12, "smile")), put(person, 150, 555, 1.4, **HUSBAND, arms=("down", "out"), mth="sad"), put(person, 310, 555, 1.35, **WOMAN, arms=("up", "up"), mth="sad", eye="shut"))),
             ("The Tower", "Rapunzel grew into a beautiful girl with long golden hair. When she was twelve, the witch locked her in a tall tower that stood in the middle of a forest. It had no door and no stairs.",
              lambda: scene(woods(), keep(410, 560, person(0, 0, 1, **RAPUNZEL, mth="sad")), put(pointed, 660, 565, .95, **WITCH))),
             ("Let Down Your Hair", "Whenever the witch wanted to visit her, she stood below the window and called, “Rapunzel, Rapunzel, let down your hair!” Then the girl dropped her long braid, and the witch climbed up.",
              lambda: scene(woods(), keep(410, 570, person(0, 0, 1, **RAPUNZEL), 215), put(pointed, 410, 560, .5, **WITCH, arms=("up", "up")))),
             ("A Song in the Forest", "Rapunzel had nobody to talk to, so she sang to the birds. A few years later, a prince who was riding through the forest heard her voice. It was so lovely that he stopped to listen.",
              lambda: scene(woods(), keep(600, 560, person(0, 0, 1, **RAPUNZEL, arms=("up", "up"), mth="open")), note(470, 250), note(400, 190), put(bird, 720, 200, .8, flip=True), put(horse, 200, 560, 1.3), put(person, 180, 480, .95, **PRINCE, sit=True, mth="o"))),
             ("Behind a Tree", "He looked for a door, but he could not find one. Still, he came back every day to listen. One evening, while he was standing behind a tree, he saw how the witch climbed the tower.",
              lambda: scene(land(), keep(580, 560, person(0, 0, 1, **RAPUNZEL), 215), put(pointed, 580, 550, .5, **WITCH, arms=("up", "up")), put(person, 300, 560, 1.25, **PRINCE, eye="wide", mth="o"), put(tree, 130, 575, 1.5))),
             ("The Prince Calls", "The next day, as soon as it began to get dark, the prince went to the tower and called, “Rapunzel, Rapunzel, let down your hair!” The braid came down, and he climbed up.",
              lambda: scene(dark(), put(moon, 130, 110, 44), keep(500, 570, person(0, 0, 1, **RAPUNZEL), 215), put(person, 500, 560, .55, **PRINCE, arms=("up", "up"), mth="open"))),
             ("A Visitor", "At first, Rapunzel was frightened, because she had never seen a young man before. But the prince spoke to her kindly and told her that her singing had touched his heart.",
              lambda: scene(inside(), ink(window(320, 60, 160, 170, "#2b2b2b")), put(person, 220, 550, 1.6, **PRINCE, arms=("down", "out"), mth="open"), put(person, 570, 550, 1.6, **RAPUNZEL, eye="wide"), put(heart, 400, 300, .8))),
             ("The Plan", "They talked until the moon rose. “I would love to leave with you,” she said, “but I have no way to get down. Bring some silk every time you come, and I will make a ladder.”",
              lambda: scene(inside(), ink(window(310, 50, 180, 190, "#2b2b2b", el(440, 110, 24, 24, WHITE))), put(person, 570, 550, 1.6, **RAPUNZEL, arms=("out", "up"), mth="open"), put(person, 210, 550, 1.6, **PRINCE), ink(ln(370, 400, 370, 570, WHITE, 8) + ln(440, 400, 440, 570, WHITE, 8) + "".join(ln(370, y, 440, y, WHITE, 7) for y in (430, 470, 510, 550))))),
             ("A Slip", "The witch noticed nothing until one day Rapunzel said without thinking, “Why are you so much heavier than the prince? He climbs up in a moment!”",
              lambda: scene(inside(), put(pane, 320, 60), put(person, 230, 550, 1.6, **RAPUNZEL, arms=("down", "up"), mth="open"), put(pointed, 570, 550, 1.6, **WITCH, eye="wide", mth="o"))),
             ("The Scissors", "“You have lied to me!” screamed the witch. She took a pair of scissors and cut off Rapunzel’s beautiful hair. Then she sent the poor girl to live alone in a distant desert.",
              lambda: scene(inside(), put(person, 240, 550, 1.6, **SHORN, arms=("up", "up"), eye="shut", mth="sad"), put(pointed, 570, 550, 1.6, **WITCH, arms=("up", "down"), mth="open"), put(scissors, 462, 300, 1.1), ink("".join(el(380 + i * 24, 560 + i % 2 * 8, 14, 12, LIGHT) for i in range(8)), 3))),
             ("The Trap", "That evening, the witch tied the braid to the window. When the prince climbed up, he did not find Rapunzel. “Your bird has flown away,” laughed the witch, “and you will never see her again!”",
              lambda: scene(inside(), ink(rc(60, 60, 260, 350, "#2b2b2b") + rc(46, 400, 290, 22, LIGHT)), g(200, 560, 1.2, ink(person(0, -50, 1, **PRINCE, eye="wide", mth="o")), ), ink(rc(46, 400, 290, 22, LIGHT)), rc(4, 424, 400, 170, PALE), strokes((0, 472, 400, 472), (0, 516, 400, 516), (0, 560, 400, 560), c=LIGHT, w=3), put(pointed, 560, 550, 1.7, **WITCH, arms=("out", "up"), mth="open"))),
             ("The Fall", "The prince jumped from the tower in despair. The bushes below saved his life, but their thorns hurt his eyes, and he could no longer see.",
              lambda: scene(dark(), keep(610, 560), put(person, 280, 560, 1.4, **PRINCE, sit=True, arms=("eyes", "eyes"), eye="none", mth="sad"), thorns())),
             ("Lost and Blind", "For two years, he wandered through the forest, eating berries and asking everyone he met about Rapunzel. Finally, he came to the desert, where he heard a voice that he knew.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), pa("M-10 440Q200 360 420 430T810 400V610H-10Z", PALE, BLACK, 4), pa("M-10 520Q240 450 480 520T810 500V610H-10Z", LIGHT, BLACK, 4), sunny(660, 110), ink(pa("M620 500V360M620 440H580V400M620 420H662V380", "none", MID, 24)), put(person, 240, 560, 1.45, **PRINCE, arms=("down", "out"), eye="shut"), ink(ln(350, 400, 372, 570, MID, 8)), note(460, 260), note(530, 220))),
             ("Two Tears", "Rapunzel ran to him and threw her arms around his neck. When two of her tears fell on his eyes, they became clear again, and he could see her as well as before.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), pa("M-10 440Q200 360 420 430T810 400V610H-10Z", PALE, BLACK, 4), put(heart, 400, 110, 1.4), put(person, 310, 550, 1.7, **PRINCE, arms=("down", "out"), eye="open"), put(person, 490, 550, 1.6, **SHORN, arms=("out", "down"), eye="shut"), tears(462, 310))),
             ("Home", "The prince took her to his kingdom, where everyone welcomed them with joy. They found her parents, too, and invited them to live in the castle. The witch was never seen again.",
              lambda: scene(land(), put(castle, 400, 440, 1.15), put(person, 310, 565, 1.35, **PRINCE, arms=("down", "up"), mth="open"), put(person, 470, 565, 1.3, **SHORN, crown=True, arms=("up", "down"), mth="open"), put(person, 120, 565, 1.2, **HUSBAND, arms=("down", "up"), mth="open"), put(person, 660, 565, 1.2, **WOMAN, arms=("up", "down"), mth="open"))),
         ]),
    dict(level=3, slug="05-snow-white", title="Snow White", accent="#1c1c1c",
         desc="A princess runs away from a jealous queen and finds seven small friends.",
         cover=lambda: scene(woods(), put(person, 400, 545, 1.7, **SNOW, arms=("up", "out"), mth="open"), dwarfs(110, 575, .62, 2, 110), dwarfs(570, 575, .62, 2, 110)),
         pages=[
             ("A Wish", "One winter day, a queen sat sewing by a window with a black frame. “I wish I had a child,” she thought, “with skin as white as snow, lips as red as roses, and hair as black as this wood.”",
              lambda: scene(inside(), ink(rc(396, 46, 308, 308, BLACK) + rc(416, 66, 268, 268, LIGHT)), "".join(el(430 + i * 67 % 240, 84 + i * 53 % 236, 5, 5, WHITE) for i in range(20)), ink(rc(543, 66, 14, 268, BLACK) + rc(416, 193, 268, 14, BLACK), 0), put(person, 220, 550, 1.65, **PRINCESS, arms=("down", "up")))),
             ("Snow White", "Her wish came true, and she called her daughter Snow White. But the good queen died while the girl was still very young, and after a year the king married again.",
              lambda: hall(put(person, 220, 550, 1.6, **KING), put(person, 400, 555, 1.0, **SNOW), put(person, 590, 550, 1.55, **QUEEN))),
             ("The Magic Mirror", "The new queen was beautiful, but she was proud and cold. She owned a magic mirror, and every morning she asked, “Mirror, mirror, on the wall, who is the fairest one of all?”",
              lambda: hall(put(mirror, 560, 560, 1.4), put(person, 250, 550, 1.7, **QUEEN, arms=("down", "out"), mth="open"))),
             ("The Answer", "“You, my queen, are the fairest of all,” the mirror always replied. This made her happy, because she knew that the mirror could not tell a lie.",
              lambda: hall(put(mirror, 540, 570, 1.6), g(540, 265, 2.0, eyes(16, 0, "open"), mouth(18, "smile")), put(person, 220, 550, 1.7, **QUEEN, arms=("up", "down")))),
             ("A Different Answer", "But Snow White grew more beautiful every year. One morning, the mirror gave a different answer: “You are fair, my queen, it is true, but Snow White is fairer now than you.”",
              lambda: hall(put(mirror, 540, 570, 1.6), g(540, 390, 1.0, ink(person(0, 0, 1, **SNOW))), put(person, 220, 550, 1.7, **QUEEN, arms=("up", "up"), eye="wide", mth="o"))),
             ("The Hunter", "The queen turned green with jealousy. She called a hunter and said, “Take the girl deep into the forest and leave her there. I never want to see her face again.”",
              lambda: hall(put(person, 260, 550, 1.7, **QUEEN, arms=("down", "out"), mth="open"), put(person, 570, 550, 1.55, **CUTTER, mth="sad"))),
             ("Run Away!", "The hunter had a kind heart. “Run away, dear child,” he told her, “and don’t come back, because the queen wants to hurt you.” Then he went home with tears in his eyes.",
              lambda: scene(woods(), put(person, 240, 555, 1.6, **CUTTER, arms=("down", "out"), mth="open"), put(person, 560, 555, 1.35, **SNOW, eye="wide", mth="o"))),
             ("In the Dark Forest", "Snow White ran between the dark trees until her legs could carry her no farther. The animals watched her with shining eyes, but none of them did her any harm.",
              lambda: scene(woods(True), put(person, 400, 555, 1.5, **SNOW, arms=("up", "up"), eye="wide", mth="o"), put(owl, 170, 560, .9), put(rabbit, 620, 565, 1.0, eye="open"), put(mouse, 260, 575, .8))),
             ("A Little House", "In the evening, she discovered a little house. Everything inside it was small: there were seven little plates on the table, and seven little beds stood against the wall.",
              lambda: scene(inside(), put(person, 120, 555, 1.5, **SNOW, arms=("up", "down"), mth="o"), *[put(bed, 330 + i * 190, 400, .42, blanket=(MID, LIGHT, DARK)[i]) for i in range(3)], counter(240, 450, 520), *[ink(el(285 + i * 72, 444, 28, 9, WHITE) + el(285 + i * 72, 440, 10, 6, MID), 3) for i in range(7)])),
             ("So Tired", "She was so hungry that she ate a little from every plate, because she did not want to take everything from one person. Then she lay down on one of the beds and fell asleep.",
              lambda: scene(inside(), put(pane, 560, 60), in_bed(400, 550, 1.4, person(0, 0, 1, **SNOW, eye="shut")), g(310, 240, 1, zzz(0, 0, DARK)))),
             ("Someone Is Here!", "When it was completely dark, the owners came home. They were seven dwarfs who dug for gold in the mountains. “Someone has been here!” they said, and they lifted up their lamps.",
              lambda: scene(inside(), ink(rc(300, 60, 200, 260, "#2b2b2b")), dwarfs(90, 560, .78, 7, 103, eye="wide", mth="o", arms=("down", "up")))),
             ("Be Careful", "In the morning, Snow White told them her story. “You can stay with us as long as you like,” said the oldest dwarf. “But be careful! Don’t open the door to anyone while we are out.”",
              lambda: scene(inside(), put(person, 200, 550, 1.55, **SNOW), put(dwarf, 420, 555, 1.05, i=1, arms=("up", "down"), mth="open"), dwarfs(560, 560, .78, 3, 90))),
             ("The Mirror Again", "Far away, the queen stood in front of her mirror again. “Snow White is still alive,” it said. “She lives with the seven dwarfs, and she is a thousand times fairer than you.”",
              lambda: hall(put(mirror, 540, 570, 1.6), g(540, 265, 2.0, eyes(16, 0, "open"), mouth(18, "o")), put(person, 220, 550, 1.7, **QUEEN, arms=("up", "up"), mth="open", eye="wide"))),
             ("The Apple", "The queen shook with anger. She painted her face, put on old clothes, and made an apple that was white on one side and red on the other. Only the red side was poisoned.",
              lambda: scene(inside(), ink(window(60, 60, 150, 140, "#2b2b2b")), put(person, 240, 550, 1.65, **HAG, arms=("down", "up")), counter(400, 450, 340), put(apple, 570, 420, 1.7, half=True), strokes((500, 340, 480, 315), (570, 330, 570, 295), (640, 340, 660, 315), w=6))),
             ("At the Window", "“Apples! Sweet apples!” she called at the dwarfs’ door. “I’m not allowed to let anybody in,” answered Snow White through the window. “That’s all right,” said the old woman. “I’ll give you one.”",
              lambda: scene(land(), home(560, 530, 2.1), ink(rc(400, 310, 110, 100, WHITE, 4)), g(455, 478, .72, ink(person(0, 0, 1, **SNOW))), ink(rc(394, 406, 122, 14, WHITE) + rc(404, 420, 102, 100, WHITE)), put(person, 200, 560, 1.45, **HAG, arms=("down", "out"), mth="open"), put(apple, 322, 410, .7, half=True), put(basket, 110, 560, .8))),
             ("One Bite", "“Are you afraid of poison? Look, we will share it,” said the queen, and she ate the white half herself. So Snow White took the red half, but after one bite she fell to the floor.",
              lambda: scene(inside(), ink(rc(60, 70, 220, 450, LIGHT)), put(person, 170, 520, 1.35, **HAG, arms=("up", "up"), mth="open"), g(400, 500, 1.1, ink(person(0, 0, 1, **SNOW, eye="shut")), rot=90), put(apple, 360, 575, .6))),
             ("The Glass Bed", "The dwarfs tried everything to wake her, but she did not move. She still looked so alive that they could not bury her. They made a bed of glass for her and watched over her day and night.",
              lambda: scene(woods(), glass_bed(400, 440, lying(260, -42, .85, **SNOW, eye="shut")), dwarfs(80, 575, .62, 7, 106, mth="sad"))),
             ("The Prince", "One day, a prince was riding through the forest and saw her lying there. He had never seen anyone so lovely. “Please let me take her to my castle,” he begged. “I will take care of her forever.”",
              lambda: scene(woods(), glass_bed(530, 500, lying(260, -42, .85, **SNOW, eye="shut")), put(person, 190, 560, 1.5, **PRINCE, arms=("down", "out"), mth="open"), put(dwarf, 660, 590, .65, i=0), put(dwarf, 440, 590, .65, i=1))),
             ("She Opens Her Eyes", "The dwarfs felt sorry for him and agreed. While his servants were carrying the glass bed, one of them fell over a root. The piece of apple jumped out of her throat, and she opened her eyes!",
              lambda: scene(woods(), put(person, 420, 540, 1.6, **SNOW, sit=True, arms=("up", "up"), eye="wide", mth="o"), put(apple, 560, 300, .5), strokes((540, 250, 530, 220), (580, 255, 600, 230), w=6), put(person, 170, 555, 1.4, **PRINCE, arms=("up", "up"), mth="open"), dwarfs(600, 570, .65, 2, 100, arms=("up", "up"), mth="open"))),
             ("The Wedding", "“Where am I?” she asked. “You are safe with me,” said the prince. All seven dwarfs danced at their wedding. When the queen heard the news, she broke her mirror and ran away forever.",
              lambda: hall(put(heart, 400, 150, 1.3), put(person, 320, 500, 1.4, **PRINCE, arms=("down", "out"), mth="open"), put(person, 480, 500, 1.4, **SNOW, crown=True, arms=("out", "down"), mth="open"), dwarfs(80, 575, .58, 7, 106, arms=("up", "up"), mth="open"))),
         ]),
]
