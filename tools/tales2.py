"""Level 2: five classic tales in longer sentences and the past tense, 15 pages each, with ink pictures."""
from tales import *


# ---------------------------------------------------------------- places and things
def woods(night=False, *p):
    back = dark() if night else land()
    return back + "".join(put(tree, x, y, s) for x, y, s in ((60, 440, 1.1), (220, 425, .8), (610, 425, .85), (745, 440, 1.15)))


def winter():
    s = rc(0, 0, 800, 600, LIGHT) + pa("M-10 450Q300 410 810 452V610H-10Z", WHITE, BLACK, 4)
    return s + "".join(el((i * 173 + 40) % 800, (i * 97 + 25) % 420, 5 + i % 3 * 2, 5 + i % 3 * 2, WHITE) for i in range(34))


def lake(y=430):
    return land(y - 40) + pa(f"M-10 {y+10}Q400 {y-30} 810 {y+10}V610H-10Z", LIGHT, BLACK, 4) + waves(y + 60, 3)


def sunny(x, y):
    rays = [(math.cos(i * math.pi / 5), math.sin(i * math.pi / 5)) for i in range(10)]
    return ink(el(x, y, 42, 42, WHITE)) + strokes(*[(x + a * 58, y + b * 58, x + a * 80, y + b * 80) for a, b in rays], w=6)


def counter(x, y, w, h=170):
    return ink(rc(x, y, w, 26, LIGHT, 6) + rc(x + 20, y + 26, 24, h, MID) + rc(x + w - 44, y + 26, 24, h, MID))


def basket(x, y, s=1):
    return g(x, y, s, pa("M-40 -46Q0 -120 40 -46", "none", MID, 8), pa("M-48 -48H48L38 0H-38Z", MID), rc(-52, -56, 104, 14, LIGHT, 6), *[pa(f"M{a} -38L{a*.8} -4", "none", DARK, 3) for a in (-30, -10, 10, 30)])


def axe(x, y, s=1):
    return g(x, y, s, ln(0, 48, 68, 0, MID, 9), pa("M52 -20L90 -26L98 28L72 18Z", WHITE))


def flowers(x, y):
    return "".join(put(daisy, x + a, y + b, s) for a, b, s in ((0, 0, 1.3), (45, 12, 1.1), (90, -2, 1.3), (135, 12, 1.1)))


def bread(x, y, s=1):
    return g(x, y, s, pa("M-50 0Q-64 -38 -20 -40H24Q64 -38 50 0Z", LIGHT), *[ln(a, -32, a + 10, -14, DARK, 4) for a in (-26, -4, 18)])


def fence(x, y, n=5):
    return ink("".join(rc(x + i * 46, y - 90, 24, 90, WHITE, 4) for i in range(n)) + rc(x - 14, y - 70, n * 46, 14, LIGHT) + rc(x - 14, y - 34, n * 46, 14, LIGHT))


def cage(x, y, w, h):
    return ink(rc(x, y, w, 16, DARK, 4) + rc(x, y + h, w, 18, DARK, 4) + "".join(rc(x + i * w / 7, y + 14, 8, h - 12, MID) for i in range(1, 7)) + rc(x, y, 10, h, DARK) + rc(x + w - 10, y, 10, h, DARK), 2)


def sweet_house(x, y, s=1):
    cream = "".join(el(-100 + i * 25, -128, 14, 16, WHITE) for i in range(9))
    sweets = "".join(el(a, b, 9, 9, c) for a, b, c in ((0, -190, WHITE), (-34, -160, LIGHT), (34, -160, LIGHT), (0, -155, WHITE), (-72, -36, MID), (-50, -24, LIGHT), (50, -24, MID), (72, -36, LIGHT)))
    canes = "".join(pa(f"M{a} 0V-96q0 -22 {b} -22t{b} 22", "none", WHITE, 12) + "".join(ln(a - 6, -8 - i * 22, a + 6, -18 - i * 22, DARK, 5) for i in range(5)) for a, b in ((-120, -14), (120, 14)))
    return home(x, y, s) + g(x, y, s, ink(cream, 3 / s), ink(sweets, 3 / s), ink(canes, 3 / s))


def curtain(x, w=170):
    folds = "".join(pa(f"M{x+w*q} 20Q{x+w*q-14} 300 {x+w*q} 540", "none", DARK, 4) for q in (.25, .5, .75))
    return ink(rc(x - 14, 8, w + 28, 16, DARK, 6) + pa(f"M{x} 20H{x+w}Q{x+w-22} 300 {x+w+8} 560H{x-8}Q{x+22} 300 {x} 20Z", LIGHT)) + folds


def leather(x, y, s=1):
    return g(x, y, s, pa("M-60 -4Q-70 -34 -34 -30Q-10 -42 14 -30Q54 -40 60 -10Q40 6 10 0Q-30 8 -60 -4Z", MID), pa("M-36 -18Q-10 -6 30 -18", "none", WHITE, 3))


def shoes(x, y, s=1, c=DARK):
    return put(shoe, x, y, s, c) + put(shoe, x + 74 * s, y, s, c)


