class_name ReaderMenu
extends Control
## Bars, sheets and the selection toolbar of the reading screen.

const FLIPS := {"curl": "책장 넘김", "slide": "밀기", "cover": "덮기", "fade": "흐려짐", "none": "없음"}

var reader: ReaderView
var shown := false
var _top: PanelContainer
var _bottom: PanelContainer
var _mark: Button
var _slider: HSlider
var _where: Label
var _player: PanelContainer
var _select: PanelContainer
var _search_run := 0
var _last_query := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	reader.moved.connect(_update)
	rebuild()


func rebuild() -> void:
	for c in get_children():
		if not c is Sheet:
			remove_child(c)
			c.queue_free()
	_select = null
	_build_top()
	_build_bottom()
	_player = PanelContainer.new()
	add_child(_player)
	for c in get_children():
		if c is Sheet:
			move_child(c, -1)
	_top.visible = shown
	_bottom.visible = shown
	update_player()
	_update()


func _bar_style(top: bool) -> StyleBoxFlat:
	var s := Ui.box(Ui.surface(), 0, Vector2(10, 6))
	s.shadow_color = Color(0, 0, 0, 0.18)
	s.shadow_size = 8
	if top:
		s.content_margin_top = 6 + Ui.safe_top
	else:
		s.content_margin_bottom = 8 + Ui.safe_bottom
	return s


func _build_top() -> void:
	_top = PanelContainer.new()
	_top.add_theme_stylebox_override("panel", _bar_style(true))
	add_child(_top)
	_top.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	var t := Ui.label(reader.book.title)
	t.size_flags_horizontal = SIZE_EXPAND_FILL
	t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_mark = Ui.icon_button("bookmark", "책갈피", reader.toggle_bookmark)
	_top.add_child(Ui.row([Ui.icon_button("back", "서재로", func() -> void: reader.closed.emit()), t,
		Ui.icon_button("search", "본문 찾기", open_search), _mark], 2))


func _build_bottom() -> void:
	_bottom = PanelContainer.new()
	_bottom.add_theme_stylebox_override("panel", _bar_style(false))
	add_child(_bottom)
	_bottom.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	_bottom.grow_vertical = GROW_DIRECTION_BEGIN
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	_bottom.add_child(v)
	_where = Ui.label("", "Dim")
	_where.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_where.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(_where)
	_slider = HSlider.new()
	_slider.size_flags_horizontal = SIZE_EXPAND_FILL
	_slider.size_flags_vertical = SIZE_SHRINK_CENTER
	_slider.custom_minimum_size.y = 36
	_slider.focus_mode = FOCUS_NONE
	_slider.value_changed.connect(_preview)
	_slider.drag_ended.connect(func(_changed: bool) -> void:
		if reader.indexed:
			reader.go_to_page(int(_slider.value))
		else:
			reader.go_to_percent(_slider.value / 1000.0))
	v.add_child(Ui.row([Ui.icon_button("prev", "이전 장", reader.step_toc.bind(-1)), _slider, Ui.icon_button("next", "다음 장", reader.step_toc.bind(1))], 2))
	var dark := ReadingTheme.is_dark()
	v.add_child(Ui.row([
		Ui.tool_button("menu", "목차", open_contents),
		Ui.tool_button("text", "보기 설정", open_settings),
		Ui.tool_button("sun" if dark else "moon", "낮 화면" if dark else "밤 화면", _toggle_night),
		Ui.tool_button("sound", "읽어주기", func() -> void:
			hide_bars()
			reader.start_speech()),
		Ui.tool_button("timer", "자동 넘김", func() -> void:
			hide_bars()
			reader.set_auto_turn(not reader.auto_turn)),
	], 0))


func toggle() -> void:
	if shown:
		hide_bars()
		return
	shown = true
	_update()
	for bar: Control in [_top, _bottom]:
		bar.visible = true
		bar.modulate.a = 0.0
		create_tween().tween_property(bar, "modulate:a", 1.0, 0.15)
	update_player()


