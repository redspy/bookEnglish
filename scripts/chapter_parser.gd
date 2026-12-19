class_name ChapterParser
extends RefCounted
## Turns an XHTML file into a flat list of styled blocks.

const VOID := ["br", "img", "hr", "meta", "link", "input", "col", "wbr", "area", "base", "source", "param", "embed", "track"]
const SKIP := ["head", "script", "style", "title", "rt", "rp", "template", "audio", "video", "iframe", "object", "math"]
const BLOCKS := ["p", "div", "section", "article", "aside", "header", "footer", "main", "nav", "figure", "figcaption", "h1", "h2", "h3", "h4", "h5", "h6",
	"blockquote", "ul", "ol", "li", "dl", "dt", "dd", "pre", "table", "thead", "tbody", "tfoot", "tr", "body", "html", "center", "address", "caption", "hgroup"]
const HEADING_SCALE := [1.0, 1.6, 1.4, 1.25, 1.12, 1.05, 1.0]


## Inherited state of an open element.
class Frame:
	var tag := ""
	var style := Chapter.TextStyle.new()
	var block := false
	var align := ""
	var indent := -1.0
	var left := 0.0
	var right := 0.0
	var top := 0.0
	var bottom := 0.0
	var heading := 0
	var pre := false
	var hidden := false
	var upper := false
	var list := ""
	var count := 0


var _ch: Chapter
var _book: EpubBook
var _rules: Array[CssRules] = []
var _stack: Array[Frame] = []
var _path: Array = []
var _cur: Chapter.Block
var _parts := PackedStringArray()
var _length := 0 # characters of finished blocks, separators included
var _cur_length := 0
var _space := true # the current block ends in white space
var _break := false
var _top := 0.0
var _marker := ""


func parse(book: EpubBook, path: String) -> Chapter:
	_ch = Chapter.new()
	_ch.path = path
	_book = book
	_stack = [Frame.new()]
	_path = [["", [], ""]]
	var skip := 0
	var skip_tag := ""
	var in_style := false
	for t: Array in Markup.tokenize(book.read_text(path)):
		var kind: int = t[0]
		var tag: String = t[1]
		if in_style:
			if kind == Markup.TEXT:
				_rules.append(CssRules.new(t[3]))
			in_style = false
		if tag == "link" and kind != Markup.CLOSE and "stylesheet" in t[2].get("rel", "").to_lower():
			var css := book.resolve(path, t[2].get("href", ""))
			if book.has_file(css):
				_rules.append(book.css(css))
		if tag == "style" and kind == Markup.OPEN:
			in_style = true
		if skip > 0:
			if tag == skip_tag:
				skip += 1 if kind == Markup.OPEN else (-1 if kind == Markup.CLOSE else 0)
			continue
		if kind == Markup.OPEN and tag in SKIP:
			skip = 1
			skip_tag = tag
			continue
		match kind:
			Markup.TEXT:
				_text(t[3])
			Markup.OPEN:
				if tag in VOID:
					_void(tag, t[2])
				else:
					_open(tag, t[2])
			Markup.EMPTY:
				if tag in VOID or tag == "image":
					_void(tag, t[2])
				else:
					_open(tag, t[2])
					_close(tag)
			Markup.CLOSE:
				_close(tag)
	_finish()
	_mark_first()
	_ch.text = "\n".join(_parts)
	return _ch


func _open(tag: String, a: Dictionary) -> void:
	if tag == "image":
		_void(tag, a)
		return
	var parent: Frame = _stack[-1]
	var f := Frame.new()
	f.tag = tag
	f.align = parent.align
	f.indent = parent.indent
	f.left = parent.left
	f.right = parent.right
	f.pre = parent.pre
	f.hidden = parent.hidden
	f.upper = parent.upper
	f.heading = parent.heading
	var ps := parent.style
	var s := f.style
	s.bold = ps.bold
	s.italic = ps.italic
	s.underline = ps.underline
	s.strike = ps.strike
	s.scale = ps.scale
	s.shift = ps.shift
	s.link = ps.link
	f.block = tag in BLOCKS
	match tag:
		"b", "strong", "th", "dt":
			s.bold = true
		"i", "em", "cite", "dfn", "var", "address":
			s.italic = true
		"u", "ins":
			s.underline = true
		"s", "del", "strike":
			s.strike = true
		"small":
			s.scale *= 0.85
		"big":
			s.scale *= 1.2
		"sup":
			s.scale *= 0.7
			s.shift = 0.4
		"sub":
			s.scale *= 0.7
			s.shift = -0.15
		"center":
			f.align = "center"
		"a":
			s.link = a.get("href", "")
		"blockquote", "dd":
			f.left += 1.5
			f.right += 1.5 if tag == "blockquote" else 0.0
			f.top = 0.4
			f.bottom = 0.4
		"pre":
			f.pre = true
			f.align = "left"
			f.indent = 0.0
		"ul", "ol":
			f.left += 1.4
			f.list = tag
			f.indent = 0.0
			f.count = int(a.get("start", "1")) - 1
		"figcaption", "caption":
			f.align = "center"
			s.scale *= 0.88
		"h1", "h2", "h3", "h4", "h5", "h6":
			f.heading = int(tag.substr(1))
			s.bold = true
			s.scale = HEADING_SCALE[f.heading]
			f.align = "left" if f.heading > 2 else "center"
			f.top = 0.8
			f.bottom = 0.6
	var classes: PackedStringArray = (a.get("class", "") as String).to_lower().split(" ", false)
	var id: String = a.get("id", a.get("name", "") if tag == "a" else "")
	_path.append([tag, classes, id.to_lower()])
	var found := []
	for r in _rules:
		r.collect(_path, found)
	found.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for d: Array in found:
		_apply(f, parent, d[1])
	if a.has("style"):
		_apply(f, parent, CssRules.parse_declarations(a.style))
	if a.has("align") and f.block:
		f.align = a.align.to_lower()
	if a.has("hidden"):
		f.hidden = true
	if f.block:
		_finish()
		_top = maxf(_top, f.top)
	elif tag == "td" or tag == "th":
		if _cur:
			_append("  ", f)
	if not id.is_empty() and not _ch.anchors.has(id):
		_ch.anchors[id] = _length + _cur_length
	_stack.append(f)
	if tag == "li":
		_marker = "•"
		for k in range(_stack.size() - 2, -1, -1):
			if not _stack[k].list.is_empty():
				if _stack[k].list == "ol":
					_stack[k].count += 1
					_marker = "%d." % _stack[k].count
				break