def coins(x, y, n=5):
    return ink("".join(el(x + i * 30 - i // 4 * 105, y - i // 4 * 18, 17, 11, LIGHT) for i in range(n)), 3)


# ---------------------------------------------------------------- animals
def drake(x, y, s=1, c=WHITE, d=LIGHT):
    return duck(x, y, s).replace("#ffe07a", c).replace("#f7c948", d).replace("#f58a2c", MID)


def ugly(x, y, s=1):
    return drake(x, y, s, "#8c8c8c", DARK)


def family(x, y, s=.75, n=5, d=100):
    return "".join(put(duck, x + i * d, y + i % 2 * 12, s) for i in range(n))


def swan(x, y, s=1, fly=False):
    wing = pa("M-44 -50Q-100 -150 -40 -190Q-10 -120 34 -56Z" if fly else "M-60 -46Q-20 -76 34 -44Q0 -4 -60 -46Z", LIGHT)
    return g(x, y, s, pa("M-74 -30Q-116 -54 -108 -86Q-70 -60 -20 -66Q40 -70 62 -36Q60 6 0 8Q-60 8 -74 -30Z", WHITE), pa("M46 -32Q92 -78 62 -118Q44 -146 66 -164", "none", WHITE, 24),
             el(74, -170, 23, 18, WHITE), pa("M92 -178L120 -164L92 -160Z", DARK), el(80, -174, 4, 5, BLACK), wing)


def donkey(x, y, s=1):
    return g(x, y, s, horse(0, 0).replace(WHITE, "#b8b8b8"), pa("M82 -180Q68 -232 84 -240Q104 -228 100 -182Z", "#b8b8b8"), pa("M102 -180Q104 -232 120 -234Q132 -216 118 -176Z", "#b8b8b8"),
             el(140, -156, 14, 15, WHITE), el(144, -160, 3, 3, BLACK), el(112, -168, 6, 7, BLACK), pa("M130 -147Q138 -142 148 -148", "none", BLACK, 3))


def rooster(x, y, s=1):
    return g(x, y, s, pa("M-40 -60Q-70 -130 -112 -84", "none", DARK, 13), pa("M-40 -54Q-84 -104 -120 -50", "none", MID, 13), pa("M-40 -48Q-84 -70 -104 -22", "none", DARK, 13), hen(0, 0))


def tower(x, y, s=1, mth="open"):
    """The four musicians on top of each other."""
    return g(x, y, s, put(donkey, 0, 0, 1.35), put(dog, -30, -160, .95, mth=mth), put(cat, -22, -282, .72, mth=mth), put(rooster, -26, -394, .7))


# ---------------------------------------------------------------- people
def pointed(x, y, s=1, cap=BLACK, **k):
    return g(x, y, s, person(0, 0, 1, **k), pa("M-44 -190Q-10 -230 14 -290Q34 -236 44 -190Z", cap), el(0, -192, 60, 10, cap) if cap == BLACK else el(14, -288, 10, 10, WHITE) + rc(-48, -200, 96, 16, WHITE, 8))


def robber(x, y, s=1, eye="wide", mth="open", **k):
    mask = pa("M-42 -174H42V-148Q20 -142 0 -152Q-20 -142 -42 -148Z", BLACK)
    return g(x, y, s, person(0, 0, 1, **dict(hair=BLACK, shirt=LIGHT, hat=BLACK, mth=mth) | k), *[ln(-26, b, 26, b, DARK, 7) for b in (-96, -78, -60)], mask,
             *[el(q * 17, -161, 10, 9, WHITE) + el(q * 17, -161, 4, 5, BLACK) for q in (-1, 1)])


def in_bed(x, y, s, who):
    """A bed with somebody in it; `who` stands at 0,0 behind the blanket."""
    return (put(bed, x, y, s, over=False) + g(x - 120 * s, y - 32 * s, s * .75, ink(who, 5 / s))
            + g(x, y, s, ink(pa("M-186 -50V-78Q-150 -98 -60 -100Q60 -134 150 -124Q188 -120 188 -90V-36H-186Z", MID) + rc(-195, -42, 390, 16, LIGHT, 6)
                                + rc(-210, -60, 26, 60, DARK, 6) + rc(184, -100, 26, 100, DARK, 8), 4 / s)))


def wolf_granny(mth="smile"):
    night_cap = pa("M-46 -192Q-50 -262 8 -262Q56 -250 40 -206Q0 -220 -46 -192Z", WHITE) + pa("M-46 -192Q0 -220 40 -206", "none", MID, 9)
    ears = pa("M-34 -206L-44 -290L-4 -232Z", DARK) + pa("M2 -230L26 -296L40 -216Z", DARK) + pa("M10 -236L25 -274L33 -228Z", PALE)
    return canine(0, 0, 1, **WOLF, mth=mth) + night_cap + ears + pa("M8 -186a15 15 0 1 0 30 0a15 15 0 1 0 -30 0Z", "none", BLACK, 4)


RED = dict(style="girl", hair=LIGHT, shirt=DARK, pants=LIGHT, hood=DARK)
CUTTER = dict(hair=DARK, shirt=LIGHT, pants=DARK, beard=DARK, hat=MID)
HANSEL = dict(hair=MID, shirt=DARK, pants=LIGHT)
GRETEL = dict(style="girl", hair=MID, shirt=LIGHT, apron=True)
FATHER = dict(hair=DARK, shirt=MID, pants=DARK, beard=DARK)
WITCH = dict(cap=BLACK, style="girl", hair=LIGHT, shirt=DARK, gown=DARK, specs=True)
MAKER = dict(hair=WHITE, shirt=MID, pants=DARK, beard=LIGHT, specs=True)
WIFE = dict(style="girl", hair=LIGHT, shirt=DARK, bun=LIGHT, apron=True)
ELF = dict(hair=MID, shirt=LIGHT, pants=LIGHT)
NEW_ELF = dict(hair=MID, shirt=DARK, pants=MID, cap=DARK)
BUYER = dict(hair=BLACK, shirt=DARK, pants=MID, hat=BLACK)


def bedroom2(who, *p):
    return scene(inside(), put(pane, 560, 60), in_bed(520, 555, 1.35, who), *p)


def workshop(*p, night=False):
    glass = ink(window(60, 60, 170, 150, "#2b2b2b" if night else LIGHT))
    return scene(inside(), glass, ink(rc(560, 130, 190, 14, MID)), shoes(590, 128, .7, MID), *p)


TALES2 = [
    dict(level=2, slug="01-little-red-riding-hood", title="Little Red Riding Hood", accent="#1c1c1c",
         desc="A girl takes a basket to her grandmother, but a wolf is waiting in the forest.",
         cover=lambda: scene(woods(), put(canine, 560, 500, 1.15, **WOLF, flip=True), put(person, 300, 560, 1.6, **RED, arms=("out", "up"), mth="open"), put(basket, 175, 460, 1.0)),
         pages=[
             ("The Red Hood", "Once there was a kind little girl. Her grandmother made her a red coat with a hood.|She wore it every day, so everyone called her Little Red Riding Hood.",
              lambda: scene(inside(), put(pane, 60, 60), put(person, 280, 550, 1.6, **RED, arms=("out", "up"), mth="open"), put(person, 560, 550, 1.6, **GRAN, arms=("up", "down")))),
             ("The Basket", "One morning, her mother gave her a basket of bread and soup.|“Grandma is sick,” she said. “Please take this to her, but do not talk to strangers.”",
              lambda: scene(inside(), put(pane, 325, 60), put(person, 220, 550, 1.7, **MOM, arms=("down", "out"), mth="open"), put(basket, 390, 470, 1.2), put(person, 560, 550, 1.35, **RED, arms=("out", "down")))),
             ("Into the Forest", "Grandma’s house was on the other side of the forest.|Little Red Riding Hood walked along the path and sang a happy song.",
              lambda: scene(woods(), pa("M330 610Q420 520 380 438H430Q520 520 520 610Z", WHITE, MID, 4), put(person, 400, 555, 1.4, **RED, arms=("out", "up"), mth="open"), put(basket, 290, 470, .9), note(540, 200), note(250, 230))),
             ("The Wolf", "Suddenly, a wolf came out from behind a tree.|“Good morning,” he said with a smile. “Where are you going with that basket?”",
              lambda: scene(land(), put(tree, 700, 500, 1.7), put(canine, 560, 555, 1.5, **WOLF, flip=True), put(person, 210, 555, 1.4, **RED, arms=("out", "down"), eye="wide", mth="o"), put(basket, 100, 470, .9))),
             ("A Bad Idea", "“I am going to see my grandmother,” she answered. She forgot her mother’s words.|The wolf was hungry, and he had a bad idea.",
              lambda: scene(woods(), put(person, 610, 555, 1.4, **RED, arms=("down", "out"), mth="open"), put(basket, 720, 470, .9), put(canine, 190, 555, 1.6, **WOLF), ink(el(400, 130, 84, 54, WHITE) + el(320, 200, 12, 10, WHITE) + el(296, 222, 7, 6, WHITE)), bowl(400, 168, 1.0))),
             ("Flowers", "“Look at these beautiful flowers!” said the wolf. “Your grandmother will love them.”|The girl stopped to pick some, and the wolf ran away.",
              lambda: scene(land(), put(tree, 420, 430, .8), put(canine, 620, 500, 1.1, **WOLF), speed(400, 440), put(person, 210, 550, 1.4, **RED, sit=True, arms=("down", "out")), flowers(330, 570), flowers(30, 585), flowers(560, 580))),
             ("At the Door", "The wolf ran to Grandma’s house and knocked on the door.|“Who is it?” asked Grandma.|“It is Little Red Riding Hood,” he said in a soft voice.",
              lambda: scene(land(), put(tree, 70, 440, .9), home(570, 520, 1.85), put(canine, 330, 555, 1.45, **WOLF, mth="o"), strokes((450, 330, 475, 315), (455, 360, 485, 360), w=6))),
             ("In the Closet", "When Grandma saw the wolf, she was very frightened.|She jumped out of bed, ran into the closet, and locked the door.",
              lambda: scene(inside(), ink(rc(500, 100, 220, 440, LIGHT, 6) + rc(520, 120, 180, 400, BLACK)), put(person, 610, 515, 1.25, **GRAN, arms=("up", "up"), eye="wide", mth="o"), ink(rc(700, 112, 70, 420, MID, 4) + el(716, 330, 7, 7, WHITE)), put(canine, 190, 555, 1.5, **WOLF, mth="open"))),
             ("The Wolf in Bed", "The wolf put on Grandma’s hat and glasses. Then he got into her bed and waited.|Soon the girl arrived with her flowers.",
              lambda: bedroom2(wolf_granny(), put(person, 130, 555, 1.35, **RED, arms=("down", "up"), mth="open"), put(daisy, 215, 385, 1.4), put(daisy, 235, 375, 1.2))),
             ("Big Ears", "“Grandma, what big ears you have!” said the girl.|“I can hear you better with them,” said the wolf.",
              lambda: bedroom2(wolf_granny(), put(person, 130, 555, 1.35, **RED, arms=("up", "up"), mth="o"), strokes((300, 190, 270, 165), (335, 170, 325, 135), (375, 170, 390, 135), w=6))),
             ("Big Eyes", "“Grandma, what big eyes you have!”|“I can see you better with them,” said the wolf.|The girl came a little closer.",
              lambda: scene(inside(), g(490, 740, 2.3, ink(g(0, 0, 1, wolf_granny(), flip=True), 1.8)), put(person, 110, 555, 1.1, **RED, eye="wide", mth="o"))),
             ("Big Teeth", "“Grandma, what big teeth you have!”|“I can eat you better with them!” shouted the wolf, and he jumped out of the bed.",
              lambda: scene(inside(), put(bed, 590, 555, .95, blanket=MID), put(person, 150, 555, 1.35, **RED, arms=("up", "up"), eye="wide", mth="o"), g(480, 500, 1.5, ink(g(0, 0, 1, wolf_granny("open"), flip=True), 3)))),
             ("Help!", "“Help! Help!” cried the girl.|A woodcutter was working near the house. He heard her voice and ran to the door.",
              lambda: scene(land(), home(610, 500, 1.6), put(tree, 70, 430, .9), put(person, 280, 555, 1.55, **CUTTER, arms=("down", "out"), mth="open"), put(axe, 375, 360, 1.1), strokes((500, 190, 470, 165), (610, 115, 610, 80), (720, 190, 750, 165), w=7), speed(90, 450))),
             ("The Wolf Runs Away", "The woodcutter was big and strong, and the wolf was afraid of him.|The wolf ran into the forest, and nobody ever saw him again.",
              lambda: scene(woods(), put(person, 180, 555, 1.75, **CUTTER, arms=("down", "up"), mth="open"), put(axe, 265, 255, 1.1), put(canine, 600, 530, 1.2, **WOLF, mth="o"), speed(400, 440))),
             ("Lunch Together", "Grandma came out of the closet, and they all ate lunch together.|“I will never talk to strangers again,” said Little Red Riding Hood.",
              lambda: scene(inside(), put(pane, 325, 40), put(person, 160, 520, 1.45, **GRAN), put(person, 400, 520, 1.3, **RED, mth="open"), put(person, 640, 520, 1.5, **CUTTER), counter(50, 430, 700), bowl(160, 426, 1), put(bread, 400, 426, 1.2), bowl(640, 426, 1))),
         ]),
    dict(level=2, slug="02-the-ugly-duckling", title="The Ugly Duckling", accent="#1c1c1c",
         desc="A gray duckling looks different from his family. One day he finds out who he really is.",
         cover=lambda: scene(lake(), put(swan, 500, 500, 1.5), put(ugly, 220, 540, 1.5)),
         pages=[
             ("Six Eggs", "It was summer on the farm. A mother duck sat on her six eggs and waited.|Five eggs were small, but one egg was very big.",
              lambda: scene(land(), home(660, 440, 1.0), put(tree, 90, 440, .9), ink(el(380, 560, 210, 30, MID)), put(drake, 360, 500, 2.3), *[ink(el(x, 545, r, r * 1.25, WHITE)) for x, r in ((240, 20), (290, 20), (345, 20), (400, 20), (452, 20), (520, 34))])),
             ("Crack!", "One day, the small eggs began to crack. Five yellow ducklings came out.|“Peep, peep!” they said. “The world is so big!”",
              lambda: scene(land(), put(drake, 170, 480, 1.8), family(160, 550, .85, 5, 130), *[ink(pa(f"M{x} 575l12 -14l12 12l12 -12l12 14q-24 22 -48 0Z", WHITE)) for x in (70, 350, 610)])),
             ("The Last Egg", "At last, the big egg opened too.|The last duckling was large and gray. He did not look like his brothers and sisters.",
              lambda: scene(land(), put(ugly, 420, 510, 2.0), ink(pa("M290 530l30 -26l28 24l32 -26l32 26l30 -24l28 24q-10 62 -90 62q-80 0 -90 -60Z", WHITE)), put(duck, 130, 540, .9), put(duck, 660, 540, .9, flip=True), put(duck, 210, 575, .9))),
             ("In the Pond", "The mother duck took her family to the pond.|The gray duckling could swim very well. “He is my child too,” she said proudly.",
              lambda: scene(lake(), put(drake, 620, 490, 1.8), family(300, 510, .75, 3, 95), put(ugly, 140, 540, 1.1))),
             ("Go Away!", "But the other animals laughed at him.|“You are so ugly!” said the hen. “Go away!”|Nobody wanted to play with him.",
              lambda: scene(land(), fence(60, 450, 14), put(hen, 170, 540, 1.6), put(ugly, 420, 550, 1.2), put(cat, 620, 550, 1.2, mth="open"))),
             ("Alone", "The duckling felt sad and lonely.|One night, when everyone was sleeping, he left the farm and walked away.",
              lambda: scene(dark(), put(moon, 640, 110, 46), home(140, 440, 1.0), fence(250, 450, 4), put(ugly, 560, 540, 1.3))),
             ("The Wild Ducks", "He met some wild ducks by a lake.|“You look strange,” they said, “but you can stay here if you are quiet.”",
              lambda: scene(lake(), put(drake, 520, 500, 1.6, MID, LIGHT, flip=True), put(drake, 680, 540, 1.6, MID, LIGHT, flip=True), put(ugly, 190, 530, 1.3))),
             ("The Old Woman", "Later, he found a small house. An old woman lived there with her cat.|“Can you catch mice?” asked the cat. “No? Then you cannot stay.”",
              lambda: scene(inside(), put(pane, 60, 60), put(person, 620, 545, 1.65, **GRAN), put(cat, 430, 550, 1.35, mth="open"), put(ugly, 170, 555, 1.3))),
             ("White Birds", "Autumn came, and the leaves fell from the trees.|One evening, he saw some large white birds in the sky. They were very beautiful.",
              lambda: scene(rc(0, 0, 800, 600, LIGHT), pa("M-10 450Q300 410 810 452V610H-10Z", PALE, BLACK, 4), put(tree, 90, 450, 1.2), *[put(swan, x, y, .8, fly=True) for x, y in ((330, 250), (500, 190), (670, 260))],
                            ink("".join(el(40 + i * 97 % 260, 300 + i * 61 % 280, 10, 6, MID) for i in range(12)), 2), put(ugly, 480, 560, 1.2))),
             ("A Cold Winter", "Then winter came. It snowed every day, and the lake turned to ice.|The poor duckling was cold and hungry.",
              lambda: scene(winter(), ink(el(430, 540, 270, 44, "#e0e0e0")), strokes((250, 545, 330, 530), (560, 555, 620, 540), c=WHITE, w=5), put(ugly, 420, 535, 1.5))),
             ("A Kind Farmer", "A farmer found him in the snow and carried him home.|The duckling slept near the warm fire, and slowly he became strong again.",
              lambda: scene(inside(), ink(pa("M470 540V250Q470 200 520 200H700Q750 200 750 250V540Z", MID) + pa("M520 540V320Q520 280 610 280Q700 280 700 320V540Z", BLACK)), put(fire, 610, 535, 1.5), put(person, 170, 550, 1.6, **CUTTER), put(ugly, 370, 560, 1.2))),
             ("Spring", "At last, spring came back. The sun was warm, and flowers opened everywhere.|The duckling opened his wings. He could fly!",
              lambda: scene(land(), sunny(660, 110), put(swan, 370, 340, 1.5, fly=True), flowers(60, 560), flowers(330, 570), flowers(590, 555))),
             ("The Lake", "He flew to a quiet lake and saw the white birds again.|“They will laugh at me too,” he thought, but he swam closer.",
              lambda: scene(lake(), put(tree, 90, 400, .8), put(swan, 480, 470, 1.0, flip=True), put(swan, 670, 490, 1.0, flip=True), put(swan, 190, 560, 1.0))),
             ("A New Face", "Then he looked down at the water. He could not believe his eyes!|He was not an ugly gray duckling. He was a beautiful white swan.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), pa("M0 330Q200 270 430 330T800 310V600H0Z", LIGHT, BLACK, 4), put(swan, 380, 370, 1.7), g(380, 385, 1.7, f'<g transform="scale(1 -.8)" opacity="0.35">{ink(swan(0, 0), 2)}</g>'), waves(540, 1))),
             ("A Happy Swan", "“Welcome, brother!” said the other swans.|Children ran to the lake. “Look at the new one!” they shouted.|He was never lonely again.",
              lambda: scene(lake(400), put(person, 620, 400, .9, **JACK, arms=("up", "up"), mth="open"), put(person, 720, 400, .9, **GOLDI, arms=("up", "up"), mth="open"), put(swan, 170, 480, 1.1), put(swan, 390, 550, 1.4), put(swan, 640, 530, 1.1, flip=True))),
         ]),
    dict(level=2, slug="03-hansel-and-gretel", title="Hansel and Gretel", accent="#1c1c1c",
         desc="Two children get lost in the forest and find a house made of cake.",
         cover=lambda: scene(woods(), sweet_house(420, 480, 1.35), put(person, 230, 565, 1.2, **HANSEL, arms=("up", "down"), mth="open"), put(person, 600, 565, 1.2, **GRETEL, arms=("down", "up"), mth="open")),
         pages=[
             ("A Poor Family", "Hansel and Gretel lived near a big forest with their father.|He cut wood every day, but they were very poor and often hungry.",
              lambda: scene(woods(), home(400, 440, 1.0), put(person, 200, 555, 1.6, **FATHER, arms=("down", "out"), mth="sad"), put(axe, 300, 360, 1), put(person, 480, 555, 1.2, **HANSEL), put(person, 640, 555, 1.2, **GRETEL))),
             ("Into the Forest", "One day, the children went into the forest to look for berries.|“We must not get lost,” said Gretel.|“I have a plan,” said Hansel.",
              lambda: scene(woods(), put(bush, 400, 450, 1.3), ink("".join(el(350 + i * 19, 400 + i % 3 * 18, 6, 6, BLACK) for i in range(7)), 1), put(person, 240, 555, 1.4, **HANSEL, arms=("down", "up"), mth="open"), put(person, 560, 555, 1.4, **GRETEL, arms=("out", "down")), put(basket, 440, 480, .8))),
             ("Pieces of Bread", "Hansel had some old bread in his pocket.|He dropped small pieces on the path. “We can follow them home,” he said.",
              lambda: scene(woods(), pa("M-10 560Q300 470 810 520V600H-10Z", WHITE, MID, 4), put(person, 500, 550, 1.4, **HANSEL, arms=("out", "down")), put(person, 670, 550, 1.35, **GRETEL), put(bread, 390, 410, .55), *[ink(el(x, y, 8, 6, MID), 2) for x, y in ((390, 530), (320, 538), (250, 548), (180, 556), (110, 568), (388, 470))])),
             ("Hungry Birds", "But the birds in the forest were hungry too.|They ate all the bread. When the children turned around, the path was empty.",
              lambda: scene(woods(), pa("M-10 560Q300 470 810 520V600H-10Z", WHITE, MID, 4), *[put(bird, x, y, 1.1, flip=f) for x, y, f in ((90, 560, False), (220, 545, True), (340, 550, False))], *[ink(el(x, y, 8, 6, MID), 2) for x, y in ((150, 552), (285, 540))],
                            put(person, 530, 545, 1.35, **HANSEL, arms=("up", "up"), eye="wide", mth="o"), put(person, 690, 545, 1.3, **GRETEL, eye="wide", mth="o"))),
             ("Lost", "It became dark, and the children were lost.|“Don’t worry,” said Hansel, and he held his sister’s hand. They slept under a tree.",
              lambda: scene(dark(), put(moon, 130, 110, 44), put(tree, 420, 480, 1.9), put(person, 330, 560, 1.2, **HANSEL, sit=True, eye="shut"), put(person, 490, 560, 1.2, **GRETEL, sit=True, eye="shut"), put(owl, 690, 440, .8))),
             ("A Strange House", "The next morning, they found a strange little house.|The walls were made of cake, and the roof was made of chocolate!",
              lambda: scene(woods(), sweet_house(470, 520, 1.6), put(person, 110, 560, 1.15, **HANSEL, arms=("up", "up"), eye="wide", mth="open"), put(person, 220, 565, 1.1, **GRETEL, arms=("down", "up"), eye="wide", mth="open"))),
             ("So Sweet!", "The children were so hungry that they began to eat the house.|“Who is eating my house?” asked a voice.",
              lambda: scene(land(), sweet_house(400, 510, 1.9), put(person, 110, 560, 1.4, **HANSEL, arms=("down", "front"), mth="open"), put(person, 690, 560, 1.4, **GRETEL, arms=("front", "down"), mth="open"), ink(el(118, 436, 17, 17, LIGHT) + el(682, 436, 17, 17, LIGHT)))),
             ("The Old Woman", "An old woman came out of the door.|“Come in, dear children,” she said. “I have soup and two warm beds.”",
              lambda: scene(land(), sweet_house(590, 480, 1.5), put(person, 480, 555, 1.5, **GRAN, arms=("up", "down"), mth="open"), put(person, 130, 560, 1.2, **HANSEL), put(person, 260, 560, 1.15, **GRETEL))),
             ("The Witch", "But the old woman was really a bad witch.|In the morning, she put Hansel in a cage and locked it.",
              lambda: scene(inside(), put(person, 190, 535, 1.25, **HANSEL, arms=("down", "down"), eye="wide", mth="sad"), cage(80, 190, 220, 350), put(pointed, 550, 550, 1.5, **WITCH, arms=("up", "up"), mth="open"))),
             ("Work, Work, Work", "Gretel had to clean the floor and cook a lot of food.|“Your brother is too thin,” said the witch. “I will eat him when he is fat!”",
              lambda: scene(inside(), put(oven, 110, 450, .85), put(person, 250, 550, 1.4, **GRETEL, arms=("down", "out"), mth="sad"), ink(ln(355, 340, 385, 540, MID, 10) + pa("M362 518L408 512L430 562H350Z", LIGHT)), put(pointed, 600, 550, 1.5, **WITCH, arms=("out", "down"), mth="open"))),
             ("The Bone", "Every day, the witch wanted to touch Hansel’s finger, but she could not see well.|Clever Hansel gave her a thin bone instead.",
              lambda: scene(inside(), put(person, 190, 535, 1.25, **HANSEL, arms=("down", "out")), cage(80, 190, 200, 350), ink(ln(292, 408, 384, 400, WHITE, 9) + "".join(el(x, y, 8, 8, WHITE) for x, y in ((290, 400), (292, 416), (386, 392), (388, 408)))), put(pointed, 560, 550, 1.5, **WITCH, arms=("out", "down")))),
             ("Gretel’s Plan", "One day, the witch opened the cage. “Is he fat now?” she asked.|“It is too dark,” said Gretel. “Please go inside and look.”",
              lambda: scene(inside(), put(person, 170, 535, 1.2, **HANSEL), cage(70, 190, 200, 350), ink(pa("M276 196L350 230V580L276 546Z", LIGHT)), put(pointed, 460, 550, 1.4, **WITCH, arms=("out", "down"), mth="o"), put(person, 680, 555, 1.25, **GRETEL, arms=("up", "down"), mth="open"))),
             ("Click!", "The witch went into the cage. Hansel jumped out, and Gretel shut the door and turned the key.|“Let me out!” shouted the witch.",
              lambda: scene(inside(), put(pointed, 210, 535, 1.15, **WITCH, arms=("up", "up"), eye="wide", mth="open"), cage(80, 170, 260, 370), ink(el(340, 370, 18, 22, LIGHT) + el(340, 370, 4, 7, BLACK)), put(person, 490, 555, 1.35, **GRETEL, arms=("out", "up"), mth="open"), put(person, 670, 555, 1.35, **HANSEL, arms=("up", "up"), mth="open"))),
             ("A Box of Gold", "In the kitchen, the children found a box full of gold.|They put it in their pockets and ran out of the house.",
              lambda: scene(inside(), put(person, 180, 550, 1.45, **HANSEL, arms=("down", "up"), mth="open", eye="wide"), put(person, 630, 550, 1.45, **GRETEL, arms=("up", "down"), mth="open", eye="wide"), coins(350, 470, 8), put(box, 400, 550, 1.1), strokes((330, 420, 305, 395), (400, 405, 400, 370), (470, 420, 495, 395), w=6))),
             ("Home Again", "They walked all day and finally saw their home.|Their father hugged them and cried with joy. They were never hungry again.",
              lambda: scene(land(), home(650, 440, 1.2), put(tree, 70, 440, .9), put(heart, 370, 110, 1.3), put(person, 370, 550, 1.6, **FATHER, arms=("out", "out"), mth="open", eye="shut"), put(person, 210, 560, 1.15, **HANSEL, arms=("down", "up"), mth="open"), put(person, 530, 560, 1.15, **GRETEL, arms=("up", "down"), mth="open"))),
         ]),
    dict(level=2, slug="04-the-bremen-town-musicians", title="The Bremen Town Musicians", accent="#1c1c1c",
         desc="Four old animals leave home to make music, and they meet some robbers on the way.",
         cover=lambda: scene(dark(), put(moon, 620, 110, 48), home(660, 450, 1.0), tower(370, 575, 1.0)),
         pages=[
             ("The Old Donkey", "Once there was an old donkey. He worked hard for many years, but now he was weak.|“I don’t need you,” said his owner.",
              lambda: scene(land(), home(130, 440, 1.0), put(person, 230, 555, 1.55, **CUTTER, arms=("down", "out"), mth="sad"), put(donkey, 540, 555, 1.5))),
             ("A Big Dream", "The donkey was sad, but then he had an idea.|“I have a good voice,” he said. “I will go to Bremen and become a musician!”",
              lambda: scene(land(), put(tree, 700, 440, .9), put(donkey, 300, 555, 1.7), note(560, 180), note(630, 250), note(690, 150))),
             ("The Tired Dog", "On the road, he met a tired old dog.|“I am too slow to run now,” said the dog.|“Come with me,” said the donkey. “We can make music.”",
              lambda: scene(land(), put(tree, 420, 430, .8), put(donkey, 200, 555, 1.4), put(dog, 590, 550, 1.5, mth="sad", flip=True))),
             ("The Sad Cat", "Next, they met a cat with a sad face.|“My teeth are old, and I cannot catch mice,” she said.|“Then sing with us!” said the dog.",
              lambda: scene(land(), put(donkey, 150, 520, 1.2), put(dog, 360, 560, 1.2, mth="open"), put(cat, 600, 555, 1.4, mth="sad"), put(mouse, 720, 575, .9))),
             ("The Loud Rooster", "Soon they heard a loud noise. A rooster was standing on a fence.|“What a strong voice!” said the cat. “You must come too.”",
              lambda: scene(land(), fence(440, 520, 8), put(rooster, 610, 424, 1.5, flip=True), strokes((440, 250, 405, 235), (440, 285, 400, 290), w=7), put(donkey, 130, 500, 1.0), put(dog, 190, 570, 1.0, mth="open"), put(cat, 360, 570, 1.0, mth="open"))),
             ("Four Friends", "The four friends walked together and sang all day.|Their song was very loud, and it was not very beautiful, but they were happy.",
              lambda: scene(land(), put(donkey, 570, 540, 1.3), put(dog, 370, 555, 1.2, mth="open"), put(cat, 240, 560, 1.1, mth="open"), put(rooster, 110, 560, 1.0), *[note(x, y) for x, y in ((120, 330), (250, 270), (410, 300), (520, 180))])),
             ("A Light", "At night, they were cold and hungry in the forest.|“I can see a light!” said the rooster from the top of a tree.",
              lambda: scene(dark(), home(680, 430, .6), put(tree, 330, 540, 1.6), put(rooster, 330, 120, .85), put(donkey, 130, 560, 1.0), put(dog, 490, 560, 1.0), put(cat, 620, 565, .9))),
             ("The Robbers", "The light came from a small house. The donkey looked through the window.|Three robbers were eating a big dinner and counting money.",
              lambda: scene(inside(), ink(rc(40, 60, 190, 190, "#2b2b2b")), g(70, 330, .95, ink(donkey(0, 0))), ink(rc(28, 236, 214, 18, WHITE, 4)), rc(4, 254, 230, 162, WHITE), strokes(*[(40 + i * 72, 258, 40 + i * 72, 414) for i in range(3)], c="#e4e4e4", w=3), rc(4, 430, 230, 60, PALE),
                            *[put(robber, x, 520, 1.25, arms=a) for x, a in ((330, ("down", "up")), (510, ("down", "down")), (690, ("up", "down")))], counter(250, 430, 530), put(bread, 400, 426, 1), coins(490, 420, 7), bowl(700, 426, .9))),
             ("The Plan", "The animals made a plan.|The dog stood on the donkey, the cat stood on the dog, and the rooster flew to the top.",
              lambda: scene(dark(), put(moon, 130, 110, 40), home(680, 470, 1.3), tower(330, 575, 1.0, "smile"))),
             ("The Concert", "“One, two, three!” Then they all sang together as loudly as they could.|“Hee-haw! Woof! Meow! Cock-a-doodle-doo!”",
              lambda: scene(land(), tower(390, 580, 1.05), *[note(x, y) for x, y in ((120, 150), (200, 300), (100, 430), (560, 130), (660, 230), (620, 360), (720, 480))])),
             ("A Monster!", "“It’s a monster!” shouted the robbers.|They were so frightened that they ran out of the house and into the forest.",
              lambda: scene(dark(), home(140, 450, 1.2), *[put(robber, x, y, 1.15, arms=("up", "up"), mth="o") for x, y in ((360, 560), (520, 540), (680, 565))], speed(220, 480))),
             ("Dinner Time", "The animals went inside and sat at the table.|They ate bread, cheese, and soup until they were full. Then they all went to sleep.",
              lambda: scene(inside(), ink(window(60, 60, 170, 150, "#2b2b2b")), put(donkey, 130, 520, 1.1), put(dog, 360, 480, 1.1, mth="open"), put(cat, 540, 500, 1.1, mth="open"), counter(230, 430, 540), bowl(330, 426, .9), put(bread, 460, 426, 1), ink(pa("M560 426V396L640 380V426Z", LIGHT) + el(600, 408, 6, 6, WHITE)), put(rooster, 710, 424, .9, flip=True))),
             ("One Robber", "Later, one robber came back. It was very dark in the house.|He saw the cat’s bright eyes and thought they were a fire.",
              lambda: scene(rc(0, 0, 800, 600, "#2b2b2b"), ink(rc(60, 130, 220, 420, LIGHT)), put(robber, 180, 550, 1.45, arms=("down", "out"), mth="o"), rc(0, 550, 800, 50, "#444444"), *[el(x, 420, 27, 21, WHITE) + el(x, 420, 7, 18, BLACK) for x in (560, 640)], pa("M520 380L528 320L566 356M680 380L672 320L634 356", "none", "#777777", 5))),
             ("Ouch!", "The cat jumped at his face, the dog bit his leg, and the donkey kicked him.|“Go away!” cried the rooster. The robber never came back.",
              lambda: scene(inside(), put(donkey, 130, 550, 1.2, flip=True), put(robber, 420, 540, 1.5, arms=("up", "up"), mth="o"), put(cat, 570, 390, .95, mth="open"), put(dog, 600, 560, 1.15, mth="open", flip=True), put(rooster, 700, 200, .9, flip=True), ink(rc(620, 204, 170, 14, MID)), star(320, 440, 22, WHITE), star(320, 440, 14, MID), strokes((260, 200, 235, 175), (310, 160, 300, 125), w=7))),
             ("A New Home", "The four friends loved the little house, so they decided to stay.|They never went to Bremen, but they made music together every day.",
              lambda: scene(land(), sunny(110, 100), home(400, 440, 1.3), put(donkey, 150, 555, 1.2), put(dog, 380, 560, 1.2, mth="open"), put(cat, 550, 560, 1.1, mth="open"), put(rooster, 690, 560, 1.1, flip=True), note(260, 270), note(590, 250), note(680, 330))),
         ]),
    dict(level=2, slug="05-the-elves-and-the-shoemaker", title="The Elves and the Shoemaker", accent="#1c1c1c",
         desc="Someone makes beautiful shoes at night. Who is helping the poor shoemaker?",
         cover=lambda: scene(inside(), put(pointed, 230, 430, 1.0, **NEW_ELF, arms=("up", "out"), mth="open"), put(pointed, 560, 430, 1.0, **NEW_ELF, arms=("out", "up"), mth="open"), counter(60, 434, 680), shoes(360, 430, 1.1)),
         pages=[
             ("A Poor Shoemaker", "Once there was a shoemaker who worked hard with his wife.|He made good shoes, but nobody bought them, and they became very poor.",
              lambda: workshop(put(person, 230, 550, 1.55, **MAKER, mth="sad"), put(person, 450, 550, 1.5, **WIFE, mth="sad"), counter(560, 440, 200), shoes(620, 436, .9))),
             ("The Last Leather", "One evening, he had leather for only one pair of shoes.|He cut it and put it on the table. “I will finish the shoes tomorrow,” he said.",
              lambda: workshop(put(person, 250, 530, 1.6, **MAKER, arms=("down", "out")), counter(330, 430, 400), put(leather, 520, 426, 1.6), night=True)),
             ("A Surprise", "In the morning, he could not believe his eyes.|A beautiful pair of shoes was standing on the table! Who made them?",
              lambda: workshop(put(person, 190, 550, 1.6, **MAKER, arms=("up", "up"), eye="wide", mth="o"), counter(340, 430, 400), shoes(480, 426, 1.4), strokes((470, 350, 450, 320), (550, 335, 550, 300), (630, 350, 650, 320), w=6))),
             ("The First Customer", "A rich man came into the shop and tried on the shoes.|“They are perfect!” he said, and he paid a lot of money for them.",
              lambda: workshop(put(person, 220, 550, 1.55, **MAKER, arms=("down", "out"), mth="open"), put(person, 560, 550, 1.6, **BUYER, arms=("out", "down"), mth="open"), coins(345, 375, 4))),
             ("More Leather", "With the money, the shoemaker bought leather for two pairs.|Again he cut it in the evening, and again he went to bed.",
              lambda: workshop(put(person, 190, 550, 1.55, **MAKER, eye="shut", arms=("down", "up"), mth="o"), counter(330, 430, 420), put(leather, 440, 426, 1.4), put(leather, 640, 426, 1.4), night=True)),
             ("Two Pairs", "The next morning, two pairs of shoes were ready.|They were better than all the other shoes in the town.",
              lambda: workshop(put(person, 110, 550, 1.4, **MAKER, arms=("down", "up"), mth="open"), put(person, 270, 550, 1.4, **WIFE, arms=("up", "down"), mth="open", eye="wide"), counter(380, 430, 390), shoes(430, 426, 1.1), shoes(610, 426, 1.1, LIGHT))),
             ("A Busy Shop", "This happened every night. Soon the shop was full of customers.|The shoemaker and his wife were not poor anymore.",
              lambda: workshop(put(person, 130, 530, 1.4, **MAKER, mth="open", arms=("up", "down")), counter(30, 440, 300), shoes(170, 436, .9), put(person, 420, 550, 1.4, **BUYER), put(person, 560, 555, 1.35, **SIS2, mth="open"), put(person, 700, 555, 1.1, **JACK, arms=("up", "down"), mth="open"))),
             ("Who Helps Us?", "“Who is helping us?” asked his wife one winter night.|“Let’s stay awake and find out,” said the shoemaker. They hid behind a curtain.",
              lambda: scene(inside(), ink(window(60, 60, 170, 150, "#2b2b2b")), counter(60, 430, 330), put(leather, 220, 426, 1.4), put(person, 500, 545, 1.4, **MAKER, eye="wide"), put(person, 670, 545, 1.35, **WIFE, eye="wide"), curtain(540, 120), curtain(700, 90))),
             ("Two Little Elves", "At midnight, two little elves came through the window.|They were as small as cats, and their clothes were old and thin.",
              lambda: scene(inside(), ink(window(230, 60, 340, 240, "#2b2b2b", star(300, 110, 8, WHITE) + star(480, 130, 8, WHITE) + star(440, 90, 6, WHITE))), put(person, 330, 315, .75, **ELF, arms=("out", "up"), mth="open"), put(person, 480, 315, .75, **ELF, arms=("up", "out")), counter(150, 450, 500), put(leather, 400, 446, 1.3), clock(690, 130, .9))),
             ("Tap, Tap, Tap", "The elves sat on the table and began to work.|Tap, tap, tap! Their little hands moved quickly. Before morning, all the shoes were ready.",
              lambda: workshop(put(person, 220, 424, 1.1, **ELF, sit=True, arms=("down", "up")), ink(ln(289, 252, 300, 200, MID, 8) + rc(276, 182, 52, 22, DARK, 4)), put(person, 520, 424, 1.1, **ELF, sit=True, arms=("up", "down"), mth="open"), counter(60, 430, 680), shoes(335, 426, 1.0), shoes(620, 426, .8), night=True)),
             ("A Good Idea", "“They helped us, but they look so cold,” said his wife.|“Let’s make them some warm clothes. You can make them little shoes!”",
              lambda: workshop(put(person, 250, 550, 1.6, **WIFE, arms=("down", "up"), mth="open"), put(person, 560, 550, 1.6, **MAKER, arms=("up", "down"), eye="wide"), put(heart, 400, 160, 1.2))),
             ("Little Clothes", "The shoemaker and his wife worked all day.|They made two little coats, two hats, and two pairs of very small shoes.",
              lambda: workshop(put(person, 180, 520, 1.5, **MAKER), put(person, 630, 520, 1.5, **WIFE), counter(40, 430, 720), *[ink(pa(f"M{x-24} 424V360L{x-50} 384L{x-60} 366L{x-20} 336H{x+20}L{x+60} 366L{x+50} 384L{x+24} 360V424Z", DARK)) for x in (340, 470)], shoes(80, 426, .5), shoes(680, 426, .5))),
             ("The Gifts", "That night, they put the gifts on the table and hid again.|When the elves came in, they found no leather. They found presents!",
              lambda: workshop(put(person, 130, 424, 1.0, **ELF, arms=("up", "up"), eye="wide", mth="open"), put(person, 670, 424, 1.0, **ELF, arms=("up", "up"), eye="wide", mth="open"), counter(40, 430, 720), *[ink(rc(x, 350, 100, 74, c, 4) + rc(x + 42, 350, 16, 74, WHITE) + pa(f"M{x+50} 350q-40 -36 -34 -4q20 10 34 4q40 -36 34 -4q-20 10 -34 4Z", WHITE)) for x, c in ((280, MID), (420, LIGHT))], night=True)),
             ("The Dance", "The elves put on their new clothes and laughed with joy.|They danced on the table, jumped over the chairs, and went out the door.",
              lambda: workshop(put(pointed, 260, 400, 1.15, **NEW_ELF, arms=("up", "out"), mth="open"), put(pointed, 500, 410, 1.15, **NEW_ELF, arms=("out", "up"), mth="open", eye="shut"), counter(80, 430, 640), note(390, 150), note(660, 260), note(120, 290), night=True)),
             ("Thank You", "The elves never came back, but the shoemaker was always lucky after that.|He never forgot his little friends, and he always helped poor people.",
              lambda: workshop(put(heart, 400, 130, 1.4), put(person, 260, 550, 1.6, **MAKER, arms=("down", "out"), mth="open"), put(person, 440, 550, 1.5, **WIFE), put(person, 660, 555, 1.2, **JACK, arms=("out", "down"), mth="open"), shoes(555, 440, .8))),
         ]),
]
