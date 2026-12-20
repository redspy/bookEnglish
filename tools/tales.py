"""Five classic tales retold in easy English, with black-and-white ink pictures made for e-paper screens."""
import re

from art import *

WHITE, PALE, LIGHT, MID, DARK, BLACK = "#ffffff", "#ececec", "#cfcfcf", "#a0a0a0", "#606060", "#111111"


# ---------------------------------------------------------------- ink: grey fills with a black outline around the whole figure
def tone(m):
    c = m[1] if len(m[1]) == 6 else "".join(2 * d for d in m[1])
    v = sum(int(c[i:i + 2], 16) * k for i, k in ((0, .3), (2, .59), (4, .11)))
    v = 17 if v < 60 else round(255 * (v / 255) ** .85)
    return "#" + f"{v:02x}" * 3


def ink(s, w=4.0):
    s = re.sub(r"#([0-9a-f]{6}|[0-9a-f]{3})\b", tone, s)

    def line(m):
        t = m[0]
        if "opacity" in t:
            return ""
        t = re.sub(r'fill="#\w+"', f'fill="{BLACK}"', t)
        if "stroke=" in t:
            t = re.sub(r'stroke="#\w+"', f'stroke="{BLACK}"', t)
            return re.sub(r'stroke-width="([\d.]+)"', lambda n: f'stroke-width="{float(n[1]) + 2 * w:.1f}"', t)
        return "" if 'fill="none"' in t else t.replace("/>", f' stroke="{BLACK}" stroke-width="{2 * w:.1f}" stroke-linejoin="round"/>')
    return re.sub(r"<(?:ellipse|rect|path)[^>]*/>", line, s) + s


def put(fn, x, y, s=1, *a, flip=False, rot=0, **k):
    return g(x, y, s, ink(fn(0, 0, 1, *a, **k), 4 / s), flip=flip, rot=rot)


def scene(*p):
    return svg(*p, pa("M4 4H796V596H4Z", "none", BLACK, 8))


def strokes(*pts, c=BLACK, w=4):
    return "".join(ln(*p, c, w) for p in pts)


# ---------------------------------------------------------------- places
def land(y=440):
    s = rc(0, 0, 800, 600, WHITE) + pa(f"M0 {y-30}Q180 {y-120} 420 {y-20}T800 {y-60}V600H0Z", "#f6f6f6", MID, 3)
    s += pa(f"M-10 {y+10}Q300 {y-30} 810 {y+12}V610H-10Z", PALE, BLACK, 4)
    for i in range(13):
        a, b = 30 + i * 61, y + 50 + i * 53 % 95
        s += strokes((a, b, a - 5, b - 12), (a + 5, b, a + 6, b - 15), (a + 10, b, a + 17, b - 11), c=MID, w=3)
    return s


def dark(y=440):
    s = rc(0, 0, 800, 600, "#2b2b2b") + "".join(star((i * 173 + 40) % 800, (i * 97 + 25) % 330, 3 + i % 3 * 2, WHITE) for i in range(24))
    return s + pa(f"M-10 {y+10}Q300 {y-30} 810 {y+12}V610H-10Z", LIGHT, BLACK, 4)


def inside(y=430):
    s = rc(0, 0, 800, 600, WHITE) + strokes(*[(40 + i * 72, 12, 40 + i * 72, y) for i in range(11)], c="#e4e4e4", w=3)
    s += rc(0, y, 800, 170, PALE) + strokes(*[(0, y + 42 + i * 44, 800, y + 42 + i * 44) for i in range(3)], c=LIGHT, w=3)
    return s + rc(-8, y - 14, 816, 14, WHITE, 0, f'stroke="{BLACK}" stroke-width="4"')


def river(y=420):
    s = rc(0, 0, 800, 600, WHITE) + pa(f"M0 {y-30}Q200 {y-110} 430 {y-30}T800 {y-70}V600H0Z", PALE, MID, 3)
    return s + pa(f"M-10 {y}H810V610H-10Z", LIGHT, BLACK, 4)


def waves(y, n=3):
    s = ""
    for j in range(n):
        for i in range(5):
            a, b = (i * 175 + j * 80) % 800 - 20, y + j * 48
            s += pa(f"M{a} {b}q18 -14 36 0q18 14 36 0q18 -14 36 0", "none", DARK if j % 2 else WHITE, 5)
    return s


def pane(x, y, s=1):
    return window(0, 0, 150, 140, LIGHT)


def swoosh(x, y, d=1, n=4):
    return "".join(pa(f"M{x} {y+i*30}q{d*50} -22 {d*100} 0t{d*90} 0", "none", MID if i % 2 else DARK, 6) for i in range(n))


def speed(x, y):
    return strokes(*[(x, y + i * 28, x + 60 - i * 12, y + i * 28) for i in range(3)], c=DARK, w=6)


# ---------------------------------------------------------------- houses and things
def home(x, y, s=1, kind="plain"):
    wall, roof = {"straw": ("#f4f4f4", LIGHT), "stick": (LIGHT, MID), "brick": ("#bcbcbc", DARK), "plain": (WHITE, MID)}[kind]
    p = [house(0, 0, 1, wall, roof)]
    if kind == "brick":
        p.insert(0, rc(44, -216, 30, 60, MID))
    marks = []
    if kind == "straw":
        marks = [(a, b, a + 5, b + 15) for b in range(-124, -16, 22) for a in range(-84, 84, 14)]
        marks += [(i * 11, -204 + abs(i) * 11, i * 15, -184 + abs(i) * 10) for i in range(-6, 7)] + [(i * 13, -132, i * 14, -112) for i in range(-8, 9)]
    elif kind == "stick":
        marks = [(-88, b, 88, b) for b in range(-112, -8, 17)] + [(i * 22, -216 + abs(i) * 24, i * 25, -130) for i in range(-3, 4)]
    elif kind == "brick":
        marks = [(-88, -130 + j * 18, 88, -130 + j * 18) for j in range(1, 7)]
        marks += [(a + j % 2 * 14, -130 + j * 18, a + j % 2 * 14, -112 + j * 18) for j in range(1, 7) for a in range(-74, 76, 28)]
    lines = strokes(*marks, c=DARK if kind != "straw" else MID, w=2.5)
    front = [rc(-24, -82, 48, 82, MID, 6), el(14, -40, 4, 4, BLACK)] + [rc(a, -100, 38, 38, WHITE, 4) + ln(a + 19, -100, a + 19, -62, DARK, 4) for a in (-76, 40)]
    return g(x, y, s, ink("".join(p), 4 / s), lines, ink("".join(front), 3 / s))


