class_name LibraryView
extends Control
## The bookshelf.

signal open_requested(id: String)
signal import_requested
signal free_requested

const FILTERS := {"all": "전체", "reading": "읽는 중", "favorite": "즐겨찾기", "done": "다 읽음"}
const SORTS := {"recent": "최근 읽은 순", "title": "제목 순", "author": "지은이 순", "added": "추가한 순"}

var _query := ""
var _bar: PanelContainer
var _list := VBoxContainer.new()
var _search: LineEdit
var _covers := {}
var _shown_width := 0.0
var _pending := false


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	Store.library_changed.connect(refresh)
	resized.connect(func() -> void:
		if absf(size.x - _shown_width) > 1.0:
			refresh())
	rebuild()


## Creates all widgets again, e.g. after the colours changed.
func rebuild() -> void:
	Ui.clear(self)
	_list = VBoxContainer.new()
	var bg := ColorRect.new()
	bg.color = Ui.backdrop()
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(bg)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	v.add_theme_constant_override("separation", 0)
	add_child(v)
	_bar = PanelContainer.new()
	var style := Ui.box(Ui.surface(), 0, Vector2(14, 8))
	style.content_margin_top = 8 + Ui.safe_top
	_bar.add_theme_stylebox_override("panel", style)
	v.add_child(_bar)
	var title := Ui.label("내 서재", "Title")
	title.add_theme_font_size_override("font_size", 24)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS # gives way on narrow screens
	_search = LineEdit.new()
	_search.placeholder_text = "제목이나 지은이로 찾기"
	_search.clear_button_enabled = true
	_search.text = _query
	_search.visible = not _query.is_empty()
	_search.text_changed.connect(func(t: String) -> void:
		_query = t.strip_edges()
		refresh())
	var head := VBoxContainer.new()
	head.add_child(Ui.row([title,
		Ui.icon_button("search", "책 찾기", _toggle_search),
		Ui.icon_button("sort", "정렬", _open_sort),
		Ui.icon_button("moon" if not Ui.dark else "sun", "밝은 화면 / 어두운 화면", _toggle_dark),
		Ui.icon_button("globe", "무료 책", func() -> void: free_requested.emit()),
		Ui.button("가져오기", func() -> void: import_requested.emit(), "Primary", "plus")], 0))
	head.add_child(_search)
	_bar.add_child(head)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	scroll.scroll_deadzone = 12
	v.add_child(scroll)
	var margin := MarginContainer.new()
	margin.size_flags_horizontal = SIZE_EXPAND_FILL
	for side: String in ["left", "right", "top"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	margin.add_theme_constant_override("margin_bottom", int(24 + Ui.safe_bottom))
	scroll.add_child(margin)
	_list.add_theme_constant_override("separation", 16)
	margin.add_child(_list)
	refresh()


func refresh() -> void:
	if not _pending:
		_pending = true
		_fill.call_deferred()


func _fill() -> void:
	_pending = false
	if not is_inside_tree():
		return
	_shown_width = size.x
	Ui.clear(_list)
	var tabs := HFlowContainer.new()
	for key: String in FILTERS:
		var b := Ui.button(FILTERS[key], func() -> void:
			Store.set_setting("filter", key)
			refresh(), "Primary" if Store.setting("filter") == key else "Flat")
		b.custom_minimum_size.y = 38
		tabs.add_child(b)
	var ids := _visible_ids()
	var last := _last_read()
	if not last.is_empty() and _query.is_empty() and Store.setting("filter") == "all":
		_list.add_child(_continue_card(last))
	_list.add_child(tabs)
	if ids.is_empty():
		_list.add_child(_empty_note())
		return
	var width := size.x - 36.0 - 8.0 # margins and scroll bar
	var columns := maxi(2, int(width / 170.0))
	var cell := floorf((width - 16.0 * (columns - 1)) / columns)
	var grid := GridContainer.new()
	grid.columns = columns
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 22)
	for id in ids:
		grid.add_child(_card(id, cell))
	_list.add_child(grid)


func _visible_ids() -> Array[String]:
	var out: Array[String] = []
	var filter: String = Store.setting("filter")
	for id: String in Store.books:
		var r: Dictionary = Store.books[id]
		if not _query.is_empty() and not (r.title + " " + r.author).containsn(_query):
			continue
		if (filter == "reading" and (r.opened <= 0.0 or r.percent >= 1.0)) or (filter == "favorite" and not r.favorite) or (filter == "done" and r.percent < 1.0):
			continue
		out.append(id)
	var sort: String = Store.setting("sort")
	out.sort_custom(func(a: String, b: String) -> bool:
		var x: Dictionary = Store.books[a]
		var y: Dictionary = Store.books[b]
		match sort:
			"recent":
				if x.opened != y.opened:
					return x.opened > y.opened
			"added":
				if x.added != y.added:
					return x.added > y.added
			"author":
				if x.author != y.author:
					return (x.author as String).naturalnocasecmp_to(y.author) < 0
		return (x.title as String).naturalnocasecmp_to(y.title) < 0)
	return out