func hide_bars() -> void:
	if not shown:
		return
	shown = false
	_top.visible = false
	_bottom.visible = false
	update_player()


func _update() -> void:
	if not shown or reader.current() == null:
		return
	_mark.icon = Ui.icon("bookmark", reader.is_bookmarked())
	if reader.is_bookmarked():
		for s: String in ["icon_normal_color", "icon_hover_color"]:
			_mark.add_theme_color_override(s, Color("e2574c"))
	else:
		for s: String in ["icon_normal_color", "icon_hover_color"]:
			_mark.remove_theme_color_override(s)
	if reader.indexed:
		_slider.min_value = 1
		_slider.max_value = maxi(2, reader.page_total())
		_slider.set_value_no_signal(reader.page_number(reader.chapter, reader.page))
	else:
		_slider.min_value = 0
		_slider.max_value = 1000
		_slider.set_value_no_signal(reader.current().progress * 1000.0)
	_where.text = "%s · %s" % [reader.current().title, reader.current().footer_right]


func _preview(value: float) -> void:
	_where.text = "%d / %d쪽" % [int(value), reader.page_total()] if reader.indexed else "%d%%" % roundi(value / 10.0)


func _toggle_night() -> void:
	if ReadingTheme.is_dark():
		Store.set_setting("theme", Store.setting("day_theme"))
	else:
		Store.set_setting("day_theme", Store.setting("theme"))
		Store.set_setting("theme", "night")


# ------------------------------------------------------------------ speech / automatic turning bar
func update_player() -> void:
	Ui.clear(_player)
	_player.visible = (reader.speaker.playing or reader.auto_turn) and not shown
	if not _player.visible:
		return
	var style := Ui.box(Color(Ui.surface(), 0.96), 26, Vector2(10, 2))
	style.shadow_color = Color(0, 0, 0, 0.2)
	style.shadow_size = 6
	_player.add_theme_stylebox_override("panel", style)
	var value := Ui.label("")
	value.custom_minimum_size.x = 64
	value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if reader.speaker.playing:
		value.text = "%.1f배" % Store.setting("tts_rate")
		var speed := func(by: float) -> void:
			Store.set_setting("tts_rate", clampf(snappedf(Store.setting("tts_rate") + by, 0.1), 0.5, 2.0))
			value.text = "%.1f배" % Store.setting("tts_rate")
			reader.speaker.restart_sentence()
		var pause := Ui.icon_button("play" if reader.speaker.paused else "pause", "잠시 멈춤 / 계속", func() -> void:
			reader.speaker.toggle_pause()
			update_player.call_deferred())
		_player.add_child(Ui.row([pause, Ui.icon_button("minus", "느리게", speed.bind(-0.1)), value, Ui.icon_button("plus", "빠르게", speed.bind(0.1)),
			Ui.icon_button("stop", "그만 읽기", reader.stop_speech)], 0))
	else:
		value.text = "%d초" % int(Store.setting("auto_seconds"))
		var change := func(by: int) -> void:
			Store.set_setting("auto_seconds", clampi(int(Store.setting("auto_seconds")) + by, 5, 120))
			value.text = "%d초" % int(Store.setting("auto_seconds"))
		_player.add_child(Ui.row([Ui.icon_button("minus", "짧게", change.bind(-5)), value, Ui.icon_button("plus", "길게", change.bind(5)),
			Ui.icon_button("stop", "자동 넘김 끄기", reader.set_auto_turn.bind(false))], 0))
	_player.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	_player.grow_horizontal = GROW_DIRECTION_BOTH
	_player.grow_vertical = GROW_DIRECTION_BEGIN
	_player.offset_bottom = -34.0 - Ui.safe_bottom
	_player.offset_top = _player.offset_bottom