def mess(x, y, kind):
    """What is left of a house."""
    c, w = (LIGHT, 7) if kind == "straw" else (MID, 13)
    return ink("".join(ln(x - 120 + i * 47 % 240, y - i * 29 % 60, x - 85 + i * 47 % 240 + i % 3 * 12, y - 30 - i * 31 % 60 + i % 4 * 12, c, w) for i in range(20)), 3)


def castle(x, y, s=1, c=PALE, t="12"):
    def tower(a, w, h):
        teeth = "".join(rc(a - w / 2 - 8 + i * (w + 16) / 5, -h - 26, (w + 16) / 5, 28, c) for i in (0, 2, 4))
        return rc(a - w / 2, -h, w, h, c) + rc(a - w / 2 - 8, -h, w + 16, 16, c) + teeth
    p = [rc(-130, -120, 260, 120, c), tower(-140, 64, 190), tower(140, 64, 190), tower(0, 92, 240),
         pa("M-30 0V-56Q0 -96 30 -56V0Z", BLACK)] + [rc(a - 8, b, 16, 30, BLACK, 8) for a, b in ((-140, -150), (140, -150), (-70, -90), (70, -90))]
    return g(x, y, s, *p, clock(0, -178, .5, t))


def clock(x, y, s=1, t="12"):
    short = ln(0, 0, 0, -30, BLACK, 10) if t == "12" else ln(0, 0, -26, 14, BLACK, 10)
    return g(x, y, s, el(0, 0, 66, 66, BLACK), el(0, 0, 58, 58, WHITE), *[el(math.cos(i * math.pi / 6) * 49, math.sin(i * math.pi / 6) * 49, 4, 4, BLACK) for i in range(12)],
             ln(0, 0, 0, -44, BLACK, 7), short)


def pumpkin(x, y, s=1):
    return g(x, y, s, pa("M-4 -96Q-6 -122 14 -128", "none", DARK, 12), el(-44, -50, 40, 48, MID), el(44, -50, 40, 48, MID), el(-20, -50, 34, 52, LIGHT),
             el(20, -50, 34, 52, LIGHT), el(0, -50, 24, 53, PALE))


def coach(x, y, s=1):
    def wheel(a, r):
        spokes = "".join(ln(a, -r, a + math.cos(i * math.pi / 4) * (r - 6), -r + math.sin(i * math.pi / 4) * (r - 6), BLACK, 4) for i in range(8))
        return el(a, -r, r, r, BLACK) + el(a, -r, r - 8, r - 8, WHITE) + spokes + el(a, -r, 7, 7, BLACK)
    return g(x, y, s, pa("M60 -60Q110 -60 150 -90", "none", DARK, 8), pumpkin(0, -44, 1.45), pa("M-30 -70V-124Q0 -160 30 -124V-70Z", WHITE, DARK, 5),
             wheel(-58, 36), wheel(56, 32))


def glass_shoe(x, y, s=1):
    return g(x, y, s, pa("M-54 -66Q-30 -60 -14 -34Q6 -8 44 -14Q66 -8 64 4H22Q-10 0 -32 -26L-40 4H-52Z", WHITE), ln(-42, -50, -18, -22, LIGHT, 5))


def bowl(x, y, s=1, steam=True):
    hot = "".join(pa(f"M{a} -56q-10 -14 0 -28t0 -28", "none", MID, 4) for a in (-18, 4, 26)) if steam else ""
    return g(x, y, s, hot, ink(el(0, -40, 48, 11, PALE) + pa("M-48 -40Q-44 0 -18 0H18Q44 0 48 -40Q0 -22 -48 -40Z", MID), 4 / s))


def chair(x, y, s=1, c=LIGHT, soft=False):
    back = rc(-46, -170, 92, 96, c, 22 if soft else 6)
    if not soft:
        back += rc(-28, -152, 12, 62, DARK) + rc(-6, -152, 12, 62, DARK) + rc(16, -152, 12, 62, DARK)
    return g(x, y, s, rc(-44, -80, 14, 80, DARK), rc(30, -80, 14, 80, DARK), back, rc(-56, -88, 112, 30 if soft else 18, MID, 10 if soft else 4))


def oven(x, y, s=1, open=False):
    door = rc(-84, -44, 168, 24, WHITE, 6) if open else rc(-84, -130, 168, 100, WHITE, 8) + rc(-58, -100, 116, 52, MID, 6) + ln(-50, -116, 50, -116, DARK, 7)
    return g(x, y, s, rc(-110, -180, 220, 180, LIGHT, 8), rc(-120, -192, 240, 18, DARK, 4), *[el(a, -156, 9, 9, BLACK) for a in (-70, -30, 30, 70)], rc(-72, -120, 144, 76, BLACK, 8), door)


def letter(x, y, s=1):
    return g(x, y, s, rc(-60, -42, 120, 84, WHITE, 4), pa("M-58 -40L0 8L58 -40", "none", DARK, 5), el(0, 8, 13, 13, DARK))


def beans(x, y, s=1):
    return g(x, y, s, *[g(a, b, 1, pa("M-12 6Q-16 -12 2 -12Q18 -10 12 8Q8 14 2 6Q-4 14 -12 6Z", MID), rot=r) for a, b, r in ((0, 0, 0), (34, -8, 40), (-34, -6, -30), (18, -34, 80), (-18, -34, 10))])


def stalk(x, bottom, top, w=26):
    s, y, i, leaves = f"M{x} {bottom}", bottom, 0, ""
    while y > top:
        d = 1 if i % 2 else -1
        s += f"Q{x+d*34} {y-45} {x} {y-90}"
        for q in (d, -d * .7):
            leaves += pa(f"M{x+d*14} {y-45}Q{x+q*60} {y-105} {x+q*104} {y-52}Q{x+q*56} {y-20} {x+d*14} {y-45}Z", LIGHT if q == d else MID)
        y, i = y - 90, i + 1
    return ink(leaves + pa(s, "none", DARK, w))


def pot(x, y, s=1):
    return g(x, y, s, pa("M-70 -90Q-90 -10 -40 0H40Q90 -10 70 -90Z", DARK), el(0, -90, 72, 16, LIGHT))


def fire(x, y, s=1):
    return g(x, y, s, pa("M-50 0Q-60 -40 -36 -60Q-30 -40 -20 -40Q-20 -80 6 -96Q4 -60 22 -44Q34 -52 36 -66Q62 -30 48 0Z", LIGHT), pa("M-20 0Q-26 -24 0 -44Q24 -20 18 0Z", WHITE))