func _last_read() -> String:
	var best := ""
	for id: String in Store.books:
		var r: Dictionary = Store.books[id]
		if r.opened > 0.0 and r.percent < 1.0 and (best.is_empty() or r.opened > Store.books[best].opened):
			best = id
	return best


func _empty_note() -> Control:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	var gap := Control.new()
	gap.custom_minimum_size.y = 50
	v.add_child(gap)
	var msg := "여기에 해당하는 책이 없습니다."
	if Store.books.is_empty():
		msg = "서재가 비어 있습니다.\n‘가져오기’를 눌러 EPUB 파일을 넣어 보세요."
	elif not _query.is_empty():
		msg = "‘%s’에 맞는 책이 없습니다." % _query
	var l := Ui.label(msg, "", true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	if Store.books.is_empty():
		var b := Ui.button("기본 책 다시 넣기", Store.restore_builtins, "Primary")
		b.size_flags_horizontal = SIZE_SHRINK_CENTER
		v.add_child(b)
	return v


## Opens the book when tapped and its menu when held or right-clicked.
func _book_button(id: String, kind: String) -> Button:
	var state := {"held": false, "from": Vector2.ZERO}
	var b := Ui.button("", func() -> void:
		if not state.held:
			open_requested.emit(id), kind)
	var hold := Timer.new()
	hold.one_shot = true
	hold.wait_time = 0.45
	b.add_child(hold)
	b.button_down.connect(func() -> void:
		state.held = false
		hold.start())
	b.button_up.connect(hold.stop)
	hold.timeout.connect(func() -> void:
		state.held = true
		Input.vibrate_handheld(15)
		_open_menu(id))
	b.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed:
			state.from = e.global_position
			if e.button_index == MOUSE_BUTTON_RIGHT:
				_open_menu(id)
		elif e is InputEventMouseMotion and e.global_position.distance_to(state.from) > 12.0:
			hold.stop()) # the shelf is being scrolled
	return b


func _continue_card(id: String) -> Control:
	var r: Dictionary = Store.books[id]
	var b := _book_button(id, "")
	for s: String in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(s, Ui.box(Ui.surface() if s == "normal" else Ui.soft(), 16))
	b.custom_minimum_size = Vector2(0, 124)
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	var h := HBoxContainer.new()
	h.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 12)
	h.add_theme_constant_override("separation", 14)
	h.mouse_filter = MOUSE_FILTER_IGNORE
	b.add_child(h)
	h.add_child(_cover(id, Vector2(75, 100)))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.mouse_filter = MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(Ui.label("이어서 읽기", "Dim"))
	var t := Ui.label(r.title, "Title")
	t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(t)
	v.add_child(_progress(r.percent))
	v.add_child(Ui.label("%d%% · %s 읽음" % [roundi(r.percent * 100.0), Ui.duration(r.seconds)], "Dim"))
	return b


func _progress(value: float) -> ProgressBar:
	var p := ProgressBar.new()
	p.show_percentage = false
	p.max_value = 1.0
	p.step = 0.001
	p.value = value
	p.custom_minimum_size.y = 4
	p.mouse_filter = MOUSE_FILTER_IGNORE
	return p


func _cover(id: String, s: Vector2) -> Control:
	var holder := Panel.new()
	var style := Ui.box(Ui.accent().darkened(0.1), 6)
	style.shadow_color = Color(0, 0, 0, 0.22)
	style.shadow_size = 6
	style.shadow_offset = Vector2(0, 3)
	holder.add_theme_stylebox_override("panel", style)
	holder.custom_minimum_size = s
	holder.mouse_filter = MOUSE_FILTER_IGNORE
	if not _covers.has(id):
		var im := Image.load_from_file(Store.cover_file(id)) if FileAccess.file_exists(Store.cover_file(id)) else null
		if im:
			im.generate_mipmaps()
		_covers[id] = ImageTexture.create_from_image(im) if im else null
	if _covers[id]:
		var t := TextureRect.new()
		t.texture = _covers[id]
		t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		t.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		t.mouse_filter = MOUSE_FILTER_IGNORE
		holder.add_child(t)
	else:
		var l := Ui.label(Store.books[id].title, "", true)
		l.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, 8)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.clip_text = true
		l.add_theme_color_override("font_color", Color.WHITE)
		holder.add_child(l)
	return holder