# ------------------------------------------------------------------ selection toolbar
func show_selection(area: Rect2) -> void:
	hide_selection()
	var text := reader.selected_text()
	if text.is_empty():
		return
	var old := reader.highlight_at(reader.selection.x, reader.selection.y)
	_select = PanelContainer.new()
	var style := Ui.box(Ui.surface(), 16, Vector2(10, 8))
	style.shadow_color = Color(0, 0, 0, 0.25)
	style.shadow_size = 10
	_select.add_theme_stylebox_override("panel", style)
	add_child(_select)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	_select.add_child(v)
	var finder: WordFinder
	var meaning_label: Label
	if not WordFinder.words_of(text).is_empty():
		var word := Store.clean_word(text)
		var meaning := "" if word.contains(" ") else Store.lookup(text)
		meaning_label = Ui.label("%s  %s" % [word, meaning if not meaning.is_empty() else "뜻을 찾는 중…"], "", true)
		v.add_child(meaning_label)
		if meaning.is_empty():
			finder = WordFinder.new()
			_select.add_child(finder) # closing the toolbar stops the search
	if not old.is_empty() and not old.note.is_empty():
		v.add_child(Ui.label("메모: " + old.note, "", true))
	var colors := Ui.row([], 6)
	for c: String in ReadingTheme.HIGHLIGHTS:
		var b := Ui.button("", reader.set_highlight.bind(c))
		for s: String in ["normal", "hover", "pressed"]:
			var dot := Ui.box(Color(c), 18)
			if not old.is_empty() and old.color == c:
				dot.set_border_width_all(3)
				dot.border_color = Ui.text()
			b.add_theme_stylebox_override(s, dot)
		b.custom_minimum_size = Vector2(36, 36)
		b.size_flags_vertical = SIZE_SHRINK_CENTER
		b.tooltip_text = "하이라이트"
		colors.add_child(b)
	colors.add_child(Ui.spacer())
	if not old.is_empty():
		colors.add_child(Ui.icon_button("trash", "하이라이트 지우기", reader.remove_highlight.bind(old)))
	v.add_child(colors)
	v.add_child(Ui.row([
		Ui.tool_button("sound", "듣기", func() -> void: reader.speaker.say(text)),
		Ui.tool_button("note", "메모", _open_note.bind(old)),
		Ui.tool_button("copy", "복사", copy_selection),
		Ui.tool_button("search", "찾기", func() -> void:
			reader.clear_selection()
			open_search(Store.clean_word(text))),
		Ui.tool_button("dict", "웹 사전", func() -> void: OS.shell_open("https://en.dict.naver.com/#/search?query=" + Store.clean_word(text).left(100).uri_encode())),
	], 0))
	await _place_selection(area)
	if finder:
		_show_meaning(finder, meaning_label, text, area)


func _show_meaning(finder: WordFinder, label: Label, text: String, area: Rect2) -> void:
	var meaning: String = await finder.find(text)
	if not is_instance_valid(label) or label.is_queued_for_deletion():
		return
	var word := Store.clean_word(text)
	if meaning.is_empty():
		label.text = word + ("  뜻을 받지 못했습니다. 인터넷 연결을 확인해 주세요." if finder.failed else "  사전에 뜻이 없습니다.")
	else:
		label.text = (meaning if meaning.begins_with(word.get_slice(" ", 0) + "  ") else word + "  " + meaning) + "  (Wiktionary)"
	_place_selection(area)


func _place_selection(area: Rect2) -> void:
	var w := minf(size.x - 24.0, 330.0)
	_select.size = Vector2(w, 0)
	var shown := _select
	await get_tree().process_frame
	if _select == null or _select != shown:
		return
	_select.size = Vector2(w, 0)
	var h := _select.get_combined_minimum_size().y
	var y := area.position.y - h - 14.0
	if y < 8.0 + Ui.safe_top:
		y = minf(area.end.y + 26.0, size.y - h - 12.0)
	_select.position = Vector2(clampf(area.get_center().x - w / 2.0, 12.0, size.x - w - 12.0), y)


