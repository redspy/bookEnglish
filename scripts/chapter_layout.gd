class_name ChapterLayout
extends RefCounted
## Breaks a chapter into lines and pages. Work can be spread over several frames with run().


## Everything that influences line breaking.
class Config:
	var fonts: Array[Font] = [] ## regular, bold, italic, bold italic
	var size := 20
	var line_spacing := 1.5
	var paragraph_spacing := 0.5 ## em
	var indent := true
	var justify := true
	var width := 400.0
	var height := 600.0
	var _widths := {}

	func text_width(s: String, font: int, px: int) -> float:
		var cache: Dictionary = _widths.get_or_add(px * 4 + font, {})
		var w: float = cache.get(s, -1.0)
		if w < 0.0:
			w = fonts[font].get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
			cache[s] = w
		return w


class Word:
	var x := 0.0
	var y := 0.0 ## baseline
	var w := 0.0
	var text := ""
	var font := 0
	var size := 0
	var start := 0
	var end := 0
	var line_top := 0.0
	var line_height := 0.0
	var style: Chapter.TextStyle
	var whole := Vector2i.ZERO ## text range of the full word when this is only a part of it
	# only used while breaking lines
	var gap := 0.0 ## white space before the word
	var glued := false ## no line break allowed before the word
	var shift := 0.0

	func text_range() -> Vector2i:
		return whole if whole.y > 0 else Vector2i(start, end)


class Picture:
	var rect: Rect2
	var path := ""
	var rule := false


class Page:
	var words: Array[Word] = []
	var pictures: Array[Picture] = []
	var start := 0
	var end := 0


static var _breakable := RegEx.create_from_string("[\\x{2013}\\x{2014}\\-\\x{3001}-\\x{30FF}\\x{3400}-\\x{9FFF}\\x{FF00}-\\x{FFEF}\\x{20000}-\\x{3FFFF}]")

var pages: Array[Page] = []
var chapter: Chapter
var _book: EpubBook
var _cfg: Config
var _next := 0
var _y := 0.0
var _page: Page


func _init(book: EpubBook, ch: Chapter, cfg: Config) -> void:
	_book = book
	chapter = ch
	_cfg = cfg
	_page = Page.new()
	pages.append(_page)


## Lays out blocks until finished or the time is up. Returns true when finished.
func run(budget_usec := 0) -> bool:
	var t0 := Time.get_ticks_usec()
	while _next < chapter.blocks.size():
		_block(chapter.blocks[_next])
		_next += 1
		if budget_usec > 0 and Time.get_ticks_usec() - t0 > budget_usec:
			return false
	for i in pages.size():
		pages[i].end = pages[i + 1].start if i + 1 < pages.size() else chapter.text.length() + 1
	return true


func page_of(offset: int) -> int:
	var lo := 0
	var hi := pages.size() - 1
	while lo < hi:
		var mid := (lo + hi + 1) / 2
		if pages[mid].start <= offset:
			lo = mid
		else:
			hi = mid - 1
	return lo


func _empty() -> bool:
	return _page.words.is_empty() and _page.pictures.is_empty()


func _new_page(start: int) -> void:
	if _empty():
		_y = 0.0
		return
	_page = Page.new()
	_page.start = start
	pages.append(_page)
	_y = 0.0


func _block(b: Chapter.Block) -> void:
	if b.page_break:
		_new_page(b.start)
	if not _empty():
		if b.top >= 0.0: # negative: continuation after <br>
			_y += maxf(_cfg.paragraph_spacing, b.top) * _cfg.size
	if b.rule:
		_rule(b)
	elif not b.image.is_empty():
		_image(b)
	else:
		_paragraph(b)


func _rule(b: Chapter.Block) -> void:
	var h := _cfg.size * 1.5
	if _y + h > _cfg.height:
		_new_page(b.start)
	var p := Picture.new()
	p.rule = true
	p.rect = Rect2(_cfg.width * 0.3, _y + h / 2.0, _cfg.width * 0.4, 1.0)
	_page.pictures.append(p)
	_y += h


func _image(b: Chapter.Block) -> void:
	var s := _book.image_size(b.image)
	if s.x <= 0.0 or s.y <= 0.0:
		return
	# Wide pictures leave room for text, portrait ones and single pictures may fill the page.
	var alone := chapter.blocks.size() == 1
	var max_h := _cfg.height if alone or s.y > s.x else _cfg.height * 0.58
	if not alone and s.x >= s.y:
		# picture-book pages: shrink the picture so that its text stays on the same page
		var text := _text_height_after(_next)
		if text > 0.0 and text < _cfg.height * 0.68:
			max_h = minf(max_h, _cfg.height - text - 1.0)
	var is_svg := b.image.to_lower().ends_with(".svg")
	var natural := 100.0 if is_svg or s.x > 160.0 else s.x / 160.0
	var k := minf(minf(_cfg.width / s.x, max_h / s.y), natural)
	var size := s * k
	if _y + size.y > _cfg.height + 0.5:
		_new_page(b.start)
	var p := Picture.new()
	p.path = b.image
	p.rect = Rect2(Vector2((_cfg.width - size.x) / 2.0, (_cfg.height - size.y) / 2.0 if alone else _y), size)
	_page.pictures.append(p)
	_y += size.y