def heart(x, y, s=1):
    return g(x, y, s, pa("M0 30Q-46 0 -40 -26Q-30 -48 0 -24Q30 -48 40 -26Q46 0 0 30Z", DARK))


def tears(x, y):
    return "".join(pa(f"M{x+a} {y+b}q-9 16 0 19q9 -3 0 -19Z", LIGHT, DARK, 3) for a, b in ((0, 0), (56, 0), (-4, 34), (60, 34)))


def note(x, y):
    return el(x, y, 13, 10, BLACK) + ln(x + 11, y, x + 11, y - 52, BLACK, 5) + pa(f"M{x+11} {y-52}q24 6 22 30", "none", BLACK, 5)


# ---------------------------------------------------------------- animals
def pig(x, y, s=1, eye="open", mth="smile", arms=("down", "down"), wear=DARK):
    c = "#f8f8f8"
    p = [rc(-30, -26, 24, 24, c, 8), rc(6, -26, 24, 24, c, 8), el(-18, -4, 15, 8, DARK), el(18, -4, 15, 8, DARK),
         el(0, -66, 46, 48, c), pa("M-45 -66Q0 -50 45 -66Q46 -18 0 -16Q-46 -18 -45 -66Z", wear), ln(-30, -62, -24, -100, wear, 10), ln(30, -62, 24, -100, wear, 10)]
    paths = {"down": ("M36 -84Q54 -70 54 -50", 54, -48), "up": ("M36 -88Q58 -104 62 -134", 62, -136), "out": ("M36 -84Q58 -80 78 -86", 80, -86)}
    for side, a in ((-1, arms[0]), (1, arms[1])):
        d, hx, hy = paths[a]
        p.append(f'<g transform="scale({side} 1)">' + pa(d, "none", c, 18) + el(hx, hy, 9, 10, MID) + "</g>")
    p += [pa("M-44 -166L-48 -206L-12 -182Z", c), pa("M44 -166L48 -206L12 -182Z", c), pa("M-38 -174L-40 -194L-22 -180Z", MID), pa("M38 -174L40 -194L22 -180Z", MID),
          el(0, -146, 52, 45, c), el(0, -138, 21, 15, LIGHT), el(-8, -138, 4, 6, BLACK), el(8, -138, 4, 6, BLACK), eyes(24, -160, eye), mouth(-119, mth, 9)]
    return g(x, y, s, *p)


def canine(x, y, s=1, c=DARK, l=PALE, pose="stand", mth="smile", mean=False):
    """Wolf or fox seen from the side, looking right. For pose "swim" y is the water line."""
    jaw = {"smile": pa("M90 12Q62 26 38 16", "none", BLACK, 5), "o": el(88, 14, 11, 11, BLACK),
           "open": pa("M92 10L34 12Q52 52 84 42Z", BLACK) + pa("M86 12L80 24L74 12L68 24L62 12Z", WHITE)}[mth]
    head = [pa("M-36 -26L-38 -84L-4 -46Z", c), pa("M0 -46L16 -92L34 -32Z", c), pa("M8 -50L17 -74L26 -42Z", l), el(0, -8, 46, 42, c), pa("M8 -42Q60 -26 98 -10Q106 2 94 12Q50 28 6 30Z", c),
            pa("M-36 12Q0 22 40 12L94 10Q70 26 30 32Q-18 42 -36 12Z", l), el(100, -8, 10, 8, BLACK), el(22, -18, 9, 10, WHITE), el(25, -17, 5, 6, BLACK), jaw]
    if mean:
        head.append(ln(8, -38, 36, -26, BLACK, 6))
    if pose == "swim":
        return g(x, y, s, pa("M-150 10Q-212 -40 -196 -120Q-160 -118 -150 -76Q-142 -40 -110 6Z", c), pa("M-203 -82Q-206 -110 -196 -120Q-172 -118 -159 -97Q-180 -100 -203 -82Z", l),
                 el(-66, 2, 104, 36, c), pa("M-30 -10Q0 -60 10 -60L60 -30Q50 20 20 30Z", c), g(34, -52, 1, *head))
    tail = pa("M-30 -36Q-110 -14 -122 -104Q-92 -78 -72 -86Q-50 -84 -26 -64Z", c) + pa("M-118 -80Q-123 -92 -122 -104Q-104 -90 -90 -85Q-106 -86 -118 -80Z", l)
    arm = pa("M18 -118Q50 -110 74 -126" if mth != "o" else "M14 -112Q40 -90 24 -70", "none", c, 18)
    return g(x, y, s, tail, rc(-32, -46, 24, 44, c, 8), rc(6, -46, 24, 44, c, 8), el(-14, -5, 22, 9, c), el(26, -5, 22, 9, c), el(-2, -88, 42, 58, c), el(10, -78, 25, 42, l),
             arm, g(0, -168, 1, *head))


def cow(x, y, s=1, mth="smile"):
    c = WHITE
    return g(x, y, s, pa("M-104 -120Q-134 -100 -124 -50", "none", c, 8), el(-124, -44, 9, 14, BLACK), *[rc(a, -62, 22, 62, c, 6) + rc(a, -12, 22, 12, BLACK, 4) for a in (-92, -58, 24, 56)],
             rc(-108, -146, 200, 92, c, 40), el(-52, -116, 32, 22, DARK), el(24, -84, 26, 18, DARK), el(-30, -56, 20, 10, LIGHT),
             pa("M78 -184Q60 -204 70 -222", "none", LIGHT, 11), pa("M130 -184Q148 -204 138 -222", "none", LIGHT, 11), el(62, -168, 22, 11, DARK), el(146, -168, 22, 11, DARK),
             el(104, -152, 38, 46, c), el(104, -122, 34, 22, LIGHT), el(92, -128, 5, 6, BLACK), el(116, -128, 5, 6, BLACK), f'<g transform="translate(104 0)">{eyes(16, -162, "open")}{mouth(-117, mth, 9)}</g>')


def horse(x, y, s=1):
    return g(x, y, s, pa("M-70 -104Q-112 -90 -100 -36", "none", DARK, 16), *[rc(a, -66, 16, 66, WHITE, 6) for a in (-64, -38, 24, 48)], el(0, -86, 78, 36, WHITE),
             pa("M34 -90Q50 -170 92 -186L116 -150Q84 -132 74 -76Z", WHITE), el(116, -160, 34, 18, WHITE), pa("M88 -182L92 -208L106 -184Z", WHITE), pa("M36 -110Q40 -176 88 -192", "none", DARK, 13),
             el(112, -168, 5, 5, BLACK), el(142, -158, 3, 3, BLACK))