func _close(tag: String) -> void:
	var at := -1
	for k in range(_stack.size() - 1, 0, -1):
		if _stack[k].tag == tag:
			at = k
			break
	if at < 0:
		return
	while _stack.size() > at:
		var f: Frame = _stack[-1]
		if f.block:
			_finish()
			_top = maxf(_top, f.bottom)
			if f.tag == "li":
				_marker = ""
		_stack.pop_back()
		_path.pop_back()


func _void(tag: String, a: Dictionary) -> void:
	var f: Frame = _stack[-1]
	if f.hidden:
		return
	match tag:
		"br":
			# a line break simply starts a new block without paragraph spacing or indent
			if _cur:
				_finish()
				_top = -1.0
			else:
				_top = maxf(_top, 0.0) + 0.8
		"hr":
			_finish()
			var b := _begin(f)
			b.rule = true
			_finish()
		"img", "image":
			var src: String = a.get("src", a.get("xlink:href", a.get("href", "")))
			var p := _book.resolve(_ch.path, src)
			if not src.is_empty() and _book.has_file(p):
				_finish()
				var b := _begin(f)
				b.image = p
				_finish()


func _text(s: String) -> void:
	var f: Frame = _stack[-1]
	if f.hidden or s.is_empty():
		return
	if f.pre:
		var lines := s.replace("\r", "").replace("\t", "    ").split("\n")
		for i in lines.size():
			if i > 0:
				_finish()
				_top = maxf(_top, 0.0) + 0.8 if lines[i].strip_edges().is_empty() else -1.0
			if not lines[i].strip_edges().is_empty():
				_append(lines[i].replace(" ", "\u00a0"), f)
		return
	# collapse white space, but keep non-breaking spaces
	var words := s.replace("\n", " ").replace("\t", " ").replace("\r", " ").split(" ", false)
	var lead := s.unicode_at(0) <= 32
	var trail := s.unicode_at(s.length() - 1) <= 32
	if words.is_empty():
		if _cur and not _space:
			_append(" ", f)
			_space = true
		return
	var out := " ".join(words)
	if lead and _cur and not _space:
		out = " " + out
	if trail:
		out += " "
	if f.upper:
		out = out.to_upper()
	_append(out, f)
	_space = trail


## Many books leave the first paragraph below a title without an indent. In a chapter whose other
## paragraphs are indented the reader expects one there as well.
func _mark_first() -> void:
	var indented := false
	for b in _ch.blocks:
		indented = indented or (b.indent != 0.0 and b.top >= 0.0 and _is_prose(b))
	if not indented:
		return
	for i in range(1, _ch.blocks.size()):
		_ch.blocks[i].first = _is_prose(_ch.blocks[i]) and _is_title(_ch.blocks[i - 1])


func _is_prose(b: Chapter.Block) -> bool:
	return b.image.is_empty() and not b.rule and not b.pre and b.marker.is_empty() and not b.align in ["center", "right"] and not _is_title(b)


## A heading, or a short line that is set entirely in bold or large letters.
func _is_title(b: Chapter.Block) -> bool:
	if b.heading > 0:
		return true
	if not b.image.is_empty() or b.rule or b.pre or not b.marker.is_empty():
		return false
	var length := 0
	for r: Array in b.runs:
		length += (r[0] as String).length()
		if not (r[0] as String).strip_edges().is_empty() and not r[1].bold and r[1].scale < 1.15:
			return false
	return length > 0 and length <= 80


func _append(s: String, f: Frame) -> void:
	if _cur == null:
		_begin(f)
	_cur.runs.append([s, f.style])
	_cur_length += s.length()
	_space = false