func hide_selection() -> void:
	if _select:
		_select.queue_free()
		_select = null


func copy_selection() -> void:
	var t := reader.selected_text()
	if t.is_empty():
		return
	DisplayServer.clipboard_set(t)
	reader.clear_selection()
	reader.message.emit("복사했습니다.", "", Callable())


func _open_note(old: Dictionary) -> void:
	hide_selection()
	var s := Sheet.open(self, "메모", "dialog")
	s.body.add_child(Ui.label("“" + reader.selected_text().left(160) + "”", "Dim", true))
	var edit := TextEdit.new()
	edit.custom_minimum_size.y = 120
	edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	edit.placeholder_text = "메모를 적어 보세요"
	edit.text = "" if old.is_empty() else old.note
	s.body.add_child(edit)
	s.body.add_child(Ui.row([Ui.spacer(), Ui.button("저장", func() -> void:
		reader.set_highlight(ReadingTheme.HIGHLIGHTS[0] if old.is_empty() else old.color, edit.text.strip_edges())
		s.close(), "Primary")]))
	s.closed.connect(reader.clear_selection)
	edit.grab_focus.call_deferred()


# ------------------------------------------------------------------ contents, bookmarks, highlights
func open_contents(tab := 0) -> void:
	hide_bars()
	var s := Sheet.open(self, reader.book.title, "side")
	var tabs := Ui.row([], 4)
	var names := ["목차", "책갈피", "하이라이트"]
	var show := func(which: int, again: Callable) -> void:
		Ui.clear(tabs)
		for i in 3:
			var b := Ui.button(names[i], again.bind(i, again), "Primary" if i == which else "Flat")
			b.size_flags_horizontal = SIZE_EXPAND_FILL
			b.add_theme_font_size_override("font_size", 14)
			tabs.add_child(b)
		Ui.clear(s.body)
		match which:
			0: _fill_toc(s)
			1: _fill_marks(s, reader.record.bookmarks, "책갈피가 없습니다.\n읽기 화면 가운데를 누르고 위쪽 책갈피 단추를 눌러 보세요.")
			2: _fill_marks(s, reader.record.highlights, "하이라이트가 없습니다.\n글자를 길게 눌러 문장을 골라 보세요.")
	s.add_fixed(tabs)
	show.call(tab, show)


func _fill_toc(s: Sheet) -> void:
	var now := reader.toc_index(reader.chapter, reader.current().layout.pages[reader.page].end - 1)
	for i in reader.book.toc.size():
		var t: Dictionary = reader.book.toc[i]
		var b := _list_button(t.title, func() -> void:
			s.close()
			reader.go_to_toc(i), "" if i == now else "Flat")
		b.add_theme_constant_override("h_separation", 0)
		var pad := MarginContainer.new()
		pad.add_theme_constant_override("margin_left", mini(int(t.level), 4) * 18)
		pad.add_child(b)
		s.body.add_child(pad)
		if i == now:
			s.get_tree().process_frame.connect(func() -> void:
				if is_instance_valid(pad) and is_instance_valid(s):
					(s.body.get_parent() as ScrollContainer).scroll_vertical = int(pad.position.y - 200.0), CONNECT_ONE_SHOT)


func _list_button(text: String, action: Callable, kind := "Flat") -> Button:
	var b := Ui.button(text, action, kind)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	return b


func _fill_marks(s: Sheet, items: Array, empty: String) -> void:
	if items.is_empty():
		s.body.add_child(Ui.label(empty, "Dim", true))
		return
	var sorted := items.duplicate()
	var place := func(d: Dictionary) -> int: return int(d.chapter) * 100000000 + int(d.get("offset", d.get("start", 0)))
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return place.call(a) < place.call(b))
	for d: Dictionary in sorted:
		var at := int(d.get("offset", d.get("start", 0)))
		var text: String = d.text if not d.text.is_empty() else "(그림)"
		if not d.get("note", "").is_empty():
			text += "\n메모: " + d.note
		var strip := ColorRect.new()
		strip.color = Color(d.get("color", "e2574c"))
		strip.custom_minimum_size.x = 5
		var row := Ui.row([strip], 4)
		row.add_child(_list_button(text, func() -> void:
			s.close()
			reader.jump(int(d.chapter), at)))
		row.add_child(Ui.icon_button("trash", "지우기", func() -> void:
			items.erase(d)
			Store.touch()
			reader.refresh_page()
			row.queue_free()))
		s.body.add_child(row)


