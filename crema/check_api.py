"""Usage: python check_api.py API_VERSIONS_XML LEVEL CLASSES_DEX
Fails when the app uses a class, method or field that came after Android API LEVEL."""
import struct, sys
import xml.etree.ElementTree as ET

known, parents = {}, {}
for c in ET.parse(sys.argv[1]).getroot().iter("class"):
    name, since = c.get("name"), int(c.get("since", "1").split(".")[0])
    known[name] = since
    parents[name] = [(p.get("name"), int(p.get("since", str(since)).split(".")[0])) for p in c if p.tag in ("extends", "implements") and not p.get("removed")]
    for m in c:
        if m.tag in ("method", "field"):
            known[name + "." + m.get("name")] = int(m.get("since", str(since)).split(".")[0])
level = int(sys.argv[2])
d = open(sys.argv[3], "rb").read()
strings_at, types_n, types_at, protos_n, protos_at, fields_n, fields_at, methods_n, methods_at, classes_n, classes_at = struct.unpack_from("<I" + "II" * 5, d, 0x3C)


def leb(p):
    r = s = 0
    while True:
        b = d[p]
        p += 1
        r |= (b & 127) << s
        s += 7
        if b < 128:
            return r, p


def string(i):
    p = leb(struct.unpack_from("<I", d, strings_at + 4 * i)[0])[1]
    return d[p:d.index(0, p)].decode("utf-8", "replace")


def type_(i):
    return string(struct.unpack_from("<I", d, types_at + 4 * i)[0])


def proto(i):
    _, ret, p = struct.unpack_from("<3I", d, protos_at + 12 * i)
    n = struct.unpack_from("<I", d, p)[0] if p else 0
    return "(" + "".join(type_(x) for x in struct.unpack_from("<%dH" % n, d, p + 4)) + ")" + type_(ret) if n else "()" + type_(ret)


def since(cls, member):
    """Level at which the member can be used through the class, 0 when it is unknown."""
    best = [known[cls + "." + member]] if cls + "." + member in known else []
    best += [max(s, v) for p, s in parents.get(cls, []) for v in [since(p, member)] if v]
    return min(best) if best else 0


bad = set()
for i in range(types_n):
    t = type_(i).lstrip("[")
    if t.startswith("L") and known.get(t[1:-1], 0) > level:
        bad.add("%s needs API %d" % (t[1:-1], known[t[1:-1]]))
for n, at, sig in ((methods_n, methods_at, proto), (fields_n, fields_at, None)):
    for i in range(n):
        c, p, name = struct.unpack_from("<HHI", d, at + 8 * i)
        cls = type_(c)[1:-1]
        v = since(cls, string(name) + (sig(p) if sig else ""))
        if v > level:
            bad.add("%s.%s needs API %d" % (cls, string(name), v))
print("\n".join(sorted(bad)) or "nothing newer than API %d is used" % level)
sys.exit(bool(bad))