def mouse(x, y, s=1):
    return g(x, y, s, pa("M-30 -8Q-64 -4 -60 -34", "none", MID, 5), el(0, -18, 34, 20, LIGHT), el(8, -40, 13, 13, LIGHT), el(8, -40, 7, 7, WHITE), el(30, -24, 19, 14, LIGHT),
             el(34, -28, 3.5, 4, BLACK), el(49, -22, 4, 4, BLACK))


def hen(x, y, s=1):
    return g(x, y, s, ln(-8, -12, -8, 4, DARK, 5), ln(10, -12, 10, 4, DARK, 5), pa("M-40 -44Q-84 -54 -72 -100Q-54 -90 -48 -96Q-36 -84 -22 -60Z", LIGHT), el(0, -42, 48, 34, WHITE),
             pa("M14 -50Q20 -96 40 -100L58 -84Q52 -54 40 -36Z", WHITE), el(28, -118, 8, 10, DARK), el(40, -122, 8, 11, DARK), el(40, -96, 21, 20, WHITE), pa("M58 -102L80 -93L58 -86Z", MID),
             el(58, -78, 6, 9, DARK), el(46, -99, 4, 5, BLACK), pa("M-26 -46Q-4 -56 18 -38Q-6 -14 -26 -46Z", LIGHT))


def ginger(x, y, s=1, run=False, mth="smile", eye="open"):
    c = "#b4b4b4"
    limbs = [(-12, -60, -46, -22), (12, -60, 44, -14), (-14, -104, -54, -128), (14, -104, 56, -92)] if run else [(-12, -56, -24, -14), (12, -56, 24, -14), (-14, -104, -54, -112), (14, -104, 54, -112)]
    p = [ln(*q, c, 34) for q in limbs] + [el(0, -82, 30, 38, c), el(0, -154, 44, 42, c)]
    for a, b, e, f in limbs:  # icing across the hands and feet
        n = math.hypot(e - a, f - b)
        u, v = -(f - b) / n * 13, (e - a) / n * 13
        p.append(pa(f"M{e-u:.1f} {f-v:.1f}L{e+u:.1f} {f+v:.1f}", "none", WHITE, 5))
    return g(x, y, s, *p, *[el(0, b, 6, 6, BLACK) for b in (-98, -78, -58)], eyes(16, -160, eye), mouth(-142, mth))


# ---------------------------------------------------------------- people: the kid of the colour books with other clothes
def person(x, y, s=1, gown=None, apron=False, crown=False, curls=None, bun=None, specs=False, beard=None, hat=None, wings=False, wand=False, glass=False, hood=None, **k):
    k = dict(skin=WHITE, hair=DARK, shirt=MID, pants=DARK) | k
    p = ""
    if wings:
        p += "".join(el(q * 62, -118, 34, 52, WHITE) + el(q * 54, -62, 24, 32, WHITE) for q in (-1, 1))
    if bun:
        p += el(0, -216, 22, 20, bun)
    p += kid(0, 0, 1, **k)
    if gown:
        p += pa("M-24 -114H24Q34 -60 78 -4Q0 14 -78 -4Q-34 -60 -24 -114Z", gown) + pa("M-66 -14q12 -14 24 -2q12 -14 22 0q12 -14 22 0q12 -14 22 0q12 -14 22 0q12 -12 20 2", "none", WHITE if gown != WHITE else MID, 5)
        p += ln(-26, -84, 26, -84, BLACK if gown == DARK else DARK, 6)
    if hood:
        p += pa("M-58 -134Q-70 -224 2 -236Q70 -224 58 -134Q50 -190 0 -192Q-50 -190 -58 -134Z", hood)
    if glass:
        p += el(-22, 3, 16, 7, WHITE) + el(22, 3, 16, 7, WHITE)
    if apron:
        p += pa("M-18 -106H18L30 -44Q0 -36 -30 -44Z", WHITE)
    if curls:
        p += "".join(el(q * a, b, 13, 13, curls) for q in (-1, 1) for a, b in ((50, -168), (56, -146), (52, -124), (46, -104)))
    if beard:
        p += pa("M-44 -154Q-30 -140 0 -146Q30 -140 44 -154Q46 -96 0 -84Q-46 -96 -44 -154Z", beard) + el(0, -134, 15, 10, WHITE) + mouth(-136, k.get("mth", "smile"), 8)
    if specs:
        p += "".join(pa(f"M{a-12} -160a12 12 0 1 0 24 0a12 12 0 1 0 -24 0Z", "none", BLACK, 3) for a in (-16, 16))
    if crown:
        p += pa("M-36 -194L-42 -238L-18 -218L0 -248L18 -218L42 -238L36 -194Q0 -206 -36 -194Z", WHITE) + el(0, -212, 5, 5, DARK)
    if hat:
        p += pa("M-34 -198Q-32 -244 0 -244Q32 -244 34 -198Z", hat) + el(0, -198, 62, 10, hat)
    if wand:
        p += ln(60, -156, 92, -210, DARK, 6) + star(96, -220, 17, WHITE)
    return g(x, y, s, p)


ELLA = dict(style="girl", hair=LIGHT, shirt=MID)
BALL = dict(style="girl", hair=LIGHT, shirt=WHITE, gown=WHITE, glass=True, bun=LIGHT)
SIS1 = dict(style="girl", hair=BLACK, shirt=DARK, gown=DARK, bun=BLACK)
SIS2 = dict(style="girl", hair=MID, shirt=LIGHT, gown=LIGHT, curls=MID)
FAIRY = dict(style="girl", hair=MID, shirt=LIGHT, gown=LIGHT, wings=True, wand=True, bun=MID, arms=("down", "up"))
PRINCE = dict(hair=DARK, shirt=DARK, pants=LIGHT, crown=True)
GOLDI = dict(style="girl", hair=LIGHT, shirt=DARK, curls=LIGHT)
JACK = dict(hair=DARK, shirt=LIGHT, pants=DARK)
MOM = dict(style="girl", hair=MID, shirt=DARK, bun=MID, apron=True)
GRAN = dict(style="girl", hair=LIGHT, shirt=DARK, bun=LIGHT, apron=True, specs=True)
GRANDPA = dict(hair=WHITE, shirt=MID, pants=DARK, beard=LIGHT, hat=DARK)
GIANT = dict(hair=BLACK, shirt=MID, pants=DARK, beard=BLACK)
PAPA, MAMA, BABY = dict(c="#858585", l=PALE), dict(c="#b0b0b0", l=WHITE, apron=True), dict(c="#dadada", l=WHITE)
WOLF = dict(c=DARK, l=PALE, mean=True)
FOX = dict(c="#b8b8b8", l=WHITE)


