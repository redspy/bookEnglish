"""Creates awkward EPUB files for the tests.  Usage: python tests/make_fixtures.py OUT_DIR"""
import os, random, struct, sys, zipfile, zlib

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
CONTAINER = '<?xml version="1.0"?><container><rootfiles><rootfile full-path="%s"/></rootfiles></container>'


def png(w, h):
    raw = b"".join(b"\0" + bytes((x * 255 // w, y * 255 // h, 140)[c] for x in range(w) for c in range(3)) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def write(name, files):
    with zipfile.ZipFile(os.path.join(out, name), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        for n, d in files.items():
            z.writestr(n, d)


rnd = random.Random(1)
WORDS = "the a house river morning walked quietly under great old stone bridge and then she said nothing while rain fell over extraordinary mountains well-known".split()


def para():
    return " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(30, 120))).capitalize() + "."


def novel():
    n, f = 25, {}
    for i in range(1, n + 1):
        f[f"OPS/text/ch {i}.html"] = (f'<html><head><title>x</title><link rel="stylesheet" href="../s.css"/></head><body><h2 id="top">Chapter {i}</h2>'
                                      + "".join(f"<p>{para()}</p>" for _ in range(60)) + "</body></html>")
    special = '''<?xml version="1.0"?><!DOCTYPE html PUBLIC "x" "y" [<!ENTITY z "q">]><html><head><style>.hid{display:none} .c{text-align:center}</style></head><body>
<h1>Special &amp; caf&eacute;</h1><p class="c">Centered&nbsp;text</p><p>One <b>bold</b>, <i>ital</i>ic, <b><i>both</i></b>.<a id="n1r" href="#fn1"><sup>1</sup></a> A &#8220;quote&#x201D;.</p>
<!-- comment <p>no</p> --><p class="hid">HIDDEN</p><script>var a = "<p>SCRIPT</p>";</script><ul><li>first</li><li>second</li></ul><ol><li>uno</li><li>dos</li></ol>
<p>한국어 문장도 잘 보여야 합니다. 띄어쓰기에서 줄이 바뀝니다.</p><p>日本語の文章は、どこでも改行できます。</p><blockquote><p>quoted</p></blockquote><hr/><p>line one<br/>line two</p>
<img src="../img/a%20b.png" alt="2 > 1"/><p>''' + "x" * 400 + '''</p><p>unclosed <b>tag<p>next</p><p id="fn1">Footnote text.</p></body></html>'''
    f["OPS/text/special.html"] = special
    f["OPS/text/margins.html"] = ('<html><head><style>body { margin: 0 2em 0 3em } .in { margin: 0 1em } .one { margin-right: 2em } ul { margin: 0 }</style></head><body>'
                                  f'<p>{para()}</p><div class="in"><p>{para()}</p></div><p class="one">{para()}</p><ul><li>item</li></ul></body></html>')
    f["OPS/text/titles.html"] = ('<html><head><style>p { text-indent: 1em } .no, pre, .sub { text-indent: 0 } .sub { font-weight: bold } .mid { text-align: center; text-indent: 0 }</style></head><body>'
                                 '<h2>Title</h2><p class="no">A first.</p><p>B next.</p><p class="no">C plain.</p><p class="sub">Small title</p><p class="no">D first.</p>'
                                 '<p><b>Line title</b><br/>E first.<br/>F line.</p><h3>Verse</h3><p class="mid">G middle.</p><h3>Code</h3><pre>H code</pre><h3>List</h3><ul><li>I item</li></ul></body></html>')
    f["OPS/text/flat.html"] = '<html><head><style>p { text-indent: 0 }</style></head><body><h2>Title</h2><p>A first.</p><p>B next.</p></body></html>'
    f["OPS/text/empty.html"] = "<html><body></body></html>"
    f["OPS/img/a b.png"] = png(400, 300)
    f["OPS/s.css"] = "/* c */ @import 'x'; p { text-indent: 1em } @media print { p { display:none } } h2 { text-align: center; page-break-before: always }"
    ids = [f"ch {i}.html" for i in range(1, n + 1)]
    order = ["empty.html", "special.html"] + ids + ["margins.html", "titles.html", "flat.html"]
    f["OPS/c.opf"] = ('<package xmlns:opf="o" version="2.0"><metadata xmlns:dc="d"><dc:title>Long &amp; Winding</dc:title><dc:creator>A. Writer</dc:creator><dc:creator>B. Writer</dc:creator><dc:language>en</dc:language>'
                      '<dc:description>&lt;p&gt;A &lt;b&gt;test&lt;/b&gt;&lt;/p&gt;</dc:description><meta name="cover" content="cv"/></metadata><manifest><item id="ncx" href="t.ncx" media-type="application/x-dtbncx+xml"/><item id="cv" href="img/a%20b.png" media-type="image/png"/>'
                      + "".join(f'<item id="i{k}" href="text/{h.replace(" ", "%20")}" media-type="application/xhtml+xml"/>' for k, h in enumerate(order)) + '</manifest><spine toc="ncx">' + "".join(f'<itemref idref="i{k}"/>' for k in range(len(order))) + "</spine></package>")
    f["OPS/t.ncx"] = ("<ncx><navMap><navPoint><navLabel><text>Part One</text></navLabel><content src='text/special.html'/>"
                      + "".join(f"<navPoint><navLabel><text>Chapter {i}</text></navLabel><content src='text/ch%20{i}.html#top'/></navPoint>" for i in range(1, n + 1)) + "</navPoint></navMap></ncx>")
    f["META-INF/container.xml"] = CONTAINER % "OPS/c.opf"
    return f


def korean():
    r = random.Random(2)
    words = "그날 아침 크리스토퍼스는 도서관에서 오래된 지도를 펼쳐놓고 샌프란시스코까지의 거리를 한 번 더 재어 보았다. 친구들은 프로그래밍대회를 준비하느라 <small>Open</small>컨테스트에는 관심이 없었고, 바람은 “천천히” 불었다.".split()
    ps = "".join("<p>" + " ".join(r.choice(words) for _ in range(r.randint(20, 60))) + "</p>" for _ in range(40))
    return {"META-INF/container.xml": CONTAINER % "c.opf", "a.html": "<html><body>" + ps + "</body></html>",
            "c.opf": '<package version="2.0"><metadata xmlns:dc="d"><dc:title>한국어 책</dc:title><dc:language>ko</dc:language></metadata><manifest><item id="a" href="a.html" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="a"/></spine></package>'}


if __name__ == "__main__":
    write("korean.epub", korean())
    write("novel.epub", novel())
    d = novel()
    d["META-INF/encryption.xml"] = '<encryption><enc:EncryptedData><enc:EncryptionMethod Algorithm="http://www.w3.org/2001/04/xmlenc#aes128-cbc"/></enc:EncryptedData></encryption>'
    write("drm.epub", d)
    write("nobook.epub", {"a.txt": "x"})
    with open(os.path.join(out, "broken.epub"), "wb") as fh:
        fh.write(b"not a zip at all" * 20)