## Height of the text between a picture and the next page break, or 0 when it is not a short page.
func _text_height_after(index: int) -> float:
	var part := Chapter.new()
	for i in range(index + 1, chapter.blocks.size()):
		var b := chapter.blocks[i]
		if b.page_break:
			break
		if not b.image.is_empty() or part.blocks.size() >= 8:
			return 0.0
		part.blocks.append(b)
	if part.blocks.is_empty():
		return 0.0
	var tall := Config.new()
	tall.fonts = _cfg.fonts
	tall.size = _cfg.size
	tall.line_spacing = _cfg.line_spacing
	tall.paragraph_spacing = _cfg.paragraph_spacing
	tall.width = _cfg.width
	tall.height = 1e9
	var l := ChapterLayout.new(_book, part, tall)
	l.run()
	return l._y + maxf(_cfg.paragraph_spacing, part.blocks[0].top) * _cfg.size


func _paragraph(b: Chapter.Block) -> void:
	var words := _split(b)
	if words.is_empty():
		return
	var left := minf(b.left * _cfg.size, _cfg.width * 0.35)
	var width := _cfg.width - left - minf(b.right * _cfg.size, _cfg.width * 0.35)
	var align := b.align
	if align.is_empty() or align == "justify" or (align == "left" and b.heading == 0):
		align = "justify" if _cfg.justify and b.heading == 0 else "left"
	var indent := 0.0
	if b.heading == 0 and b.marker.is_empty() and align in ["left", "justify"]:
		if _cfg.indent and (b.first or (b.indent != 0.0 and b.top >= 0.0)):
			indent = _cfg.size * 1.4
	if b.heading > 0: # keep a heading together with the text below it
		var need := _line_height(words[0].size) + _line_height(_cfg.size) * 2.0
		if _y + need > _cfg.height and not _empty():
			_new_page(b.start)
	if not b.marker.is_empty():
		var m := Word.new()
		m.text = b.marker
		m.size = _cfg.size
		m.style = Chapter.TextStyle.new()
		m.w = _cfg.text_width(m.text, 0, m.size)
		m.x = maxf(0.0, left - m.w - _cfg.size * 0.4)
		m.start = b.start
		m.end = b.start
		_break_lines(words, left, width, 0.0, align, m)
		return
	_break_lines(words, left, width, indent, align)


func _break_lines(words: Array[Word], left: float, width: float, indent: float, align: String, marker: Word = null) -> void:
	var first := 0
	var offset := indent
	while first < words.size():
		var used := words[first].w
		var last := first # last word of this line
		var k := first + 1
		var candidate := first
		while k < words.size():
			used += words[k].gap + words[k].w
			if used > width - offset + 0.01:
				break
			k += 1
			if k >= words.size() or not words[k].glued:
				candidate = k - 1
		if k >= words.size():
			last = words.size() - 1
		elif not words[k].glued:
			last = k - 1
		elif candidate > first or not words[first + 1].glued:
			last = candidate
		else:
			last = maxi(first, k - 1) # a glued group wider than the line
		if align == "justify" and last < words.size() - 1:
			last = _fill_line(words, first, last, width - offset)
		_line(words, first, last, left + offset, width - offset, align, last == words.size() - 1, marker)
		marker = null
		first = last + 1
		offset = 0.0


## Korean may be broken between any two syllables. Words stay whole as long as the line looks even;
## if its gaps would become too wide, the start of the next word is moved up. Returns the new last word.
func _fill_line(words: Array[Word], first: int, last: int, width: float) -> int:
	var used := words[first].w
	var gaps := 0
	for i in range(first + 1, last + 1):
		used += words[i].gap + words[i].w
		if not words[i].glued:
			gaps += 1
	if width - used <= _cfg.size * 0.35 * maxi(1, gaps):
		return last
	var best := -1
	var best_length := 0
	for j in range(last + 1, words.size()):
		var w := words[j]
		if j > last + 1 and not w.glued:
			break
		used += w.gap
		for n in range(w.text.length() - 1, 0, -1):
			if _is_hangul(w.text.unicode_at(n - 1)) and _is_hangul(w.text.unicode_at(n)) and used + _cfg.text_width(w.text.left(n), w.font, w.size) <= width:
				best = j
				best_length = n
				break
		used += w.w
		if used > width:
			break
	if best < 0:
		return last
	var head := words[best]
	var tail := Word.new()
	tail.whole = head.text_range()
	head.whole = tail.whole
	tail.text = head.text.substr(best_length)
	tail.font = head.font
	tail.size = head.size
	tail.style = head.style
	tail.shift = head.shift
	tail.start = head.start + best_length
	tail.end = head.end
	tail.w = _cfg.text_width(tail.text, tail.font, tail.size)
	tail.glued = true
	head.text = head.text.left(best_length)
	head.end = tail.start
	head.w = _cfg.text_width(head.text, head.font, head.size)
	words.insert(best + 1, tail)
	return best