def three_bears(x=400, y=545, eye="open", mth="smile", arms=("down", "down")):
    return "".join(put(bear, x + dx, y, s, **who, eye=eye, mth=mth, arms=arms) for dx, s, who in ((-190, 1.65, PAPA), (20, 1.35, MAMA), (190, .95, BABY)))


def sleeper(x, y, s):
    """Goldilocks in a bed."""
    return (put(bed, x, y, s, over=False) + g(x - 128 * s, y - 32 * s, s * .62, ink(person(0, 0, 1, **GOLDI, eye="shut"), 6 / s))
            + g(x, y, s, ink(pa("M-186 -50V-78Q-150 -98 -60 -100Q60 -134 150 -124Q188 -120 188 -90V-36H-186Z", MID) + rc(-195, -42, 390, 16, LIGHT, 6)
                                + rc(-210, -60, 26, 60, DARK, 6) + rc(184, -100, 26, 100, DARK, 8), 4 / s)))


def swim(x, y, *rider):
    """A fox in the river, with its rider; the water covers the lower part."""
    top = f"M-20 {y+8}" + "q25 -14 50 0t50 0" * 9
    return put(canine, x, y, 1.3, **FOX, pose="swim") + "".join(rider) + pa(top + "V610H-20Z", LIGHT) + pa(top, "none", BLACK, 4) + waves(y + 52, 2)


