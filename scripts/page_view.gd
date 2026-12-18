class_name PageView
extends Control
## Paints one or two pages of a chapter.


## What a spread shows. `layout` is null outside the book.
class Spread:
	var chapter := 0
	var page := 0 ## index of the left page
	var layout: ChapterLayout
	var columns := 1
	var title := ""
	var footer_left := ""
	var footer_right := ""
	var progress := 0.0
	var bookmarked := false


## Page geometry shared by the reader and the painter.
class Metrics:
	var size := Vector2(400, 600)
	var columns := 1
	var left := 24.0
	var right := 24.0
	var top := 44.0
	var bottom := 40.0
	var head_y := 18.0 ## top of the header line
	var foot_y := 584.0 ## baseline of the footer line

	func column_width() -> float:
		return size.x / columns

	func text_rect(column: int) -> Rect2:
		return Rect2(column * column_width() + left, top, column_width() - left - right, size.y - top - bottom)


var spread: Spread
var metrics := Metrics.new()
var fonts: Array[Font] = []
var get_texture: Callable ## path, width -> Texture2D
var highlights: Array = [] ## highlights of the current book
var marks: Array = [] ## temporary marks: [chapter, start, end, colour]


func _draw() -> void:
	var bg := ReadingTheme.bg()
	var fg := ReadingTheme.fg()
	var dark := ReadingTheme.is_dark()
	draw_rect(Rect2(Vector2.ZERO, size), bg)
	if spread == null or spread.layout == null:
		return
	if metrics.columns == 2:
		_gutter(dark)
	var small := fonts[0]
	var dim := Color(fg, 0.55)
	for c in metrics.columns:
		var i := spread.page + c
		if i >= spread.layout.pages.size():
			break
		var area := metrics.text_rect(c)
		_page(spread.layout.pages[i], area, fg, bg, dark)
	if not Store.setting("status_bar"):
		_ribbon()
		return
	var first := metrics.text_rect(0)
	var last := metrics.text_rect(metrics.columns - 1)
	var head := TextLine.new()
	head.add_string(spread.title, small, 12)
	head.width = first.size.x * 0.85
	head.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	head.draw(get_canvas_item(), Vector2(first.position.x, metrics.head_y), dim)
	var y := metrics.foot_y
	draw_string(small, Vector2(first.position.x, y), spread.footer_left, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, dim)
	draw_string(small, Vector2(last.position.x, y), spread.footer_right, HORIZONTAL_ALIGNMENT_RIGHT, last.size.x, 12, dim)
	draw_rect(Rect2(0, size.y - 3.0, size.x, 3.0), Color(fg, 0.08))
	draw_rect(Rect2(0, size.y - 3.0, size.x * spread.progress, 3.0), Color(fg, 0.35))
	_ribbon()


func _ribbon() -> void:
	if spread.bookmarked:
		var x := size.x - 40.0
		var tip := metrics.head_y + 20.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 18, 0), Vector2(x + 18, tip), Vector2(x + 9, tip - 8), Vector2(x, tip)]), Color("e2574c"))


func _gutter(dark: bool) -> void:
	var mid := size.x / 2.0
	var w := 34.0
	var shade := Color(0, 0, 0, 0.35 if dark else 0.13)
	var clear := Color(0, 0, 0, 0)
	for side: float in [-1.0, 1.0]:
		var edge := mid + side * w
		draw_polygon(PackedVector2Array([Vector2(mid, 0), Vector2(edge, 0), Vector2(edge, size.y), Vector2(mid, size.y)]), PackedColorArray([shade, clear, clear, shade]))


func _page(page: ChapterLayout.Page, area: Rect2, fg: Color, bg: Color, dark: bool) -> void:
	for h: Dictionary in highlights:
		if int(h.chapter) == spread.chapter:
			var color := Color(h.color)
			_mark(page, area, int(h.start), int(h.end), Color(color, 0.38 if dark else 0.6), not (h.note as String).is_empty())
	for m: Array in marks:
		if m[0] == spread.chapter:
			_mark(page, area, m[1], m[2], m[3], false)
	for p in page.pictures:
		var r := Rect2(area.position + p.rect.position, p.rect.size)
		if p.rule:
			draw_rect(r, Color(fg, 0.4))
			continue
		var tex: Texture2D = get_texture.call(p.path, r.size.x)
		if tex:
			draw_texture_rect(tex, r, false, Color(0.82, 0.82, 0.82) if dark else Color.WHITE)
		else:
			draw_rect(r, Color(fg, 0.1))
	for w in page.words:
		var pos := area.position + Vector2(w.x, w.y)
		var color := fg if w.style.link.is_empty() else ReadingTheme.link()
		draw_string(fonts[w.font], pos, w.text, HORIZONTAL_ALIGNMENT_LEFT, -1, w.size, color)
		if w.style.underline or w.style.strike:
			var ly := pos.y + (w.size * 0.14 if w.style.underline else -w.size * 0.28)
			draw_line(Vector2(pos.x, ly), Vector2(pos.x + w.w, ly), color, 1.0)


func _mark(page: ChapterLayout.Page, area: Rect2, start: int, end: int, color: Color, noted: bool) -> void:
	if end <= page.start or start >= page.end:
		return
	var run := Rect2()
	var open := false
	for w in page.words:
		if w.end <= start or w.start >= end or w.end == w.start:
			continue
		var r := Rect2(area.position.x + w.x - 2.0, area.position.y + w.y - w.size * 1.0, w.w + 4.0, w.size * 1.34)
		if open and absf(r.position.y - run.position.y) < 4.0: # same line: join, so that gaps are covered
			run = run.merge(r)
		else:
			if open:
				draw_rect(run, color)
			run = r
			open = true
	if open:
		draw_rect(run, color)
		if noted: # a dot shows that the highlight carries a note
			draw_circle(Vector2(run.end.x + 2.0, run.position.y), 4.0, Color("e2574c"))


## Word at a position of this view, or null. With `nearest` the closest word of the column is returned.
func word_at(pos: Vector2, nearest := false) -> ChapterLayout.Word:
	if spread == null or spread.layout == null:
		return null
	var c := clampi(int(pos.x / metrics.column_width()), 0, metrics.columns - 1)
	var i := spread.page + c
	if i >= spread.layout.pages.size():
		return null
	var p := pos - metrics.text_rect(c).position
	var best: ChapterLayout.Word = null
	var best_d := INF
	for w in spread.layout.pages[i].words:
		if w.end == w.start:
			continue
		var r := Rect2(w.x - 2.0, w.line_top, w.w + 4.0, w.line_height)
		if r.has_point(p):
			return w
		var d := absf(clampf(p.y, r.position.y, r.end.y) - p.y) * 20.0 + absf(clampf(p.x, r.position.x, r.end.x) - p.x)
		if d < best_d:
			best_d = d
			best = w
	return best if nearest or best_d < 10.0 else null


## Area covered by a text range on the visible pages.
func range_rect(start: int, end: int) -> Rect2:
	var out := Rect2()
	if spread == null or spread.layout == null:
		return out
	for c in metrics.columns:
		var i := spread.page + c
		if i >= spread.layout.pages.size():
			break
		var o := metrics.text_rect(c).position
		for w in spread.layout.pages[i].words:
			if w.end > start and w.start < end:
				var r := Rect2(o.x + w.x, o.y + w.line_top, w.w, w.line_height)
				out = r if out.size == Vector2.ZERO else out.merge(r)
	return out
