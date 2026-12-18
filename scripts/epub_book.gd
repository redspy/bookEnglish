class_name EpubBook
extends RefCounted
## Reads an EPUB 2/3 container: metadata, reading order, table of contents and files.

const FONT_OBFUSCATION := ["http://www.idpf.org/2008/embedding", "http://ns.adobe.com/pdf/enc#RC"]

var error := ""
var title := ""
var author := ""
var language := ""
var description := ""
var spine := PackedStringArray()
var weights := PackedFloat32Array() ## size of every spine file, used to estimate progress
var toc: Array[Dictionary] = [] ## {title, path, frag, level}

var _zip := ZIPReader.new()
var _is_open := false
var _names := {}
var _cover := ""
var _css := {}
var _image_sizes := {}


func open(path: String) -> bool:
	if _zip.open(path) != OK:
		return _fail("EPUB 파일을 열 수 없습니다.")
	_is_open = true
	for f in _zip.get_files():
		_names[f.to_lower()] = f
	if has_file("META-INF/encryption.xml"):
		for t in Markup.tokenize(read_text("META-INF/encryption.xml")):
			if t[1] == "encryptionmethod" and not (t[2].get("algorithm", "") in FONT_OBFUSCATION):
				return _fail("DRM으로 보호된 책은 열 수 없습니다.")
	var opf := ""
	for t in Markup.tokenize(read_text("META-INF/container.xml")):
		if t[1] == "rootfile" and opf.is_empty():
			opf = t[2].get("full-path", "")
	if not has_file(opf):
		opf = ""
		for f in _zip.get_files():
			if f.to_lower().ends_with(".opf"):
				opf = f
				break
	if opf.is_empty():
		return _fail("올바른 EPUB 파일이 아닙니다.")
	_read_package(opf)
	if spine.is_empty():
		return _fail("책 내용을 찾을 수 없습니다.")
	if title.is_empty():
		title = path.get_file().get_basename()
	return true


func close() -> void:
	if _is_open:
		_zip.close()
	_is_open = false


func has_file(path: String) -> bool:
	return not path.is_empty() and _names.has(path.to_lower())


func read_bytes(path: String) -> PackedByteArray:
	return _zip.read_file(_names[path.to_lower()]) if has_file(path) else PackedByteArray()


func read_text(path: String) -> String:
	var b := read_bytes(path)
	if b.size() >= 2 and ((b[0] == 0xFF and b[1] == 0xFE) or (b[0] == 0xFE and b[1] == 0xFF)):
		return b.get_string_from_utf16()
	var head := b.slice(0, 120).get_string_from_ascii().to_lower()
	var at := head.find("encoding=")
	if head.begins_with("<?xml") and at > 0:
		var enc := head.substr(at + 10).get_slice(head.substr(at + 9, 1), 0)
		if not enc in ["utf-8", "utf8", "us-ascii", ""]:
			var s := b.get_string_from_multibyte_char(enc)
			if not s.is_empty():
				return s
	return b.get_string_from_utf8()


func resolve(base_file: String, href: String) -> String:
	var p := href.get_slice("#", 0).uri_decode()
	if p.is_empty():
		return base_file
	if p.begins_with("/"):
		return p.substr(1)
	var dir := base_file.get_base_dir()
	return (p if dir.is_empty() else dir.path_join(p)).simplify_path()


func spine_index(path: String) -> int:
	for i in spine.size():
		if spine[i].to_lower() == path.to_lower():
			return i
	return -1


func load_chapter(index: int) -> Chapter:
	return ChapterParser.new().parse(self, spine[index])


func css(path: String) -> CssRules:
	if not _css.has(path):
		_css[path] = CssRules.new(read_text(path))
	return _css[path]


func cover_path() -> String:
	if has_file(_cover):
		return _cover
	for i in mini(3, spine.size()):
		for t in Markup.tokenize(read_text(spine[i])):
			if t[1] == "img" or t[1] == "image":
				var src: String = t[2].get("src", t[2].get("xlink:href", t[2].get("href", "")))
				var p := resolve(spine[i], src)
				if has_file(p):
					return p
	return ""


## Pixel size of an image without decoding it when the format allows that.
func image_size(path: String) -> Vector2:
	if _image_sizes.has(path):
		return _image_sizes[path]
	var b := read_bytes(path)
	var s := Vector2.ZERO
	if b.size() > 24 and b[0] == 0x89 and b[1] == 0x50:
		s = Vector2(b[18] * 256 + b[19] + b[17] * 65536, b[22] * 256 + b[23] + b[21] * 65536)
	elif b.size() > 4 and b[0] == 0xFF and b[1] == 0xD8:
		var i := 2
		while i + 9 < b.size():
			if b[i] != 0xFF:
				i += 1
				continue
			var m := b[i + 1]
			if m >= 0xC0 and m <= 0xCF and not m in [0xC4, 0xC8, 0xCC]:
				s = Vector2(b[i + 7] * 256 + b[i + 8], b[i + 5] * 256 + b[i + 6])
				break
			i += 1 if m == 0xFF else (2 if m == 0x01 or (m >= 0xD0 and m <= 0xD9) else 2 + b[i + 2] * 256 + b[i + 3])
	if s == Vector2.ZERO:
		var im := load_image(path)
		if im:
			s = im.get_size()
	_image_sizes[path] = s
	return s