func _card(id: String, width: float) -> Control:
	var r: Dictionary = Store.books[id]
	var b := _book_button(id, "Flat")
	var cover_h := floorf(width * 4.0 / 3.0)
	b.custom_minimum_size = Vector2(width, cover_h + 74)
	for s: String in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	var cover := _cover(id, Vector2(width, cover_h))
	cover.size = cover.custom_minimum_size
	b.add_child(cover)
	b.mouse_entered.connect(func() -> void: cover.modulate = Color(1.06, 1.06, 1.06))
	b.mouse_exited.connect(func() -> void: cover.modulate = Color.WHITE)
	var t := Ui.label(r.title)
	t.clip_text = true
	t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	t.position = Vector2(0, cover_h + 10)
	t.size = Vector2(width - 40, 22) # after clipping is on, or the text would widen it
	t.tooltip_text = r.title
	b.add_child(t)
	var state := "새 책" if r.opened <= 0.0 else ("다 읽음" if r.percent >= 1.0 else "%d%%" % roundi(r.percent * 100.0))
	var d := Ui.label(state, "Dim")
	d.position = Vector2(0, cover_h + 34)
	b.add_child(d)
	var p := _progress(r.percent)
	p.position = Vector2(0, cover_h + 60)
	p.size = Vector2(width, 4)
	b.add_child(p)
	if r.favorite:
		var star := TextureRect.new()
		star.texture = Ui.icon("star", true)
		star.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		star.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		star.modulate = Color("ffc93c")
		star.position = Vector2(width - 32, 8)
		star.size = Vector2(24, 24)
		star.mouse_filter = MOUSE_FILTER_IGNORE
		b.add_child(star)
	var more := Ui.icon_button("more", "책 메뉴", _open_menu.bind(id))
	more.expand_icon = true # otherwise the unthemed icon size would stretch the button
	more.position = Vector2(width - 38, cover_h + 4)
	more.size = Vector2(44, 44)
	# beside the book button, not inside it: buttons pass events on to their parent, which would open the book
	var card := Control.new()
	card.custom_minimum_size = b.custom_minimum_size
	card.mouse_filter = MOUSE_FILTER_PASS
	b.size = b.custom_minimum_size
	card.add_child(b)
	card.add_child(more)
	return card


func _open_menu(id: String) -> void:
	var r: Dictionary = Store.books[id]
	var s := Sheet.open(self, r.title)
	var add := func(icon_name: String, text: String, action: Callable) -> void:
		var b := Ui.button(text, func() -> void:
			s.close()
			action.call(), "Flat", icon_name)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		s.body.add_child(b)
	add.call("book", "읽기", func() -> void: open_requested.emit(id))
	add.call("star", "즐겨찾기에서 빼기" if r.favorite else "즐겨찾기에 넣기", func() -> void:
		r.favorite = not r.favorite
		Store.touch()
		refresh())
	add.call("info", "책 정보", _open_info.bind(id))
	if r.opened > 0.0:
		add.call("prev", "처음부터 다시 읽기", func() -> void:
			r.chapter = 0
			r.offset = 0
			r.percent = 0.0
			Store.touch()
			open_requested.emit(id))
	add.call("trash", "서재에서 삭제", func() -> void:
		Sheet.confirm(self, "책 삭제", "‘%s’을(를) 서재에서 삭제할까요?\n책갈피와 하이라이트도 함께 지워집니다. 원본 파일은 그대로 있습니다." % r.title, "삭제", func() -> void:
			_covers.erase(id)
			Store.remove_book(id)))


func _open_info(id: String) -> void:
	var r: Dictionary = Store.books[id]
	var s := Sheet.open(self, "책 정보", "dialog")
	var c := _cover(id, Vector2(120, 160))
	c.size_flags_horizontal = SIZE_SHRINK_CENTER
	s.body.add_child(c)
	s.body.add_child(Ui.label(r.title, "Title", true))
	if not r.author.is_empty():
		s.body.add_child(Ui.label(r.author, "Dim", true))
	if not r.description.is_empty():
		s.body.add_child(Ui.label(r.description, "", true))
	s.body.add_child(Ui.label("읽은 양 %d%% · 읽은 시간 %s\n책갈피 %d개 · 하이라이트 %d개" % [roundi(r.percent * 100.0), Ui.duration(r.seconds), r.bookmarks.size(), r.highlights.size()], "Dim", true))


func _open_sort() -> void:
	var s := Sheet.open(self, "정렬")
	for key: String in SORTS:
		var b := Ui.button(SORTS[key], func() -> void:
			Store.set_setting("sort", key)
			s.close()
			refresh(), "Primary" if Store.setting("sort") == key else "Flat")
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		s.body.add_child(b)


func _toggle_search() -> void:
	_search.visible = not _search.visible
	if _search.visible:
		_search.grab_focus()
	else:
		_search.text = ""
		_query = ""
		refresh()


func _toggle_dark() -> void:
	if Ui.dark:
		Store.set_setting("theme", Store.setting("day_theme"))
	else:
		Store.set_setting("day_theme", Store.setting("theme"))
		Store.set_setting("theme", "night")
