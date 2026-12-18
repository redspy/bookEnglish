class_name Markup
extends RefCounted
## Small forgiving tokenizer for the XML and XHTML found in EPUB files.

enum { TEXT, OPEN, CLOSE, EMPTY }

const ENTITIES := {
	"amp": "&", "lt": "<", "gt": ">", "quot": "\"", "apos": "'", "nbsp": "\u00a0", "shy": "", "ndash": "–", "mdash": "—",
	"lsquo": "‘", "rsquo": "’", "sbquo": "‚", "ldquo": "“", "rdquo": "”", "bdquo": "„", "hellip": "…", "bull": "•", "middot": "·",
	"copy": "©", "reg": "®", "trade": "™", "deg": "°", "times": "×", "divide": "÷", "frac12": "½", "frac14": "¼", "frac34": "¾",
	"laquo": "«", "raquo": "»", "lsaquo": "‹", "rsaquo": "›", "sect": "§", "para": "¶", "dagger": "†", "Dagger": "‡", "euro": "€",
	"pound": "£", "yen": "¥", "cent": "¢", "ensp": " ", "emsp": " ", "thinsp": " ", "zwnj": "", "zwj": "", "larr": "←", "rarr": "→",
	"agrave": "à", "aacute": "á", "acirc": "â", "atilde": "ã", "auml": "ä", "aring": "å", "aelig": "æ", "ccedil": "ç", "egrave": "è",
	"eacute": "é", "ecirc": "ê", "euml": "ë", "igrave": "ì", "iacute": "í", "icirc": "î", "iuml": "ï", "ntilde": "ñ", "ograve": "ò",
	"oacute": "ó", "ocirc": "ô", "otilde": "õ", "ouml": "ö", "oslash": "ø", "ugrave": "ù", "uacute": "ú", "ucirc": "û", "uuml": "ü",
	"szlig": "ß", "oelig": "œ", "Agrave": "À", "Aacute": "Á", "Auml": "Ä", "AElig": "Æ", "Ccedil": "Ç", "Egrave": "È", "Eacute": "É",
	"Ntilde": "Ñ", "Oacute": "Ó", "Ouml": "Ö", "Uuml": "Ü", "OElig": "Œ",
}

static var _attr_re := RegEx.create_from_string("([^\\s=/>\"']+)\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s\"'>]+))")


## Returns an array of [kind, name, attributes, text].
static func tokenize(src: String) -> Array:
	var out := []
	var i := 0
	var n := src.length()
	while i < n:
		var lt := src.find("<", i)
		if lt < 0:
			lt = n
		if lt > i:
			out.append([TEXT, "", {}, decode(src.substr(i, lt - i))])
		if lt >= n:
			break
		if src.substr(lt, 4) == "<!--":
			var e := src.find("-->", lt + 4)
			i = n if e < 0 else e + 3
			continue
		if src.substr(lt, 9) == "<![CDATA[":
			var e := src.find("]]>", lt)
			if e < 0:
				e = n
			out.append([TEXT, "", {}, src.substr(lt + 9, e - lt - 9)])
			i = e + 3
			continue
		var next := src.substr(lt + 1, 1)
		if next == "!" or next == "?":
			var e := src.find(">", lt)
			if next == "!" and e >= 0: # a DOCTYPE may hold an internal subset
				var sub := src.find("[", lt)
				if sub >= 0 and sub < e:
					var close := src.find("]", sub)
					e = src.find(">", close) if close >= 0 else -1
			i = n if e < 0 else e + 1
			continue
		var gt := _tag_end(src, lt + 1)
		if gt < 0:
			break
		var body := src.substr(lt + 1, gt - lt - 1)
		i = gt + 1
		if body.begins_with("/"):
			out.append([CLOSE, _local(body.substr(1).strip_edges()), {}, ""])
			continue
		var empty := body.ends_with("/")
		if empty:
			body = body.left(-1)
		var cut := 0
		while cut < body.length() and body.unicode_at(cut) > 32:
			cut += 1
		if cut == 0: # a stray "<" in the text
			out.append([TEXT, "", {}, "<" + decode(body) + ">"])
			continue
		var attrs := {}
		if cut < body.length():
			for m in _attr_re.search_all(body, cut):
				attrs[m.get_string(1).to_lower()] = decode(m.get_string(2) + m.get_string(3) + m.get_string(4))
		out.append([EMPTY if empty else OPEN, _local(body.left(cut)), attrs, ""])
	return out


static func decode(s: String) -> String:
	var amp := s.find("&")
	if amp < 0:
		return s
	var parts := PackedStringArray()
	var i := 0
	while amp >= 0:
		parts.append(s.substr(i, amp - i))
		var semi := s.find(";", amp)
		var done := false
		if semi > amp + 1 and semi - amp <= 10:
			var name := s.substr(amp + 1, semi - amp - 1)
			if name.begins_with("#"):
				var code := name.substr(2).hex_to_int() if name.substr(1, 1).to_lower() == "x" else name.substr(1).to_int()
				if code > 0 and code <= 0x10FFFF and not (code >= 0xD800 and code < 0xE000):
					parts.append(String.chr(code))
					done = true
			elif ENTITIES.has(name):
				parts.append(ENTITIES[name])
				done = true
		if done:
			i = semi + 1
		else:
			parts.append("&")
			i = amp + 1
		amp = s.find("&", i)
	parts.append(s.substr(i))
	return "".join(parts)


static func _local(name: String) -> String:
	return name.get_slice(":", name.get_slice_count(":") - 1).to_lower()


static func _tag_end(src: String, from: int) -> int:
	var gt := src.find(">", from)
	if gt < 0:
		return -1
	# ">" is legal inside quoted attribute values
	while gt >= 0:
		var body := src.substr(from, gt - from)
		if body.count("\"") % 2 == 0 or body.length() > 4000:
			return gt
		gt = src.find(">", gt + 1)
	return src.find(">", from)