# ------------------------------------------------------------------ search
func open_search(query := "") -> void:
	hide_bars()
	var s := Sheet.open(self, "본문 찾기", "side")
	var edit := LineEdit.new()
	edit.placeholder_text = "찾을 낱말"
	edit.clear_button_enabled = true
	edit.text = query if not query.is_empty() else _last_query
	s.add_fixed(edit)
	edit.text_submitted.connect(func(t: String) -> void: _search(s, t))
	s.closed.connect(func() -> void: _search_run += 1)
	if not edit.text.is_empty():
		_search(s, edit.text)
	if query.is_empty():
		edit.grab_focus.call_deferred()
		edit.select_all.call_deferred()


func _search(s: Sheet, query: String) -> void:
	query = query.strip_edges()
	if query.is_empty():
		return
	_last_query = query
	_search_run += 1
	var run := _search_run
	Ui.clear(s.body)
	var status := Ui.label("찾는 중…", "Dim", true)
	s.body.add_child(status)
	var found := 0
	for c in reader.book.spine.size():
		var text := reader.book.load_chapter(c).text
		var at := text.findn(query)
		while at >= 0 and found < 200:
			found += 1
			var pos := at
			var from := maxi(0, at - 24)
			var near := ("…" if from > 0 else "") + text.substr(from, query.length() + 70).replace("\n", " ").replace(Chapter.OBJECT, "").strip_edges() + "…"
			s.body.add_child(_list_button(near, func() -> void:
				s.close()
				reader.jump(c, pos)
				reader.flash(c, pos, pos + query.length())))
			at = text.findn(query, at + query.length())
		status.text = "‘%s’ %d곳" % [query, found]
		if found >= 200:
			status.text += " (처음 200곳만 표시)"
			break
		await get_tree().process_frame
		if run != _search_run or not is_instance_valid(s):
			return
	if found == 0:
		status.text = "‘%s’을(를) 찾지 못했습니다." % query


