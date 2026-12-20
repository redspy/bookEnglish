"""Builds the built-in EPUB 3 books into ../books (needs `pip install fonttools`).

Usage: python tools/build_books.py [--preview DIR]
"""
import html
import os
import re
import sys
import uuid
import xml.dom.minidom as md
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from stories import BOOKS
from tales import TALES
from tales2 import TALES2
from tales3 import TALES3
from tales3_ko import TALES3_KO
from tales4 import TALES4, TALES4_KO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = "Easy English Books"
FACES = {}
for lang, name in (("en", "Andika"), ("ko", "NanumGothic")):
    font = TTFont(os.path.join(ROOT, f"assets/fonts/{name}-Bold.ttf"))
    FACES[lang] = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def text_path(s, cx, y, size, fill, lang="en"):
    """Text as outlines, so that covers do not depend on installed fonts."""
    glyphs, cmap, upm = FACES[lang]
    k = size / upm
    width = sum(glyphs[cmap[ord(c)]].width for c in s) * k
    x, out = cx - width / 2, ""
    for c in s:
        gl = glyphs[cmap[ord(c)]]
        pen = SVGPathPen(glyphs, lambda v: f"{v:.0f}")
        gl.draw(pen)
        if pen.getCommands():
            out += f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}" fill="{fill}"/>'
        x += gl.width * k
    return out


def cover_svg(b):
    if "cover" not in b:  # text-only book: a plain cover with the title
        inner = ""
    else:
        inner = re.sub(r"^<svg[^>]*>|</svg>$", "", b["cover"]())
    korean = b.get("lang") == "ko"
    for size, most in ((76, 7 if korean else 11), (60, 15)):  # long titles are smaller
        lines = [""]
        for w in b["title"].split():
            if len(lines[-1]) + len(w) > most and lines[-1]:
                lines.append("")
            lines[-1] = (lines[-1] + " " + w).strip()
        if len(lines) < 3:
            break
    plain = not inner
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="800" viewBox="0 0 600 800">'
         f'<g transform="translate(-80 250) scale(.95)">{inner}</g>'
         f'<rect x="0" y="0" width="600" height="{800 if plain else 272}" fill="{b["accent"]}"/>')
    y = 150 if len(lines) == 1 else 112
    y += 220 if plain else 0
    for i, l in enumerate(lines):
        s += text_path(l, 300, y + i * 84, size, "#ffffff", b.get("lang", "en"))
    return s + text_path(f"LV.{b.get('level', 1)} · {'한글판' if korean else 'Easy English'}", 300, (248 if len(lines) > 1 else 210) + (220 if plain else 0), 32, "#fff3d6", b.get("lang", "en")) + "</svg>"


XH = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
      'xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">\n<head><meta charset="utf-8"/><title>%s</title>'
      '<link rel="stylesheet" type="text/css" href="style.css"/></head>\n<body>\n%s\n</body>\n</html>\n')
CSS = """body { font-family: Andika, sans-serif; }
section.page { page-break-before: always; break-before: page; }
.pic { text-align: center; margin: 0 0 1em 0; text-indent: 0; }
.pic img { max-width: 100%; }
p.say { text-align: center; text-indent: 0; font-size: 1.25em; margin: 0.2em 0; }
.cover { text-align: center; margin: 0; text-indent: 0; }
"""
BIG = "p.big { text-align: center; text-indent: 0; font-size: 1.6em; margin: 0.4em 0; }\n"  # only for text-only books, so that the other files stay byte-identical


READ = "p.read { text-indent: 0; font-size: 1.1em; margin: 0 0 0.4em 0; }\n"  # level 2: whole paragraphs


