"""Small SVG drawing kit used for the picture-book illustrations (canvas 800x600)."""
import math
import random

INK = "#3b2f2f"


def el(cx, cy, rx, ry, fill, extra=""):
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" {extra}/>'


def rc(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" ry="{r}" fill="{fill}" {extra}/>'


def pa(d, fill="none", stroke=None, w=0):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s}/>'


def ln(x1, y1, x2, y2, stroke, w):
    return pa(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", "none", stroke, w)


def g(x, y, s, *parts, flip=False, rot=0):
    sx = -s if flip else s
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}){r} scale({sx} {s})">' + "".join(parts) + "</g>"


def svg(*parts, w=800, h=600):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            + "".join(parts) + "</svg>")


# ---------------------------------------------------------------- backgrounds
def sky(top="#9fdcf5", bottom="#e6f7fb", h=600, w=800):
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#sky)"/>')


def ground(y=430, c="#8fce6a", back="#b4df8c", w=800, h=600):
    return (pa(f"M0 {y-10}Q{w*.25} {y-80} {w*.55} {y-15}T{w} {y-40}V{h}H0Z", back)
            + pa(f"M0 {y+20}Q{w*.4} {y-25} {w} {y+15}V{h}H0Z", c))


def room(wall="#fde8c8", floor="#d9a877", y=430, dots="#f8dcb2"):
    s = rc(0, 0, 800, 600, wall)
    for i in range(9):
        for j in range(5):
            s += el(50 + i * 90 + (45 if j % 2 else 0), 45 + j * 85, 6, 6, dots)
    return s + rc(0, y, 800, 600 - y, floor) + rc(0, y - 10, 800, 14, "#ffffff")


def sun(x=680, y=100, r=48):
    s = ""
    for i in range(12):
        a = i * math.pi / 6
        s += ln(x + math.cos(a) * (r + 14), y + math.sin(a) * (r + 14),
                x + math.cos(a) * (r + 34), y + math.sin(a) * (r + 34), "#ffd23f", 9)
    return s + el(x, y, r, r, "#ffd23f") + el(x, y, r - 10, r - 10, "#ffe27a")


def cloud(x, y, s=1, c="#ffffff"):
    return g(x, y, s, el(-42, 8, 34, 26, c), el(0, -8, 44, 38, c), el(44, 8, 36, 28, c), rc(-70, 8, 144, 28, c, 14))