func _begin(f: Frame) -> Chapter.Block:
	_cur = Chapter.Block.new()
	_cur.start = _length
	_cur.align = f.align
	_cur.indent = f.indent
	_cur.pre = f.pre
	_cur.left = f.left
	_cur.right = f.right
	_cur.heading = f.heading
	_cur.top = _top
	_cur.page_break = _break
	_cur.marker = _marker
	_marker = ""
	_top = 0.0
	_break = false
	_cur_length = 0
	_space = true
	return _cur


func _finish() -> void:
	if _cur == null:
		return
	var b := _cur
	_cur = null
	_space = true
	if b.image.is_empty() and not b.rule:
		# drop the trailing space of the last run
		var last: Array = b.runs[-1]
		last[0] = (last[0] as String).rstrip(" ")
		if last[0].is_empty():
			b.runs.pop_back()
		if b.runs.is_empty():
			_cur_length = 0
			_top = maxf(_top, b.top)
			_break = _break or b.page_break
			return
		var s := ""
		for r: Array in b.runs:
			s += r[0]
		_parts.append(s)
		_length += s.length() + 1
	else:
		_parts.append(Chapter.OBJECT)
		_length += 2
	_cur_length = 0
	_ch.blocks.append(b)


func _apply(f: Frame, parent: Frame, d: Dictionary) -> void:
	for key: String in d:
		var v: String = d[key]
		match key:
			"text-align":
				if v in ["left", "right", "center", "justify"]:
					f.align = v
				elif v == "start":
					f.align = "left"
			"text-indent":
				f.indent = maxf(0.0, _em(v))
			"font-weight":
				f.style.bold = v == "bold" or v == "bolder" or (v.is_valid_int() and int(v) >= 600)
			"font-style":
				f.style.italic = v == "italic" or v == "oblique"
			"font-size":
				f.style.scale = clampf(_font_scale(v, parent.style.scale), 0.6, 2.4)
			"text-decoration":
				f.style.underline = v.contains("underline")
				f.style.strike = v.contains("line-through")
			"text-transform":
				f.upper = v == "uppercase"
			"vertical-align":
				if v == "super":
					f.style.shift = 0.4
				elif v == "sub":
					f.style.shift = -0.15
			"white-space":
				f.pre = v.begins_with("pre") and v != "pre-line"
			"display":
				if v == "none":
					f.hidden = true
				elif v == "block":
					f.block = true
			"page-break-before", "break-before":
				if v in ["always", "page", "left", "right", "recto", "verso"]:
					_finish()
					_break = true
			"margin":
				var m := v.split(" ", false)
				if not m.is_empty() and f.block:
					f.top = clampf(_em(m[0]), 0.0, 3.0)
					f.bottom = clampf(_em(m[2 if m.size() > 2 else 0]), 0.0, 3.0)
					var side := m[1 if m.size() > 1 else 0]
					_side_margins(f, parent, m[3] if m.size() > 3 else side, side)
			"margin-top":
				f.top = clampf(_em(v), 0.0, 3.0)
			"margin-bottom":
				f.bottom = clampf(_em(v), 0.0, 3.0)
			"margin-left":
				_side_margins(f, parent, v, "")
			"margin-right":
				_side_margins(f, parent, "", v)


## Side margins of the whole page are left to the reader's own margin setting.
func _side_margins(f: Frame, parent: Frame, left: String, right: String) -> void:
	if f.tag in ["html", "body"]:
		return
	if not left.is_empty():
		# list bullets need their room even when the style sheet removes the margin
		f.left = parent.left + (1.4 if not f.list.is_empty() else 0.0) + clampf(_em(left), 0.0, 4.0)
	if not right.is_empty():
		f.right = parent.right + clampf(_em(right), 0.0, 4.0)


func _em(v: String) -> float:
	if v.ends_with("em"):
		return _number(v)
	if v.ends_with("px"):
		return _number(v) / 16.0
	if v.ends_with("pt"):
		return _number(v) / 12.0
	if v.ends_with("%"):
		return _number(v) / 100.0 * 22.0
	return 0.0


func _font_scale(v: String, inherited: float) -> float:
	const NAMED := {"xx-small": 0.6, "x-small": 0.7, "small": 0.85, "medium": 1.0, "large": 1.2, "x-large": 1.5, "xx-large": 1.9}
	if NAMED.has(v):
		return NAMED[v]
	if v == "smaller":
		return inherited * 0.85
	if v == "larger":
		return inherited * 1.2
	if v.ends_with("rem"):
		return _number(v)
	if v.ends_with("em"):
		return inherited * _number(v)
	if v.ends_with("%"):
		return inherited * _number(v) / 100.0
	if v.ends_with("px"):
		return _number(v) / 16.0
	if v.ends_with("pt"):
		return _number(v) / 12.0
	return inherited


## "1.25em" must not reach to_float(), which would read the "e" as an exponent.
func _number(v: String) -> float:
	return v.rstrip("abcdefghijklmnopqrstuvwxyz% ").to_float()