def build(b):
    pages, files, e, level = b["pages"], {}, html.escape, b.get("level", 1)
    assert len(pages) == 5 + 5 * level
    name = f"LV.{level} {b['title']}"
    lang = b.get("lang", "en")
    xh = XH.replace('lang="en"', f'lang="{lang}"')
    body = ""
    for i, (title, text, art) in enumerate(pages, 1):
        pic = ""
        if art:
            files[f"images/p{i:02}.svg"] = art()
            pic = f'<p class="pic"><img src="images/p{i:02}.svg" alt="{e(title)}"/></p>\n'
        ps = "\n".join(f'<p class="{"read" if level > 1 else "say" if art else "big"}">{e(t)}</p>' for t in text.split("|"))
        body += (f'<section class="page" id="p{i}">\n{pic}'
                 f'{ps}\n</section>\n')
    files["images/cover.svg"] = cover_svg(b)
    files["cover.xhtml"] = xh % (e(b["title"]), '<p class="cover"><img src="images/cover.svg" alt="Cover"/></p>')
    files["story.xhtml"] = xh % (e(b["title"]), body)
    files["style.css"] = CSS + (READ.replace("1.1em", "1em") if level > 2 else READ if level > 1 else "" if "cover" in b else BIG)
    items = [("cover.xhtml", "표지" if lang == "ko" else "Cover")] + [(f"story.xhtml#p{i}", f"{i}. {p[0]}") for i, p in enumerate(pages, 1)]
    files["nav.xhtml"] = xh % ("Contents", '<nav epub:type="toc"><h1>Contents</h1><ol>'
                               + "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in items) + "</ol></nav>")
    uid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "easy-english/" + b["slug"]))
    files["toc.ncx"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
                        f'<head><meta name="dtb:uid" content="{uid}"/></head><docTitle><text>{e(name)}</text></docTitle><navMap>'
                        + "".join(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{e(t)}</text></navLabel><content src="{h}"/></navPoint>'
                                  for i, (h, t) in enumerate(items, 1)) + "</navMap></ncx>")
    svgs = "".join(f'<item id="img{i}" href="images/p{i:02}.svg" media-type="image/svg+xml"/>' for i, p in enumerate(pages, 1) if p[2])
    files["content.opf"] = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{lang}">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{uid}</dc:identifier><dc:title>{e(name)}</dc:title><dc:creator>{AUTHOR}</dc:creator>
<dc:language>{lang}</dc:language><dc:description>{e(b["desc"])}</dc:description>
<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta><meta name="cover" content="cover-image"/>
</metadata>
<manifest>
<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
<item id="css" href="style.css" media-type="text/css"/>
<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>
<item id="story" href="story.xhtml" media-type="application/xhtml+xml"/>
<item id="cover-image" href="images/cover.svg" media-type="image/svg+xml" properties="cover-image"/>{svgs}
</manifest>
<spine toc="ncx"><itemref idref="cover"/><itemref idref="story"/></spine>
</package>
'''
    out = os.path.join(ROOT, "books", f"lv{level}-{b['slug']}.epub")
    with zipfile.ZipFile(out, "w") as z:
        def add(name, data, method=zipfile.ZIP_DEFLATED):
            zi = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            zi.compress_type = method
            z.writestr(zi, data)
        add("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        add("META-INF/container.xml", '<?xml version="1.0"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        for n, d in files.items():
            add("OEBPS/" + n, d)
    return out, files


if __name__ == "__main__":
    vocab = set()
    for b in BOOKS + TALES + TALES2 + TALES3 + TALES3_KO + TALES4 + TALES4_KO:
        out, files = build(b)
        for n, d in files.items():
            if not n.endswith(".css"):
                md.parseString(d.encode())  # every file must be well-formed
        for t, txt, _ in b["pages"]:
            vocab |= set(re.findall(r"[a-z’]+", (t + " " + txt + " " + b["title"]).lower()))
        if "--preview" in sys.argv:
            d = os.path.join(sys.argv[sys.argv.index("--preview") + 1], b["slug"])
            os.makedirs(d, exist_ok=True)
            for n, s in files.items():
                if n.endswith(".svg"):
                    with open(os.path.join(d, os.path.basename(n)), "w", encoding="utf-8") as f:
                        f.write(s)
        print(os.path.basename(out), os.path.getsize(out))
    print(len(vocab), " ".join(sorted(vocab)))