# ------------------------------------------------------------------ display settings
func open_settings() -> void:
	hide_bars()
	var s := Sheet.open(self, "보기 설정")
	var b := s.body
	var themes := HFlowContainer.new()
	themes.add_theme_constant_override("h_separation", 8)
	themes.add_theme_constant_override("v_separation", 8)
	for key: String in ReadingTheme.THEMES:
		var t: Dictionary = ReadingTheme.THEMES[key]
		var chip := Ui.button(t.name, func() -> void:
			if not t.dark:
				Store.set_setting("day_theme", key)
			Store.set_setting("theme", key)
			s.close()
			open_settings.call_deferred())
		for st: String in ["normal", "hover", "pressed"]:
			var look := Ui.box(Color(t.bg), 12, Vector2(13, 8))
			look.set_border_width_all(3 if Store.setting("theme") == key else 1)
			look.border_color = Ui.accent() if Store.setting("theme") == key else Ui.line()
			chip.add_theme_stylebox_override(st, look)
		for c: String in ["font_color", "font_hover_color", "font_pressed_color"]:
			chip.add_theme_color_override(c, Color(t.fg))
		themes.add_child(chip)
	b.add_child(themes)
	_scope(b, s)
	_stepper(b, "글자 크기", "font_size", 1, 12, 48, "%d")
	_choice(b, "글꼴", "font", ReadingTheme.FONTS, func(key: String) -> Font: return ReadingTheme.fonts(key)[0])
	_choice(b, "넘김 효과", "flip", FLIPS)
	_slide(b, "넘김 시간", "flip_time", 0.2, 1.4, 0.1, "%.1f초")
	_slide(b, "밝기", "brightness", 0.1, 1.0, 0.01, "")
	_slide(b, "블루라이트 줄이기", "warmth", 0.0, 1.0, 0.01, "")
	_stepper(b, "줄 간격", "line_spacing", 0.1, 1.0, 2.6, "%.1f")
	_stepper(b, "문단 간격", "paragraph_spacing", 0.1, 0.0, 2.0, "%.1f")
	_margins(b)
	_switch(b, "양쪽 정렬", "justify")
	_switch(b, "첫 줄 들여쓰기", "indent")
	_switch(b, "가로 화면에서 두 쪽 보기", "two_pages")
	_switch(b, "머리글과 쪽 번호 보기", "status_bar")
	_switch(b, "읽는 동안 화면 켜 두기", "keep_awake")
	_switch(b, "음량 단추로 책장 넘기기", "volume_keys")
	b.add_child(Ui.label("켜 두면 책을 읽는 동안 휴대폰 음량은 바뀌지 않습니다. 소리 내어 읽는 중에는 음량이 조절됩니다.", "Dim", true))
	if OS.get_name() == "Android":
		_switch(b, "손짓으로 책장 넘기기", "hand_wave")
		_choice(b, "손짓 민감도", "wave_sensitivity", {"0": "낮음", "1": "보통", "2": "높음"})
		b.add_child(Ui.label("화면 앞에서 손을 오른쪽에서 왼쪽으로 휘두르면 다음 쪽, 왼쪽에서 오른쪽이면 앞쪽으로 넘어갑니다. 책을 펼친 동안 앞 카메라가 움직임만 살피며, 영상은 저장하거나 보내지 않습니다.", "Dim", true))
	if reader.speaker.has_neural():
		_voices(b)


## The voices inside the app; choosing one lets it speak.
func _voices(parent: Control) -> void:
	var options := {}
	for i in 10:
		options[str(i)] = str(i + 1)
	options["system"] = "휴대폰 음성"
	_choice(parent, "읽어주는 목소리", "tts_voice", options, Callable(), func() -> void:
		if reader.speaker.playing:
			reader.speaker.restart_sentence()
		else:
			reader.speaker.say("Hello! 안녕하세요. Let’s read a book."))
	parent.add_child(Ui.label("누르면 들어볼 수 있습니다. 1~10번은 앱에 들어 있는, 컴퓨터가 만든 음성(Supertonic 3)이며 인터넷 없이 씁니다.", "Dim", true))


## Which books the view settings count for.
func _scope(parent: Control, sheet: Sheet) -> void:
	var own := Store.has_own_view()
	var only := Ui.button("켜짐" if own else "꺼짐", func() -> void:
		Store.set_own_view(not own)
		sheet.close()
		open_settings.call_deferred())
	only.toggle_mode = true
	only.button_pressed = own
	only.custom_minimum_size.x = 72
	_setting_row(parent, "이 책만 따로 설정", [only])
	parent.add_child(Ui.label("지금 바꾸는 보기 설정은 %s 적용됩니다. 밝기, 화면 켜 두기, 음량 단추는 늘 모든 책에 함께 적용됩니다." % ("이 책에만" if own else "따로 설정하지 않은 모든 책에"), "Dim", true))
	parent.add_child(Ui.button("이 설정을 모든 책에 적용", func() -> void:
		Store.use_view_for_all()
		sheet.close()
		reader.message.emit("보기 설정을 모든 책에 적용했습니다.", "", Callable())))