def rain(c="#6fb1d6", n=60):
    rnd, s = random.Random(7), ""
    for i in range(n):  # jittered grid, so that drops never clump together
        x, y = (i % 10) * 82 + rnd.uniform(5, 65), (i // 10) * 98 + rnd.uniform(0, 60)
        s += ln(x, y, x - 8, y + 26, c, 4)
    return s


def moon(x, y, r=60):
    return (el(x, y, r * 1.6, r * 1.6, "#fff3b0", 'opacity="0.12"') + el(x, y, r * 1.25, r * 1.25, "#fff3b0", 'opacity="0.18"')
            + el(x, y, r, r, "#fff3b0") + el(x - r * .35, y - r * .2, r * .16, r * .16, "#f0dc8a")
            + el(x + r * .3, y + r * .3, r * .22, r * .22, "#f0dc8a") + el(x + r * .25, y - r * .45, r * .1, r * .1, "#f0dc8a"))


def star(x, y, r=14, c="#fff3b0", face=False):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        q = r if i % 2 == 0 else r * .48
        pts.append(f"{x+math.cos(a)*q:.1f} {y+math.sin(a)*q:.1f}")
    s = pa("M" + "L".join(pts) + "Z", c, c, r * .25)
    if face:
        s += el(x - r * .2, y, r * .07, r * .09, INK) + el(x + r * .2, y, r * .07, r * .09, INK)
        s += pa(f"M{x-r*.15} {y+r*.2}Q{x} {y+r*.35} {x+r*.15} {y+r*.2}", "none", INK, r * .06)
    return s


def stars(n=26, h=330):
    return "".join(el((i * 173 + 40) % 800, (i * 97 + 25) % h, 2 + i % 3, 2 + i % 3, "#fff8d6") for i in range(n))


# ---------------------------------------------------------------- scenery
def tree(x, y, s=1, c="#5fb04f", c2="#79c466", apples=False):
    p = [pa("M-20 0Q-12 -70 -16 -140H16Q12 -70 22 0Z", "#9a6a43"), el(-55, -165, 62, 56, c), el(55, -165, 62, 56, c),
         el(0, -215, 78, 68, c2), el(0, -155, 70, 50, c2)]
    if apples:
        for ax, ay in ((-50, -170), (20, -225), (55, -160), (-8, -165)):
            p.append(el(ax, ay, 11, 11, "#e8483f"))
    return g(x, y, s, *p)


def bush(x, y, s=1, c="#6fbf5a"):
    return g(x, y, s, el(-40, -22, 40, 32, c), el(40, -22, 40, 32, c), el(0, -38, 46, 42, c), rc(-70, -24, 140, 24, c, 12))


def daisy(x, y, s=1, c="#ffffff"):
    p = [ln(0, 0, 0, -34, "#4f9a45", 5)]
    for i in range(6):
        a = i * math.pi / 3
        p.append(el(math.cos(a) * 10, -40 + math.sin(a) * 10, 7, 7, c))
    return g(x, y, s, *p, el(0, -40, 7, 7, "#ffc93c"))


def house(x, y, s=1, wall="#fff1d6", roof="#e2725b", lit=False):
    w = "#ffe27a" if lit else "#a8dcf0"
    return g(x, y, s, rc(-90, -130, 180, 130, wall), pa("M-112 -125L0 -225L112 -125Z", roof, roof, 8),
             rc(-24, -82, 48, 82, "#a8683f", 6), el(14, -40, 4, 4, "#ffd23f"),
             rc(-76, -100, 38, 38, w, 4), rc(40, -100, 38, 38, w, 4),
             ln(-57, -100, -57, -62, "#fff", 4), ln(59, -100, 59, -62, "#fff", 4))


def window(x, y, w=230, h=210, pane="#a9c7d8", inner=""):
    return (rc(x - 12, y - 12, w + 24, h + 24, "#ffffff", 8) + rc(x, y, w, h, pane) + inner
            + rc(x + w / 2 - 5, y, 10, h, "#ffffff") + rc(x, y + h / 2 - 5, w, 10, "#ffffff")
            + rc(x - 24, y + h + 8, w + 48, 16, "#f3e3cc", 6))


def rug(x, y, rx=190, c="#f2a7a0"):
    return el(x, y, rx, 34, c) + el(x, y, rx - 30, 23, "#ffffff", 'opacity="0.35"')


def puddle(x, y, rx=120):
    return el(x, y, rx, rx * .2, "#7fc1de") + el(x - rx * .2, y - 3, rx * .5, rx * .08, "#b5e0f0")


# ---------------------------------------------------------------- things
def ball(x, y, r=30, c="#e8483f"):
    return (el(x, y, r, r, c) + pa(f"M{x-r*.9} {y-r*.2}Q{x} {y+r*.3} {x+r*.9} {y-r*.2}", "none", "#ffffff", r * .2)
            + el(x - r * .35, y - r * .5, r * .2, r * .14, "#ffffff", 'opacity="0.75"'))


def box(x, y, s=1, front=True, c="#d8a15d"):
    if not front:
        return g(x, y, s, rc(-90, -100, 180, 60, "#a87438"))
    return g(x, y, s, rc(-90, -80, 180, 80, c), pa("M-90 -80L-125 -52L-112 -38L-84 -70Z", "#c58e4b"),
             pa("M90 -80L125 -52L112 -38L84 -70Z", "#c58e4b"), rc(-14, -80, 28, 80, "#e7bd80"))


def umbrella(x, y, s=1, c="#3f8fd2", c2="#6bb0e6", rot=0):
    return g(x, y, s, pa("M0 -10V150Q0 172 -18 172Q-32 172 -32 156", "none", "#6b5140", 8),
             pa("M-130 0Q-120 -115 0 -120Q120 -115 130 0Q108 -22 86 0Q64 -22 43 0Q22 -22 0 0Q-22 -22 -43 0Q-64 -22 -86 0Q-108 -22 -130 0Z", c),
             pa("M-43 0Q-40 -90 0 -120Q40 -90 43 0Q22 -22 0 0Q-22 -22 -43 0Z", c2), ln(0, -120, 0, -134, "#6b5140", 8), rot=rot)


def bed(x, y, s=1, blanket="#7fb3e0", over=True):
    base = [rc(-210, -150, 26, 150, "#a8683f", 8), rc(184, -100, 26, 100, "#a8683f", 8), rc(-195, -66, 390, 40, "#c98a55", 6),
            rc(-186, -92, 372, 34, "#ffffff", 10), el(-135, -102, 46, 24, "#ffffff", 'stroke="#e3e3ee" stroke-width="4"')]
    if over:
        base.append(bed_cover(blanket))
    return g(x, y, s, *base)


def bed_cover(c):
    s = pa("M-90 -60V-112Q-80 -134 -50 -132Q60 -150 150 -128Q188 -122 188 -90V-40H-90Z", c)
    for i in range(5):
        s += el(-58 + i * 52, -90 + (i % 2) * 24, 8, 8, "#ffffff", 'opacity="0.6"')
    return s


def sofa(x, y, s=1, c="#5da9a1", d="#468a83"):
    return g(x, y, s, rc(-170, -170, 340, 130, d, 34), rc(-150, -92, 300, 62, c, 14), rc(-200, -120, 58, 100, c, 24),
             rc(142, -120, 58, 100, c, 24), rc(-176, -22, 18, 22, INK, 4), rc(158, -22, 18, 22, INK, 4))


def table(x, y, s=1):
    return g(x, y, s, rc(-160, -150, 320, 22, "#b9784a", 8), rc(-140, -130, 20, 130, "#9c6239", 4), rc(120, -130, 20, 130, "#9c6239", 4))


def shoe(x, y, s=1, c="#e8483f"):
    return g(x, y, s, pa("M-30 0V-34H-6Q0 -18 28 -16Q40 -12 38 0Z", c), rc(-32, -4, 72, 9, "#ffffff", 4))


def sunflower(x, y, h=250, s=1):
    p = [pa(f"M0 0Q10 {-h/2} 0 {-h}", "none", "#4f9a45", 13),
         pa(f"M3 {-h*.3}Q60 {-h*.3-50} 84 {-h*.3-18}Q50 {-h*.3+14} 3 {-h*.3}Z", "#62b554"),
         pa(f"M3 {-h*.5}Q-56 {-h*.5-50} -80 {-h*.5-18}Q-46 {-h*.5+14} 3 {-h*.5}Z", "#62b554")]
    for i in range(14):
        a = i * 360 / 14
        p.append(f'<g transform="translate(0 {-h}) rotate({a:.1f})">' + el(0, -62, 15, 32, "#ffc93c" if i % 2 else "#ffb520") + "</g>")
    p += [el(0, -h, 44, 44, "#8a5a33"), el(-14, -h - 6, 5, 7, "#fff"), el(14, -h - 6, 5, 7, "#fff"),
          pa(f"M-14 {-h+12}Q0 {-h+26} 14 {-h+12}", "none", "#fff", 5)]
    return g(x, y, s, *p)


def sprout(x, y, s=1):
    return g(x, y, s, pa("M0 0Q4 -30 0 -60", "none", "#4f9a45", 9), pa("M0 -56Q-50 -96 -66 -58Q-40 -34 0 -56Z", "#6cc05c"),
             pa("M0 -56Q50 -100 68 -62Q42 -34 0 -56Z", "#86d272"))


def seed(x, y, s=1, rot=20):
    return g(x, y, s, pa("M0 -22Q22 0 0 20Q-22 0 0 -22Z", "#5b4636"), pa("M0 -16Q4 0 0 15", "none", "#e9dcc3", 4), rot=rot)


def rainbow(cx=400, cy=470, r=340, w=24):
    s = ""
    for i, c in enumerate(("#ef5b5b", "#f79b42", "#fbd84b", "#6cc66a", "#4c9fe0", "#8d6fd0")):
        q = r - i * w
        s += pa(f"M{cx-q} {cy}A{q} {q} 0 0 1 {cx+q} {cy}", "none", c, w)
    return s


# ---------------------------------------------------------------- faces
def eyes(dx, y, mode, r=5):
    if mode == "none":
        return ""
    if mode in ("sleep", "shut"):
        return "".join(pa(f"M{sx-7} {y}Q{sx} {y+7} {sx+7} {y}", "none", INK, 3.5) for sx in (-dx, dx))
    if mode == "wide":
        return "".join(el(sx, y, r + 5, r + 6, "#ffffff") + el(sx, y, r, r + 1, INK) + el(sx + 2, y - 3, 1.8, 1.8, "#fff") for sx in (-dx, dx))
    return "".join(el(sx, y, r, r + 1.5, INK) + el(sx + 1.6, y - 2.4, 1.7, 1.7, "#fff") for sx in (-dx, dx))


def mouth(y, mode, w=11):
    if mode == "sad":
        return pa(f"M{-w} {y+6}Q0 {y-5} {w} {y+6}", "none", INK, 3.5)
    if mode == "open":
        return pa(f"M{-w} {y}H{w}Q{w-1} {y+15} 0 {y+15}Q{-w+1} {y+15} {-w} {y}Z", "#a83a3a")
    if mode == "o":
        return el(0, y + 5, 6, 8, "#a83a3a")
    return pa(f"M{-w} {y}Q0 {y+11} {w} {y}", "none", INK, 3.5)


# ---------------------------------------------------------------- people (feet at 0,0 - about 215 tall)
def kid(x, y, s=1, hair="#5a3a22", shirt="#4c9fe0", pants="#39507a", style="boy", eye="open", mth="smile",
        arms=("down", "down"), skin="#ffd9b8", coat=False, flip=False, sit=False, boots=None):
    p = []
    shoe_c = boots or "#7a4a35"
    if style == "girl":
        p += [el(0, -168, 49, 48, hair), el(-47, -136, 17, 30, hair), el(47, -136, 17, 30, hair)]
    if sit:
        p += [pa("M-16 -42Q-20 -14 -42 -12", "none", pants, 22), pa("M16 -42Q20 -14 42 -12", "none", pants, 22),
              el(-52, -10, 16, 10, shoe_c), el(52, -10, 16, 10, shoe_c)]
    else:
        p += [rc(-25, -52, 20, 46, pants, 6), rc(5, -52, 20, 46, pants, 6)]
        if boots:
            p += [rc(-27, -28, 24, 26, boots, 6), rc(3, -28, 24, 26, boots, 6)]
        p += [el(-18, -5, 18, 9, shoe_c), el(18, -5, 18, 9, shoe_c)]
    paths = {"down": ("M28 -102Q44 -82 42 -62", 42, -58), "up": ("M28 -104Q54 -120 62 -152", 63, -156),
             "out": ("M28 -102Q52 -98 74 -100", 78, -100), "front": ("M28 -100Q40 -76 14 -72", 10, -72),
             "eyes": ("M28 -100Q62 -110 24 -154", 19, -158)}
    late = ""
    for side, a in ((-1, arms[0]), (1, arms[1])):
        d, hx, hy = paths[a]
        part = f'<g transform="scale({side} 1)">' + pa(d, "none", shirt, 17) + el(hx, hy, 10, 10, skin) + "</g>"
        if a in ("eyes", "front"):
            late += part
        else:
            p.append(part)
    if style == "girl" and not coat:
        p.append(pa("M-24 -114H24L42 -42Q0 -32 -42 -42Z", shirt))
    else:
        p.append(pa("M-28 -112Q0 -120 28 -112L%d -44Q0 -38 -%d -44Z" % ((40, 40) if coat else (30, 30)), shirt))
        if coat:
            p += [ln(0, -110, 0, -46, "#d99a1c", 3)] + [el(8, by, 4, 4, "#d99a1c") for by in (-98, -80, -62)]
    p += [el(-43, -158, 8, 10, skin), el(43, -158, 8, 10, skin), el(0, -160, 44, 43, skin)]
    if coat:
        p += [pa("M-52 -158Q-54 -214 0 -216Q54 -214 52 -158Q46 -192 0 -192Q-46 -192 -52 -158Z", shirt)]
    elif style == "girl":
        p += [pa("M-46 -160Q-50 -212 0 -212Q50 -212 46 -160Q36 -186 8 -190Q-24 -188 -46 -160Z", hair)]
    else:
        p += [pa("M-45 -162Q-52 -212 -4 -212Q50 -216 45 -162Q40 -182 28 -188Q4 -176 -28 -188Q-42 -180 -45 -162Z", hair)]
    p += [eyes(16, -160, eye), el(-27, -146, 8, 5, "#ffb3a0"), el(27, -146, 8, 5, "#ffb3a0"), mouth(-143, mth), late]
    return g(x, y, s, *p, flip=flip)


# ---------------------------------------------------------------- animals (feet at 0,0)
def dog(x, y, s=1, c="#c98b4e", d="#8f5a2c", mth="smile", eye="open", flip=False, wet=False):
    p = [pa("M-58 -62Q-92 -74 -88 -106", "none", c, 15), el(-14, -52, 56, 34, c)]
    for lx in (-52, -26, 8, 28):
        p.append(rc(lx, -38, 17, 38, c, 7))
    p += [el(48, -98, 39, 35, c), el(16, -98, 14, 30, d), el(80, -98, 14, 30, d), el(48, -84, 21, 16, "#fbe6cd"),
          el(48, -93, 9, 6.5, INK), '<g transform="translate(48 0)">' + eyes(14, -107, eye, 4.5) + mouth(-82, mth, 8) + "</g>",
          rc(26, -68, 44, 9, "#3f8fd2", 4)]
    if wet:
        p += [pa(f"M{a} {b}q-7 12 0 14q7 -2 0 -14Z", "#6fb1d6") for a, b in ((-60, -18), (-10, -14), (92, -60), (2, -120))]
    return g(x, y, s, *p, flip=flip)


def cat(x, y, s=1, c="#f39a3d", d="#d97a1e", eye="open", mth="smile", pose="sit", flip=False):
    head = [pa("M-36 -118L-34 -164L-8 -142Z", c, c, 5), pa("M36 -118L34 -164L8 -142Z", c, c, 5),
            pa("M-29 -134L-28 -152L-16 -142Z", "#ffc9b8"), pa("M29 -134L28 -152L16 -142Z", "#ffc9b8"), el(0, -112, 43, 36, c),
            ln(0, -145, 0, -132, d, 5), ln(-11, -143, -9, -133, d, 5), ln(11, -143, 9, -133, d, 5), eyes(16, -114, eye),
            pa("M-5 -103H5L0 -97Z", "#e2725b"), mouth(-95, mth, 8)]
    for q in (-1, 1):
        head += [ln(q * 26, -102, q * 52, -108, "#fff3e2", 2.5), ln(q * 26, -97, q * 52, -95, "#fff3e2", 2.5)]
    if pose == "head":
        return g(x, y, s, *head, flip=flip)
    body = [pa("M26 -14Q78 -4 70 -52Q66 -72 80 -78", "none", d, 14), pa("M-34 0Q-44 -86 0 -90Q44 -86 34 0Z", c), el(0, -32, 19, 28, "#fff3e2"),
            el(-18, -6, 15, 8, c), el(18, -6, 15, 8, c), ln(-38, -44, -26, -42, d, 5), ln(38, -44, 26, -42, d, 5)]
    return g(x, y, s, *body, *head, flip=flip)


def bear(x, y, s=1, c="#a9744a", l="#e0b98f", eye="open", mth="smile", arms=("down", "down"), pj=None, head_only=False, flip=False, apron=False):
    head = [el(-34, -190, 17, 17, c), el(34, -190, 17, 17, c), el(-34, -190, 9, 9, l), el(34, -190, 9, 9, l), el(0, -156, 48, 43, c),
            el(0, -142, 22, 17, l), el(0, -150, 8.5, 6, INK), eyes(19, -164, eye), mouth(-140, mth, 8)]
    if head_only:
        return g(x, y, s, *head, flip=flip)
    p = [el(-22, -10, 20, 14, c), el(22, -10, 20, 14, c), el(0, -66, 44, 56, pj or c)]
    if not pj:
        p.append(el(0, -60, 27, 36, l))
    if apron:
        p.append(pa("M-24 -98H24L36 -26Q0 -14 -36 -26Z", "#f2a7a0"))
    paths = {"down": ("M34 -96Q56 -78 52 -54", 51, -52), "up": ("M32 -98Q60 -112 66 -146", 66, -148),
             "out": ("M34 -94Q58 -90 80 -94", 82, -94), "front": ("M34 -94Q46 -70 18 -66", 12, -66)}
    for side, a in ((-1, arms[0]), (1, arms[1])):
        d, hx, hy = paths[a]
        p.append(f'<g transform="scale({side} 1)">' + pa(d, "none", pj or c, 23) + el(hx, hy, 13, 13, c) + "</g>")
    return g(x, y, s, *p, *head, flip=flip)


def bird(x, y, s=1, c="#4c9fe0", flip=False):
    return g(x, y, s, pa("M-30 -24L-62 -34L-52 -14Z", c), el(0, -26, 34, 26, c), el(8, -18, 20, 15, "#fff3e2"),
             pa("M33 -32L52 -25L32 -19Z", "#ffb520"), el(16, -34, 4, 5, INK), pa("M-18 -32Q-2 -38 4 -20Q-14 -8 -18 -32Z", "#2f78b5"),
             ln(-4, -2, -4, 8, "#d98a1e", 4), ln(8, -2, 8, 8, "#d98a1e", 4), flip=flip)


def duck(x, y, s=1, flip=False):
    return g(x, y, s, pa("M-64 -34Q-40 12 10 8Q54 6 50 -34Q10 -16 -20 -32Q-44 -44 -64 -34Z", "#ffe07a"), el(34, -56, 25, 24, "#ffe07a"),
             pa("M56 -58L84 -50L56 -42Z", "#f58a2c"), el(42, -62, 4, 5, INK), pa("M-30 -18Q0 -24 14 -10Q-8 4 -30 -18Z", "#f7c948"), flip=flip)


def frog(x, y, s=1, jump=False, flip=False):
    c, d = "#62b554", "#4b9a40"
    if jump:
        legs = [pa("M-30 -20Q-66 0 -54 34", "none", d, 14), pa("M30 -20Q66 0 54 34", "none", d, 14),
                pa("M-20 -14L-28 18", "none", c, 11), pa("M20 -14L28 18", "none", c, 11)]
    else:
        legs = [el(-38, -14, 24, 16, d), el(38, -14, 24, 16, d), el(-20, -3, 16, 6, c), el(20, -3, 16, 6, c)]
    return g(x, y, s, *legs, el(0, -32, 42, 32, c), el(0, -24, 26, 20, "#d3efb5"), el(-22, -66, 15, 15, c), el(22, -66, 15, 15, c),
             el(-22, -67, 9, 9, "#fff"), el(22, -67, 9, 9, "#fff"), el(-21, -66, 4.5, 5, INK), el(23, -66, 4.5, 5, INK),
             pa("M-24 -44Q0 -26 24 -44", "none", INK, 3.5), flip=flip)


def snail(x, y, s=1, flip=False):
    return g(x, y, s, pa("M-70 0Q-40 -22 30 -18Q44 -52 54 -60Q76 -58 70 -30Q66 0 40 0Z", "#f0cf9c"), el(-8, -44, 40, 38, "#d0785a"),
             pa("M-8 -44q10 -8 12 4q-2 16 -20 12q-16 -12 -4 -28q20 -16 36 2q10 24 -8 38", "none", "#8f4a35", 5),
             ln(58, -56, 54, -78, "#f0cf9c", 4), ln(66, -56, 72, -78, "#f0cf9c", 4), el(54, -80, 5, 5, INK), el(72, -80, 5, 5, INK),
             pa("M58 -32Q64 -26 70 -32", "none", INK, 3), flip=flip)


def owl(x, y, s=1):
    return g(x, y, s, pa("M-38 -104L-36 -134L-14 -116Z", "#8a6a4a"), pa("M38 -104L36 -134L14 -116Z", "#8a6a4a"),
             el(0, -62, 46, 60, "#8a6a4a"), el(0, -42, 28, 34, "#e2c9a3"), el(-19, -88, 20, 20, "#fff3d6"), el(19, -88, 20, 20, "#fff3d6"),
             el(-18, -87, 9, 10, INK), el(18, -87, 9, 10, INK), el(-15, -91, 3, 3, "#fff"), el(21, -91, 3, 3, "#fff"),
             pa("M-7 -76H7L0 -62Z", "#f5a623"), el(-44, -56, 13, 34, "#6f5238"), el(44, -56, 13, 34, "#6f5238"),
             el(-12, -2, 10, 5, "#f5a623"), el(12, -2, 10, 5, "#f5a623"))


def rabbit(x, y, s=1, eye="sleep"):
    c = "#e9e4ee"
    return g(x, y, s, el(34, -32, 60, 34, c), el(92, -38, 15, 15, "#ffffff"), el(-44, -86, 12, 36, c), el(-16, -90, 12, 36, c),
             el(-44, -84, 6, 24, "#f7c4cf"), el(-16, -88, 6, 24, "#f7c4cf"), el(-28, -44, 34, 30, c),
             '<g transform="translate(-28 112)">' + eyes(13, -160, eye, 4) + pa("M-4 -152H4L0 -147Z", "#e58a9b") + mouth(-146, "smile", 6) + "</g>",
             el(0, -6, 18, 8, c))


def fish(x, y, s=1, c="#f58a5c", flip=False):
    return g(x, y, s, pa("M-36 0L-72 -26V26Z", c, c, 6), el(0, 0, 46, 28, c), pa("M-6 -26Q4 -46 20 -24Z", c, c, 5),
             pa("M-2 -16Q-12 0 -2 16", "none", "#ffffff", 4), pa("M18 -4Q24 3 30 -4", "none", INK, 3.5), flip=flip)


def bee(x, y, s=1, flip=False):
    return g(x, y, s, el(-6, -22, 13, 18, "#dff4fb", 'opacity="0.9"'), el(12, -22, 13, 18, "#dff4fb", 'opacity="0.9"'), el(0, 0, 28, 18, "#ffd23f"),
             rc(-10, -16, 7, 32, INK, 3), rc(4, -16, 7, 32, INK, 3), el(20, -3, 3, 4, INK), flip=flip)


def zzz(x, y, c="#ffffff", s=1):
    def z(a, b, q):
        return pa(f"M{a} {b}h{q}l{-q} {q}h{q}", "none", c, q * .22)
    return g(x, y, s, z(0, 0, 18), z(28, -34, 25), z(66, -78, 34))