TALES = [
    dict(slug="07-cinderella", title="Cinderella", accent="#1c1c1c",
         desc="Cinderella wants to go to the party. A kind fairy helps her. An old tale with ink pictures.",
         cover=lambda: scene(dark(), put(castle, 590, 455, 1.0), put(person, 330, 550, 1.6, **BALL, arms=("out", "up"), mth="open"), put(glass_shoe, 560, 560, 1.1)),
         pages=[
             ("Cinderella", "Cinderella works all day.|She cleans the house.|Her two sisters do not help.",
              lambda: scene(inside(), put(pane, 330, 70), put(person, 230, 545, 1.5, **ELLA, apron=True, arms=("down", "out"), mth="sad"), ink(ln(345, 320, 375, 530, MID, 10) + pa("M352 510L398 504L424 556H340Z", LIGHT)),
                            put(person, 540, 540, 1.25, **SIS1, arms=("down", "up")), put(person, 700, 540, 1.25, **SIS2, mth="open"))),
             ("The Letter", "A letter comes from the king.|“Come to my big party!”|The sisters are happy.",
              lambda: scene(inside(), put(letter, 400, 190, 1.9), put(person, 200, 545, 1.5, **SIS1, arms=("up", "up"), mth="open"), put(person, 600, 545, 1.5, **SIS2, arms=("up", "up"), mth="open"))),
             ("Home Alone", "The sisters go to the party.|Cinderella cannot go.|She is very sad.",
              lambda: scene(inside(), put(pane, 500, 80, 1.3), put(person, 290, 545, 1.75, **ELLA, apron=True, sit=True, mth="sad", eye="shut"), put(mouse, 560, 545, 1.1, flip=True), tears(262, 285))),
             ("The Fairy", "A kind fairy comes.|“Do not cry,” she says.|“You can go to the party!”",
              lambda: scene(dark(), put(person, 250, 545, 1.5, **ELLA, apron=True, arms=("up", "up"), eye="wide", mth="o"), put(person, 530, 520, 1.5, **FAIRY),
                            *[star(x, y, r, WHITE) for x, y, r in ((430, 130, 11), (740, 250, 12), (720, 400, 9), (395, 290, 9))])),
             ("The Pumpkin", "The fairy has a magic wand.|A pumpkin is now a coach!|Four mice are now horses!",
              lambda: scene(dark(), put(coach, 220, 520, 1.25), put(horse, 520, 500, 1.1), put(horse, 620, 550, 1.15), put(pumpkin, 90, 575, .6), put(mouse, 400, 580, .9))),
             ("The New Dress", "Now she has a new dress.|She has two glass shoes.|“Come home before twelve!”",
              lambda: scene(dark(), put(person, 290, 545, 1.75, **BALL, arms=("out", "out"), mth="open"), put(person, 590, 510, 1.3, **FAIRY), *[star(x, y, r, WHITE) for x, y, r in ((110, 250, 12), (440, 200, 10), (120, 470, 10))])),
             ("The Dance", "The prince sees Cinderella.|They dance and dance.|They are very happy.",
              lambda: scene(inside(), *[put(pane, x, 70) for x in (70, 580)], g(400, 0, 1, ln(0, 0, 0, 60, BLACK, 5), ink(el(0, 80, 70, 14, LIGHT) + "".join(rc(a - 5, 44, 10, 30, WHITE) for a in (-50, 0, 50)))),
                            put(person, 300, 545, 1.6, **PRINCE, arms=("down", "out"), mth="open"), put(person, 510, 545, 1.5, **BALL, arms=("out", "up"), mth="open"))),
             ("Twelve O’Clock", "Oh no! It is twelve!|Cinderella runs home.|She loses one glass shoe.",
              lambda: scene(dark(), put(castle, 200, 450, 1.25), clock(630, 130, 1.3), put(person, 590, 550, 1.35, **BALL, arms=("out", "up"), mth="o", eye="wide"), put(glass_shoe, 340, 560, .9), speed(410, 440))),
             ("The Glass Shoe", "The prince has the shoe.|The sisters try it on.|No! Their feet are too big.",
              lambda: scene(inside(), put(person, 170, 545, 1.5, **PRINCE, arms=("down", "out"), mth="o"), put(glass_shoe, 318, 385, .9), put(person, 490, 545, 1.45, **SIS1, mth="sad", arms=("up", "down")), put(person, 680, 545, 1.45, **SIS2, mth="sad"))),
             ("It Is You!", "Cinderella tries the shoe.|It is just right!|“It is you!” says the prince.",
              lambda: scene(inside(), put(heart, 400, 130, 1.6), put(person, 270, 545, 1.6, **PRINCE, arms=("up", "out"), mth="open"), put(person, 530, 545, 1.6, **ELLA, apron=True, glass=True, arms=("out", "up"), mth="open"))),
         ]),
    dict(slug="08-the-three-bears", title="The Three Bears", accent="#1c1c1c",
         desc="A girl goes into a little house. But who lives there? An old tale with ink pictures.",
         cover=lambda: scene(land(), put(tree, 110, 450, 1.0), put(tree, 720, 450, 1.0), three_bears(390, 555, arms=("down", "up"))),
         pages=[
             ("Three Bears", "Here are three bears.|Father Bear, Mother Bear,|and little Baby Bear.",
              lambda: scene(land(), home(660, 440, 1.2), put(tree, 60, 440, .9), three_bears(330, 560))),
             ("Hot Soup", "Mother Bear makes soup.|It is too hot!|The bears go for a walk.",
              lambda: scene(inside(), put(bear, 150, 550, 1.6, **MAMA, arms=("down", "up")), put(table, 530, 550, 1.4), bowl(390, 340, 1.3), bowl(540, 340, 1.0), bowl(660, 340, .75))),
             ("Goldilocks", "A girl comes to the house.|Her name is Goldilocks.|“Hello! Who is home?”",
              lambda: scene(land(), put(tree, 90, 440, .9), home(570, 500, 1.75), put(person, 240, 555, 1.4, **GOLDI, arms=("down", "up"), mth="open"), put(daisy, 400, 570), put(daisy, 740, 565))),
             ("Three Bowls", "“This soup is too hot.|This soup is too cold.|This soup is just right!”",
              lambda: scene(inside(), put(person, 400, 520, 1.6, **GOLDI, arms=("up", "up"), mth="open"), ink(rc(60, 400, 680, 26, LIGHT, 6) + rc(90, 426, 24, 190, MID) + rc(686, 426, 24, 190, MID)),
                            bowl(170, 396, 1.5), bowl(400, 396, 1.15, False), bowl(630, 396, .85, False))),
             ("Three Chairs", "“This chair is too hard.|This chair is too soft.|This chair is just right!”",
              lambda: scene(inside(), put(chair, 130, 540, 1.75), put(chair, 365, 540, 1.4, WHITE, True), put(chair, 620, 540, 1.1), put(person, 620, 470, 1.15, **GOLDI, sit=True, mth="open"))),
             ("Crack!", "Crack! Oh no!|The little chair breaks.|Goldilocks sits on the floor.",
              lambda: scene(inside(), ink("".join(ln(*q, LIGHT, 16) for q in ((150, 540, 270, 500), (200, 480, 150, 440), (580, 540, 680, 510), (620, 470, 710, 440), (260, 575, 480, 575), (620, 570, 710, 566)))),
                            put(person, 410, 545, 1.6, **GOLDI, sit=True, arms=("up", "up"), mth="o", eye="wide"), strokes((250, 220, 215, 185), (230, 290, 185, 280), (570, 220, 605, 185), (590, 290, 635, 280), w=7))),
             ("Three Beds", "Now she is tired.|She sees three beds.|The little bed is just right.",
              lambda: scene(inside(), put(bed, 200, 370, .85, blanket=DARK), put(bed, 600, 370, .8, blanket=LIGHT), sleeper(420, 570, .95), zzz(230, 400, DARK))),
             ("The Bears Come Home", "The three bears come home.|“My soup is gone!|My chair is broken!”",
              lambda: scene(inside(), three_bears(290, 550, "wide", "o", ("down", "up")), ink(ln(580, 560, 660, 540, LIGHT, 14) + ln(620, 520, 690, 572, LIGHT, 14)), bowl(690, 500, .9, False))),
             ("In My Bed", "They look at the beds.|“Who is in my bed?”|says Baby Bear.",
              lambda: scene(inside(), put(bear, 110, 480, 1.45, **PAPA, eye="wide", mth="o"), put(bear, 270, 470, 1.2, **MAMA, eye="wide", mth="o"), sleeper(550, 560, 1.1), put(bear, 170, 575, .95, **BABY, eye="wide", mth="open", arms=("down", "out")))),
             ("Run!", "Goldilocks opens her eyes.|She sees three bears!|She runs all the way home.",
              lambda: scene(land(), home(150, 430, 1.05), put(tree, 390, 430, .7), put(bear, 90, 555, .85, **PAPA, mth="o", eye="wide"), put(bear, 200, 555, .7, **MAMA, mth="o", eye="wide"),
                            put(bear, 290, 555, .5, **BABY, mth="o", eye="wide", arms=("down", "up")), put(person, 610, 550, 1.5, **GOLDI, arms=("up", "up"), mth="open", eye="wide"), speed(440, 400))),
         ]),
    dict(slug="09-the-three-little-pigs", title="The Three Little Pigs", accent="#1c1c1c",
         desc="Three pigs make three houses. Then a big bad wolf comes! An old tale with ink pictures.",
         cover=lambda: scene(land(), put(canine, 190, 440, 1.1, **WOLF, mth="open"), home(600, 450, 1.2, "brick"), put(pig, 220, 570, 1.1, arms=("up", "out"), wear=LIGHT),
                             put(pig, 400, 575, 1.1, wear=MID, mth="open"), put(pig, 580, 570, 1.1, arms=("out", "up"), wear=DARK)),
         pages=[
             ("Three Little Pigs", "Here are three little pigs.|They say goodbye to Mom.|They want new houses.",
              lambda: scene(land(), home(130, 440, 1.0), put(pig, 160, 560, 1.45, wear=WHITE, arms=("down", "up")), put(pig, 380, 560, 1.05, wear=LIGHT, arms=("up", "down"), mth="open"),
                            put(pig, 530, 565, 1.05, wear=MID), put(pig, 690, 560, 1.05, wear=DARK, arms=("down", "up"), mth="open"))),
             ("A House of Straw", "The first pig likes to play.|He makes a house of straw.|It is very fast.",
              lambda: scene(land(), home(540, 520, 1.75, "straw"), put(pig, 200, 555, 1.45, wear=LIGHT, arms=("out", "up"), mth="open"))),
             ("A House of Sticks", "The next pig likes to sleep.|He makes a house of sticks.|It is fast, too.",
              lambda: scene(land(), home(260, 520, 1.75, "stick"), put(pig, 600, 555, 1.45, wear=MID, eye="shut"), zzz(665, 260, DARK))),
             ("A House of Bricks", "The last pig works hard.|She makes a house of bricks.|It is very, very strong.",
              lambda: scene(land(), home(560, 520, 1.75, "brick"), put(pig, 190, 540, 1.45, wear=DARK, arms=("down", "out"), mth="open"), ink(rc(272, 378, 66, 32, MID, 3)),
                            ink("".join(rc(250 + a, b, 60, 28, MID, 3) for a, b in ((0, 560), (64, 560), (32, 530)))))),
             ("The Wolf", "A big bad wolf comes.|“Little pig, let me come in!”|“No, no, no!” says the pig.",
              lambda: scene(land(), put(canine, 210, 550, 1.6, **WOLF, mth="open"), home(580, 520, 1.85, "straw"), ink(rc(514, 335, 130, 120, WHITE, 6)), put(pig, 579, 516, .8, eye="wide", mth="o"),
                            ink(rc(508, 452, 142, 68, "#f4f4f4", 4) + rc(500, 446, 158, 14, MID, 4)))),
             ("Huff and Puff", "“I will huff and puff!”|Whoosh! The straw house falls.|The pig runs away.",
              lambda: scene(land(), put(canine, 150, 550, 1.45, **WOLF, mth="o"), swoosh(310, 280), mess(490, 540, "straw"), mess(600, 190, "straw"), put(pig, 690, 555, 1.1, wear=LIGHT, arms=("up", "up"), eye="wide", mth="o"))),
             ("Run, Pigs, Run!", "Whoosh! The stick house falls.|Two little pigs run and run.|They run to the brick house.",
              lambda: scene(land(), mess(130, 540, "stick"), home(680, 440, 1.15, "brick"), put(pig, 330, 555, 1.2, wear=LIGHT, arms=("up", "up"), eye="wide", mth="o"),
                            put(pig, 510, 560, 1.2, wear=MID, arms=("up", "up"), eye="wide", mth="o"), swoosh(40, 290))),
             ("The Brick House", "The wolf huffs and puffs.|He huffs and puffs again.|The house does not fall.",
              lambda: scene(land(), put(canine, 160, 550, 1.5, **WOLF, mth="o"), swoosh(320, 260, .7, 3), home(610, 520, 1.85, "brick"))),
             ("Hot Water", "The wolf goes up to the roof.|He comes down in hot water!|“Ouch! Ouch!” He runs away.",
              lambda: scene(inside(), ink(pa("M130 8V430H620V8H540V220H210V8Z", LIGHT)), strokes(*[(a, b, a + 50, b) for b in range(50, 420, 46) for a in (145, 555)], c=MID, w=3), put(fire, 375, 580, 1.4),
                            put(canine, 360, 500, 1.1, **WOLF, mth="open"), put(pot, 375, 530, 1.75), "".join(pa(f"M{a} 330q-14 -20 0 -40t0 -40", "none", DARK, 5) for a in (262, 500)),
                            put(pig, 710, 555, 1.1, wear=DARK, arms=("up", "up"), mth="open"))),
             ("Home Again", "Now the wolf is gone.|The three pigs are happy.|They sing and dance.",
              lambda: scene(inside(), put(pane, 325, 50), put(pig, 170, 550, 1.4, wear=LIGHT, arms=("up", "out"), mth="open"), put(pig, 400, 555, 1.4, wear=MID, arms=("up", "up"), mth="open", eye="shut"),
                            put(pig, 630, 550, 1.4, wear=DARK, arms=("out", "up"), mth="open"), *[note(x, y) for x, y in ((90, 150), (250, 190), (560, 150), (710, 200))])),
         ]),
    dict(slug="10-jack-and-the-beanstalk", title="Jack and the Beanstalk", accent="#1c1c1c",
         desc="Jack has five magic beans. What is up in the sky? An old tale with ink pictures.",
         cover=lambda: scene(land(), put(cloud, 180, 130, 1.1), put(cloud, 650, 150, 1.0), stalk(500, 580, 0, 34), put(person, 270, 555, 1.55, **JACK, arms=("down", "up"), mth="open")),
         pages=[
             ("Jack and Mom", "Jack lives with his mom.|They have one cow.|They have no food.",
              lambda: scene(land(), put(tree, 740, 430, .8), home(130, 440, 1.0), put(person, 130, 560, 1.4, **MOM, mth="sad"), put(person, 300, 560, 1.15, **JACK, mth="sad"), put(cow, 550, 555, 1.35, mth="sad"))),
             ("Magic Beans", "Jack meets an old man.|“Give me your cow.|I will give you magic beans.”",
              lambda: scene(land(), put(cow, 150, 470, .95), put(person, 320, 555, 1.3, **JACK, arms=("down", "out")), put(person, 620, 555, 1.5, **GRANDPA, arms=("out", "down")), put(beans, 468, 375, 1.2))),
             ("Mom Is Angry", "“What? Only beans?” says Mom.|Mom is angry.|The beans go out the window.",
              lambda: scene(inside(), ink(window(520, 90, 200, 190, LIGHT)), put(person, 340, 545, 1.65, **MOM, arms=("down", "up"), mth="sad"), put(person, 130, 550, 1.2, **JACK, mth="sad"), put(beans, 580, 180, 1.1), swoosh(465, 230, .3, 2))),
             ("A Big Plant", "It is morning. Jack looks out.|He sees a very big plant!|It goes up to the sky.",
              lambda: scene(land(), put(cloud, 130, 120, 1), put(cloud, 690, 100, .9), home(170, 450, 1.15), stalk(540, 585, 0, 38), put(person, 320, 560, 1.15, **JACK, arms=("up", "up"), mth="open", eye="wide"))),
             ("Up He Goes", "Jack goes up and up.|He sees the birds.|He sees the clouds.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), stalk(400, 640, -60, 38), put(cloud, 150, 480, 1.4), put(cloud, 660, 420, 1.5), put(cloud, 640, 100, .9), put(bird, 160, 220, 1.3), put(bird, 650, 270, 1.1, flip=True),
                            put(person, 400, 430, 1.2, **JACK, arms=("up", "up"), mth="open"))),
             ("The Castle", "Jack sees a big castle.|A giant lives here!|Jack is very quiet.",
              lambda: scene(rc(0, 0, 800, 600, WHITE), put(castle, 510, 480, 1.55, c=LIGHT, t="8"), *[put(cloud, x, y, 1.5) for x, y in ((40, 520), (260, 545), (480, 535), (700, 530), (150, 590), (380, 600), (600, 595), (800, 590))],
                            put(person, 170, 530, .95, **JACK, eye="wide", mth="o"))),
             ("The Golden Egg", "The giant has a magic hen.|It makes a golden egg!|“That is our hen!” says Jack.",
              lambda: scene(inside(), ink(rc(330, 420, 440, 34, LIGHT, 6) + rc(360, 454, 34, 160, MID) + rc(706, 454, 34, 160, MID)), put(hen, 620, 412, 1.9), ink(el(440, 382, 30, 38, PALE)),
                            strokes((440, 326, 440, 300), (392, 345, 372, 328), (488, 345, 508, 328), w=5), put(person, 160, 560, 1.2, **JACK, arms=("down", "up"), eye="wide", mth="open"))),
             ("Stop!", "The giant is sleeping.|Jack takes the hen and runs.|“Stop!” says the giant.",
              lambda: scene(inside(), put(person, 560, 720, 2.9, **GIANT, arms=("up", "down"), mth="open", eye="wide"), put(person, 170, 560, 1.2, **JACK, arms=("down", "out"), eye="wide", mth="o"), put(hen, 262, 475, .8))),
             ("Down, Down, Down", "Jack goes down fast.|Mom cuts the big plant.|Crash! The plant falls down.",
              lambda: scene(land(), home(120, 440, .95), g(490, 520, 1, stalk(0, 0, -500, 36), rot=32), ink(rc(462, 520, 50, 50, DARK, 8)), put(person, 330, 560, 1.4, **MOM, arms=("down", "out"), mth="open"),
                            ink(ln(410, 440, 478, 392, MID, 9) + pa("M462 372L500 366L508 420L482 410Z", WHITE)), put(person, 160, 560, 1.1, **JACK, arms=("up", "up"), mth="open"))),
             ("Home Again", "The giant cannot come down.|The hen gives them eggs.|Jack and Mom are happy.",
              lambda: scene(land(), home(140, 440, 1.1), put(tree, 700, 440, .9), put(person, 200, 555, 1.5, **MOM, arms=("down", "up"), mth="open"), put(person, 400, 555, 1.25, **JACK, arms=("up", "up"), mth="open"),
                            put(hen, 590, 545, 1.5), *[ink(el(x, y, 17, 21, WHITE)) for x, y in ((690, 548), (734, 548), (712, 562))])),
         ]),
    dict(slug="11-gingerbread-man", title="Gingerbread Man", accent="#1c1c1c",
         desc="Run, run, as fast as you can! Who can catch the cookie? An old tale with ink pictures.",
         cover=lambda: scene(land(), put(tree, 130, 440, 1.0), put(canine, 600, 450, .95, **FOX, flip=True), put(ginger, 360, 560, 1.9, run=True, mth="open"), speed(150, 440)),
         pages=[
             ("The Cookie", "An old woman makes a cookie.|It looks like a little man.|She puts it in the oven.",
              lambda: scene(inside(), put(oven, 630, 545, 1.35), put(person, 170, 550, 1.6, **GRAN, arms=("down", "out")), ink(rc(285, 386, 180, 12, DARK, 4)), put(ginger, 385, 382, .85))),
             ("He Jumps Out", "She opens the oven.|The Gingerbread Man jumps out!|He runs out the door.",
              lambda: scene(inside(), put(oven, 640, 545, 1.3, True), put(ginger, 420, 470, 1.3, run=True, mth="open", flip=True), put(person, 160, 550, 1.5, **GRAN, arms=("up", "up"), eye="wide", mth="o"),
                            strokes((420, 500, 420, 530), (380, 500, 365, 528), (460, 500, 475, 528), c=DARK, w=5))),
             ("Run, Run, Run!", "“Run, run, as fast as you can!|You cannot catch me.|I am the Gingerbread Man!”",
              lambda: scene(land(), home(140, 440, 1.1), put(tree, 700, 440, .9), put(person, 170, 555, 1.1, **GRAN, arms=("up", "out"), mth="o"), put(ginger, 510, 555, 1.75, run=True, mth="open"), speed(310, 420))),
             ("The Old Man", "The old man runs, too.|“Stop, little cookie!”|He cannot catch him.",
              lambda: scene(land(), put(tree, 420, 430, .8), put(person, 200, 555, 1.55, **GRANDPA, arms=("up", "out"), mth="open"), put(ginger, 610, 550, 1.3, run=True, mth="open"), speed(440, 450))),
             ("The Cow", "He meets a cow.|“Stop! I want to eat you!”|The cow cannot catch him.",
              lambda: scene(land(), put(cow, 210, 550, 1.45, mth="open"), put(daisy, 440, 560), put(ginger, 640, 550, 1.3, run=True, mth="open"), speed(480, 450))),
             ("The Dog", "He meets a dog.|“Woof! Woof! Stop!”|The dog cannot catch him.",
              lambda: scene(land(), put(bush, 420, 440), put(dog, 200, 550, 1.8, mth="open"), put(ginger, 600, 550, 1.3, run=True, mth="open"), speed(430, 450))),
             ("The River", "Now he sees a river.|“Oh no! I cannot swim!”|A fox sees him.",
              lambda: scene(land(), pa("M470 600Q560 500 500 435Q650 426 810 452V610Z", LIGHT, BLACK, 4), g(610, 500, .55, waves(0, 3)), put(tree, 60, 430, .8), put(canine, 140, 540, 1.05, **FOX), put(ginger, 400, 555, 1.4, mth="o", eye="wide"))),
             ("The Fox", "“I can help,” says the fox.|“Sit on my tail.”|The fox swims and swims.",
              lambda: scene(river(), swim(440, 470, put(ginger, 190, 330, 1.0, mth="open")))),
             ("On His Nose", "“The water is deep.|Sit on my back.|Now sit on my nose.”",
              lambda: scene(river(), swim(360, 480, put(ginger, 528, 376, 1.0, mth="o", eye="wide")))),
             ("Snap!", "The fox opens his mouth.|Snap! No more cookie!|“Yum, yum!” says the fox.",
              lambda: scene(land(), put(tree, 90, 440, .9), put(canine, 360, 555, 1.75, **FOX, mth="open"), ink("".join(el(x, y, r, r * .8, "#b4b4b4") for x, y, r in ((585, 330, 9), (610, 380, 7), (570, 420, 8), (630, 560, 9), (560, 566, 7), (600, 545, 6)))),
                            g(640, 170, 1, strokes((-30, 40, -60, 60), (0, 20, -10, -20), (30, 40, 70, 20), w=7)))),
         ]),
]