## Four margins for each way of viewing; opens on the view that is in use.
func _margins(parent: Control) -> void:
	const SIDES := {"left": "왼쪽", "right": "오른쪽", "top": "위", "bottom": "아래"}
	var now := reader.flip.metrics.columns
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	parent.add_child(box)
	var fill := func(columns: int, again: Callable) -> void:
		Ui.clear(box)
		var title := Ui.label("여백")
		title.size_flags_horizontal = SIZE_EXPAND_FILL
		var tabs: Array = [title]
		for c: int in [1, 2]:
			var b := Ui.button("한쪽 보기" if c == 1 else "두쪽 보기", func() -> void: again.call_deferred(c, again), "Primary" if c == columns else "")
			b.add_theme_font_size_override("font_size", 14)
			tabs.append(b)
		box.add_child(Ui.row(tabs, 6))
		var note := "두쪽 보기에서는 왼쪽과 오른쪽 여백이 각 쪽에 똑같이 들어갑니다." if columns == 2 else ""
		if columns != now:
			note = (note + " 지금 화면에는 보이지 않고, %s에서 적용됩니다." % ("한쪽 보기" if columns == 1 else "두쪽 보기")).strip_edges()
		if not note.is_empty():
			box.add_child(Ui.label(note, "Dim", true))
		for side: String in SIDES:
			_stepper(box, "    " + SIDES[side], "margin%d_%s" % [columns, side], 4, 0, 100, "%d")
	fill.call(now, fill)


func _setting_row(parent: Control, title: String, controls: Array) -> void:
	var l := Ui.label(title)
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	parent.add_child(Ui.row([l] + controls, 6))


func _stepper(parent: Control, title: String, key: String, step: float, low: float, high: float, format: String) -> void:
	var value := Ui.label(format % Store.setting(key))
	value.custom_minimum_size.x = 44
	value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var change := func(dir: int) -> void:
		var v := clampf(snappedf(float(Store.setting(key)) + step * dir, step), low, high)
		Store.set_setting(key, v)
		value.text = format % v
	_setting_row(parent, title, [Ui.button("", change.bind(-1), "", "minus"), value, Ui.button("", change.bind(1), "", "plus")])


func _slide(parent: Control, title: String, key: String, low: float, high: float, step: float, format: String) -> void:
	var h := HSlider.new()
	h.min_value = low
	h.max_value = high
	h.step = step
	h.value = Store.setting(key)
	h.custom_minimum_size = Vector2(180, 36)
	h.focus_mode = FOCUS_NONE
	var value := Ui.label("", "Dim")
	value.custom_minimum_size.x = 40
	var show := func(v: float) -> void: value.text = format % v if not format.is_empty() else "%d%%" % roundi(v * 100.0)
	show.call(h.value)
	h.value_changed.connect(func(v: float) -> void:
		Store.set_setting(key, v)
		show.call(v))
	_setting_row(parent, title, [h, value])


func _switch(parent: Control, title: String, key: String) -> void:
	var b := Ui.button("", func() -> void: pass)
	b.toggle_mode = true
	var show := func() -> void:
		b.button_pressed = Store.setting(key)
		b.text = "켜짐" if Store.setting(key) else "꺼짐"
	show.call()
	b.custom_minimum_size.x = 72
	b.pressed.connect(func() -> void:
		Store.set_setting(key, not Store.setting(key))
		show.call())
	_setting_row(parent, title, [b])


func _choice(parent: Control, title: String, key: String, options: Dictionary, font_of := Callable(), changed := Callable()) -> void:
	parent.add_child(Ui.label(title))
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 6)
	flow.add_theme_constant_override("v_separation", 6)
	parent.add_child(flow)
	var fill := func(again: Callable) -> void:
		Ui.clear(flow)
		for o: String in options:
			var b := Ui.button(options[o], func() -> void:
				Store.set_setting(key, o)
				if changed.is_valid():
					changed.call()
				again.call_deferred(again), "Primary" if Store.setting(key) == o else "")
			b.custom_minimum_size.y = 40
			b.add_theme_font_size_override("font_size", 14)
			if font_of.is_valid():
				b.add_theme_font_override("font", font_of.call(o))
			flow.add_child(b)
	fill.call(fill)