func _line(words: Array[Word], first: int, last: int, left: float, width: float, align: String, final: bool, marker: Word) -> void:
	var px := 0
	var total := 0.0
	var gaps := 0
	for i in range(first, last + 1):
		px = maxi(px, words[i].size if words[i].style.shift == 0.0 else _cfg.size)
		total += words[i].w
		if i > first:
			total += words[i].gap
			if not words[i].glued:
				gaps += 1
	var lh := _line_height(px)
	if _y + lh > _cfg.height + 0.5:
		_new_page(words[first].start)
	var extra := 0.0
	var x := left
	match align:
		"center":
			x += (width - total) / 2.0
		"right":
			x += width - total
		"justify":
			# a line with few words before a long one stays ragged instead of getting holes
			if not final and total > width * 0.6 and width - total <= gaps * px * 0.8:
				extra = (width - total) / maxi(1, gaps)
	var font := _cfg.fonts[0]
	var asc := font.get_ascent(px)
	var base := _y + (lh - asc - font.get_descent(px)) / 2.0 + asc
	if marker:
		marker.y = base
		marker.line_top = _y
		marker.line_height = lh
		_page.words.append(marker)
	for i in range(first, last + 1):
		var w := words[i]
		if i > first:
			x += w.gap + (0.0 if w.glued else extra)
		w.x = x
		w.y = base - w.shift
		w.line_top = _y
		w.line_height = lh
		x += w.w
		_page.words.append(w)
	_y += lh


func _line_height(px: int) -> float:
	return (_cfg.fonts[0].get_ascent(px) + _cfg.fonts[0].get_descent(px)) * _cfg.line_spacing * 0.8


func _split(b: Chapter.Block) -> Array[Word]:
	var out: Array[Word] = []
	var at := b.start
	var gap := 0.0
	for r: Array in b.runs:
		var s: String = r[0]
		var st: Chapter.TextStyle = r[1]
		var px := maxi(6, roundi(_cfg.size * st.scale))
		var fi := st.font_index()
		var space := _cfg.text_width(" ", fi, px)
		var plain := _breakable.search(s) == null # most text needs no search for breaks inside words
		var i := 0
		var parts := s.split(" ")
		for p in parts.size():
			if p > 0:
				gap = space
				i += 1
			var t := parts[p]
			if t.is_empty():
				continue
			for piece in _pieces(t, fi, px, plain):
				var w := Word.new()
				w.text = piece
				w.font = fi
				w.size = px
				w.style = st
				w.shift = st.shift * _cfg.size
				w.start = at + i
				w.end = w.start + piece.length()
				w.w = _cfg.text_width(piece, fi, px)
				w.gap = gap
				w.glued = gap == 0.0 and not out.is_empty() and not _can_break(out[-1].text, piece)
				gap = 0.0
				i += piece.length()
				out.append(w)
		at += s.length()
	return out


## Splits a word where a line break is allowed inside it, or where it is too long for a line.
func _pieces(t: String, fi: int, px: int, plain: bool) -> PackedStringArray:
	if plain and _cfg.text_width(t, fi, px) <= _cfg.width * 0.6:
		return PackedStringArray([t])
	var out := PackedStringArray()
	var from := 0
	for i in range(1, t.length()):
		if _can_break(t[i - 1], t[i]):
			out.append(t.substr(from, i - from))
			from = i
	out.append(t.substr(from))
	var limit := _cfg.width * 0.6
	var res := PackedStringArray()
	for p in out:
		while p.length() > 1 and _cfg.text_width(p, fi, px) > limit:
			var n := maxi(1, int(p.length() * limit / _cfg.text_width(p, fi, px)))
			res.append(p.left(n))
			p = p.substr(n)
		res.append(p)
	return res


func _can_break(before: String, after: String) -> bool:
	var a := before.unicode_at(before.length() - 1)
	var b := after.unicode_at(0)
	if a == 0x2014 or ((a == 0x2D or a == 0x2013) and before.length() > 1):
		return _is_letter(b)
	if _is_cjk(a) or _is_cjk(b):
		# no line may start with closing punctuation or end with an opening bracket
		return not after[0] in "、。，．！？：；）」』】〉》”’),.!?:;…ー々" and not before[-1] in "（「『【〈《“‘("
	return false


func _is_letter(c: int) -> bool:
	return (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c >= 0xC0 and c < 0x2000


func _is_hangul(c: int) -> bool:
	return c >= 0xAC00 and c <= 0xD7A3


func _is_cjk(c: int) -> bool:
	return (c >= 0x3001 and c <= 0x30FF) or (c >= 0x3400 and c <= 0x9FFF) or (c >= 0xFF00 and c <= 0xFFEF) or c >= 0x20000