## Decodes an image. SVG files are rasterised to about `width` pixels.
func load_image(path: String, width := 0.0) -> Image:
	var b := read_bytes(path)
	if b.size() < 12:
		return null
	var im := Image.new()
	var err := ERR_FILE_UNRECOGNIZED
	if b[0] == 0x89 and b[1] == 0x50:
		err = im.load_png_from_buffer(b)
	elif b[0] == 0xFF and b[1] == 0xD8:
		err = im.load_jpg_from_buffer(b)
	elif b[0] == 0x52 and b[1] == 0x49 and b[8] == 0x57:
		err = im.load_webp_from_buffer(b)
	elif b[0] == 0x42 and b[1] == 0x4D:
		err = im.load_bmp_from_buffer(b)
	elif path.to_lower().ends_with(".svg") or b.slice(0, 400).get_string_from_utf8().contains("<svg"):
		var scale := 1.0
		if width > 0.0:
			scale = clampf(width / maxf(1.0, image_size(path).x), 0.1, 8.0)
		err = im.load_svg_from_buffer(b, scale)
	return im if err == OK and not im.is_empty() else null


func _fail(msg: String) -> bool:
	error = msg
	return false


func _read_package(opf: String) -> void:
	var items := {}
	var nav := ""
	var ncx := ""
	var cover_id := ""
	var refs := PackedStringArray()
	var field := ""
	var meta := {"title": [], "creator": [], "language": [], "description": []}
	var in_meta := false
	for t in Markup.tokenize(read_text(opf)):
		var name: String = t[1]
		var a: Dictionary = t[2]
		match t[0]:
			Markup.TEXT:
				if in_meta and not field.is_empty():
					meta[field][-1] += t[3]
			Markup.CLOSE:
				if name == "metadata":
					in_meta = false
				field = ""
			_:
				if name == "metadata":
					in_meta = true
				elif in_meta and meta.has(name):
					if t[0] == Markup.OPEN:
						field = name
						meta[name].append("")
				elif name == "meta" and a.get("name", "") == "cover":
					cover_id = a.get("content", "")
				elif name == "item":
					var p := resolve(opf, a.get("href", ""))
					items[a.get("id", "")] = p
					var props: PackedStringArray = a.get("properties", "").split(" ")
					if "nav" in props:
						nav = p
					if "cover-image" in props:
						_cover = p
					if a.get("media-type", "") == "application/x-dtbncx+xml":
						ncx = p
				elif name == "itemref":
					refs.append(a.get("idref", ""))
	title = _first(meta.title)
	var people := PackedStringArray()
	for c: String in meta.creator:
		if not c.strip_edges().is_empty():
			people.append(c.strip_edges())
	author = ", ".join(people)
	language = _first(meta.language)
	for t in Markup.tokenize(_first(meta.description)): # descriptions often contain HTML
		description += t[3]
	if _cover.is_empty():
		_cover = items.get(cover_id, "")
	for r in refs:
		var p: String = items.get(r, "")
		if has_file(p):
			spine.append(p)
			weights.append(maxf(1.0, read_bytes(p).size()))
	if has_file(nav):
		_read_nav(nav)
	if toc.is_empty() and has_file(ncx):
		_read_ncx(ncx)
	if toc.is_empty():
		for i in spine.size():
			toc.append({"title": "%d장" % (i + 1), "path": spine[i], "frag": "", "level": 0})


func _first(values: Array) -> String:
	return "" if values.is_empty() else (values[0] as String).strip_edges()


func _add_toc(base: String, label: String, href: String, level: int) -> void:
	var text := " ".join(label.replace("\n", " ").replace("\t", " ").split(" ", false))
	if text.is_empty() or href.is_empty():
		return
	toc.append({"title": text, "path": resolve(base, href), "frag": href.get_slice("#", 1).uri_decode() if href.contains("#") else "", "level": level})


func _read_nav(path: String) -> void:
	var inside := false
	var depth := 0
	var href := ""
	var label := ""
	for t in Markup.tokenize(read_text(path)):
		if t[0] == Markup.TEXT:
			if not href.is_empty():
				label += t[3]
		elif t[1] == "nav":
			if t[0] == Markup.OPEN:
				inside = t[2].get("epub:type", "toc") == "toc" and toc.is_empty()
			else:
				inside = false
		elif inside and t[1] == "ol":
			depth += 1 if t[0] == Markup.OPEN else -1
		elif inside and t[1] == "a":
			if t[0] == Markup.OPEN:
				href = t[2].get("href", "")
				label = ""
			else:
				_add_toc(path, label, href, maxi(0, depth - 1))
				href = ""


func _read_ncx(path: String) -> void:
	var inside := false
	var depth := 0
	var in_text := false
	var label := ""
	for t in Markup.tokenize(read_text(path)):
		match t[1]:
			"navmap":
				inside = t[0] == Markup.OPEN
			"navpoint":
				depth += 1 if t[0] == Markup.OPEN else (-1 if t[0] == Markup.CLOSE else 0)
				label = "" if t[0] == Markup.OPEN else label
			"text":
				in_text = t[0] == Markup.OPEN
			"content":
				if inside and t[0] != Markup.CLOSE:
					_add_toc(path, label, t[2].get("src", ""), maxi(0, depth - 1))
			"":
				if inside and in_text:
					label += t[3]
