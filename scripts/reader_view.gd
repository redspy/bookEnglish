class_name ReaderView
extends Control
## The reading screen: paging, gestures, selection, speech and automatic turning.
## The menu bars and sheets live in ReaderMenu.

signal closed
signal message(text: String, action: String, on_action: Callable)
signal moved

const LAYOUT_KEYS := ["font", "font_size", "line_spacing", "paragraph_spacing", "indent", "justify", "two_pages", "status_bar",
	"margin1_left", "margin1_right", "margin1_top", "margin1_bottom", "margin2_left", "margin2_right", "margin2_top", "margin2_bottom"]
const CACHE_CHAPTERS := 5

var id := ""
var record: Dictionary
var book: EpubBook
var speaker := Speaker.new()
var flip := FlipView.new()
var menu: ReaderMenu
var chapter := 0
var page := 0
var page_counts := PackedInt32Array() ## pages per chapter, -1 while unknown
var indexed := false
var auto_turn := false
var selection := Vector2i(-1, -1)

var _offset := 0 # text position that survives a new layout
var _cfg := ChapterLayout.Config.new()
var _layouts := {}
var _layout_order: Array[int] = []
var _index_at := 0
var _index_layout: ChapterLayout
var _ahead: ChapterLayout # neighbouring chapter that is being prepared
var _ahead_at := -1
var _snapshot := {}
var _textures := {}
var _texture_order: Array[String] = []
var _toc_chapters := PackedInt32Array()
var _weight_total := 1.0
var _speech := Vector2i(-1, -1)
var _speech_word := -1
var _speech_chapter := -1
var _flash := []
var _auto_left := 0.0
var _idle := 0.0
var _minute := -1
var _volume_held := false
var _hands: Object ## Java class watching the front camera for a waved hand (tools/wave), while it does
var _hands_sensitivity := ""
var _hands_poll := 0.0
var _hands_off := false ## the app is in the background, or the camera cannot be used
var _camera_ok := false
var _shade := ColorRect.new()
var _warm := ColorRect.new()
var _handles := Control.new()

# pointer state
var _state := "" # "", press, flip, bright, select, ignore
var _press := Vector2.ZERO
var _pos := Vector2.ZERO
var _press_ms := 0
var _speed := 0.0
var _forward := true
var _anchor := Vector2i.ZERO
var _touches := {}
var _pinch := 0.0


func setup(book_id: String, epub: EpubBook) -> void:
	id = book_id
	book = epub
	record = Store.books[id]
	record.opened = Time.get_unix_time_from_system()
	chapter = clampi(int(record.chapter), 0, book.spine.size() - 1)
	_offset = int(record.offset)
	_weight_total = 0.0
	for w in book.weights:
		_weight_total += w
	for t in book.toc:
		_toc_chapters.append(book.spine_index(t.path))


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	flip.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(flip)
	for v in flip.views():
		v.get_texture = _texture
		v.highlights = record.highlights
	flip.gui_input.connect(_on_page_input)
	flip.turned.connect(_on_turned)
	_handles.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_handles.mouse_filter = MOUSE_FILTER_IGNORE
	_handles.draw.connect(_draw_handles)
	add_child(_handles)
	speaker.hold = func() -> bool: return flip.busy # the voice waits for the page
	add_child(speaker)
	speaker.sentence_started.connect(_on_sentence)
	speaker.word_reached.connect(_on_spoken_word)
	speaker.finished.connect(_on_chapter_spoken)
	speaker.preparing.connect(func() -> void: message.emit("목소리를 준비하고 있습니다.", "", Callable()))
	speaker.failed.connect(func(t: String) -> void: message.emit(t, "", Callable()))
	menu = ReaderMenu.new()
	menu.reader = self
	add_child(menu)
	for r: ColorRect in [_warm, _shade]:
		r.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		r.mouse_filter = MOUSE_FILTER_IGNORE
		r.z_index = 40
		add_child(r)
	_apply_light()
	_remember()
	Store.settings_changed.connect(_on_settings)
	resized.connect(relayout)
	DisplayServer.screen_set_keep_on(Store.setting("keep_awake"))
	if OS.get_name() == "Android":
		_camera_ok = "android.permission.CAMERA" in OS.get_granted_permissions()
		get_tree().on_request_permissions_result.connect(_on_permission)
	relayout()


func shutdown() -> void:
	Store.settings_changed.disconnect(_on_settings)
	_hold_volume(false)
	_watch_hands(false)
	if get_tree().on_request_permissions_result.is_connected(_on_permission):
		get_tree().on_request_permissions_result.disconnect(_on_permission)
	speaker.stop()
	DisplayServer.screen_set_keep_on(false)
	Store.touch()
	book.close()


## Returns true when the back key was used up inside the reader.
func handle_back() -> bool:
	if selection.x >= 0:
		clear_selection()
	elif speaker.playing:
		stop_speech()
	elif auto_turn:
		set_auto_turn(false)
	elif menu.shown:
		menu.hide_bars()
	else:
		return false
	return true


## Volume keys turn pages, except while a text is read aloud or a sheet is open.
func volume_turns_pages() -> bool:
	return Store.setting("volume_keys") and not speaker.playing and get_tree().get_nodes_in_group("sheet").is_empty()


## Android: keeps the phone volume still while its keys turn pages (tools/patch_activity.py).
func _hold_volume(on: bool) -> void:
	if on == _volume_held:
		return
	_volume_held = on
	if OS.get_name() == "Android":
		JavaClassWrapper.wrap("com.godot.game.GodotApp").setVolumeKeysTurnPages(on)


## Android: the front camera turns pages when a hand is waved in front of it; nothing is kept or sent.
func _watch_hands(on: bool) -> void:
	if _hands and (not on or _hands_sensitivity != str(Store.setting("wave_sensitivity"))):
		_hands.stop()
		_hands = null
	if on and not _hands:
		_hands = JavaClassWrapper.wrap("com.godot.game.HandWave")
		_hands_sensitivity = str(Store.setting("wave_sensitivity"))
		_hands.start(Engine.get_singleton("AndroidRuntime").getApplicationContext(), int(_hands_sensitivity))


func _on_permission(permission: String, granted: bool) -> void:
	if permission != "android.permission.CAMERA":
		return
	_camera_ok = granted
	if not granted and Store.setting("hand_wave"):
		Store.set_setting("hand_wave", false)
		message.emit("카메라를 쓸 수 없어서 손짓으로 넘기기를 껐습니다.", "", Callable())


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED:
		_hands_off = true
		_watch_hands(false)
	elif what == NOTIFICATION_APPLICATION_RESUMED:
		_hands_off = false


func _process(delta: float) -> void:
	_hold_volume(volume_turns_pages())
	_watch_hands(Store.setting("hand_wave") and _camera_ok and not _hands_off)
	if _hands:
		_hands_poll -= delta
		if _hands_poll <= 0.0:
			_hands_poll = 0.1
			var status: String = _hands.status()
			if status in ["no camera", "failed"]:
				_hands_off = true
				message.emit("앞 카메라를 쓸 수 없어서 손짓으로 넘기기를 멈췄습니다.", "", Callable())
			elif not flip.busy:
				match _hands.take():
					1: next_page()
					-1: previous_page()
	_idle += delta
	if _idle < 120.0 or speaker.playing or auto_turn:
		record.seconds += delta
		Store.touch()
	if _state == "press" and Time.get_ticks_msec() - _press_ms > 450:
		_start_selection()
	if not flip.busy and _state == "" and not _prepare_neighbour() and not indexed:
		_index_step()
	if speaker.playing:
		_follow_speech()
	if auto_turn and not flip.busy and not menu.shown and get_tree().get_nodes_in_group("sheet").is_empty():
		_auto_left -= delta
		if _auto_left <= 0.0:
			_auto_left = float(Store.setting("auto_seconds"))
			if not next_page():
				set_auto_turn(false)
	var minute: int = Time.get_datetime_dict_from_system().minute
	if minute != _minute and not flip.busy:
		_minute = minute
		refresh_page()


# ------------------------------------------------------------------ layout
func relayout() -> void:
	if size.x < 50.0 or size.y < 50.0:
		return
	clear_selection()
	flip.cancel()
	var m := flip.metrics
	m.size = size
	m.columns = 2 if Store.setting("two_pages") and size.x > size.y * 0.85 and size.x >= 680.0 else 1
	var side := "margin%d_" % m.columns
	m.left = float(Store.setting(side + "left"))
	m.right = float(Store.setting(side + "right"))
	var spare := maxf(0.0, (m.column_width() - m.left - m.right - 760.0) / 2.0) # keep lines readable on wide screens
	m.left += spare
	m.right += spare
	var bar: bool = Store.setting("status_bar")
	m.top = float(Store.setting(side + "top")) + (30.0 if bar else 6.0) + Ui.safe_top
	m.bottom = float(Store.setting(side + "bottom")) + (26.0 if bar else 6.0) + Ui.safe_bottom
	m.head_y = 18.0 + Ui.safe_top
	m.foot_y = size.y - 16.0 - Ui.safe_bottom
	_cfg = ChapterLayout.Config.new()
	_cfg.fonts = ReadingTheme.fonts(Store.setting("font"))
	_cfg.size = int(Store.setting("font_size"))
	_cfg.line_spacing = Store.setting("line_spacing")
	_cfg.paragraph_spacing = Store.setting("paragraph_spacing")
	_cfg.indent = Store.setting("indent")
	_cfg.justify = Store.setting("justify")
	var area := m.text_rect(0)
	_cfg.width = area.size.x
	_cfg.height = area.size.y
	for v in flip.views():
		v.fonts = _cfg.fonts
	flip.resize_pages(get_window().content_scale_factor)
	_layouts.clear()
	_layout_order.clear()
	_textures.clear()
	_texture_order.clear()
	page_counts.resize(book.spine.size())
	page_counts.fill(-1)
	indexed = false
	_index_at = 0
	_index_layout = null
	_ahead_at = -1
	go_to(chapter, _offset)


func layout_of(index: int) -> ChapterLayout:
	if not _layouts.has(index):
		var l := ChapterLayout.new(book, book.load_chapter(index), _cfg)
		l.run()
		_layouts[index] = l
		page_counts[index] = l.pages.size()
	_layout_order.erase(index)
	_layout_order.append(index)
	while _layout_order.size() > CACHE_CHAPTERS:
		_layouts.erase(_layout_order.pop_front())
	return _layouts[index]


## Lays out the next and previous chapter ahead of time, so that turning into them does not stall.
func _prepare_neighbour() -> bool:
	for c: int in [chapter + 1, chapter - 1]:
		if c < 0 or c >= book.spine.size() or _layouts.has(c):
			continue
		if _ahead_at != c:
			_ahead_at = c
			_ahead = ChapterLayout.new(book, book.load_chapter(c), _cfg)
		elif _ahead.run(6000):
			_layouts[c] = _ahead
			_layout_order.push_front(c) # older than the chapter being read
			page_counts[c] = _ahead.pages.size()
			_ahead_at = -1
		return true
	return false


## Counts pages in the background so that page numbers for the whole book become available.
func _index_step() -> void:
	while _index_layout == null and _index_at < page_counts.size() and page_counts[_index_at] >= 0:
		_index_at += 1
	if _index_at >= page_counts.size():
		indexed = true
		refresh_page()
		moved.emit()
		return
	if _index_layout == null:
		_index_layout = ChapterLayout.new(book, book.load_chapter(_index_at), _cfg)
	elif _index_layout.run(6000):
		page_counts[_index_at] = _index_layout.pages.size()
		_index_layout = null


func _texture(path: String, width: float) -> Texture2D:
	var px := ceilf(width * get_window().content_scale_factor)
	var key := "%s|%d" % [path, int(px)]
	if not _textures.has(key):
		var im := book.load_image(path, px)
		if im and im.get_width() > px * 1.5 and not im.is_compressed():
			im.resize(int(px), maxi(1, int(im.get_height() * px / im.get_width())), Image.INTERPOLATE_LANCZOS)
		_textures[key] = ImageTexture.create_from_image(im) if im else null
		_texture_order.append(key)
		if _texture_order.size() > 16:
			_textures.erase(_texture_order.pop_front())
	return _textures[key]


# ------------------------------------------------------------------ position
func _spread(c: int, p: int) -> PageView.Spread:
	var s := PageView.Spread.new()
	s.chapter = c
	s.page = p
	s.layout = layout_of(c)
	s.columns = flip.metrics.columns
	s.progress = _percent(s)
	var t := toc_index(c, _spread_end(s) - 1)
	s.title = book.toc[t].title if t >= 0 else book.title
	s.footer_left = Time.get_time_string_from_system().left(5)
	var n := page_number(c, p)
	s.footer_right = ("%d / %d · " % [n, page_total()] if indexed else "") + "%d%%" % roundi(s.progress * 100.0)
	s.bookmarked = _bookmark_in(s) >= 0
	return s


func _spread_end(s: PageView.Spread) -> int:
	return s.layout.pages[mini(s.page + s.columns, s.layout.pages.size()) - 1].end


func _percent(s: PageView.Spread) -> float:
	if s.chapter == book.spine.size() - 1 and s.page + s.columns >= s.layout.pages.size():
		return 1.0
	return position_percent(s.chapter, s.layout.pages[s.page].start, s.layout.chapter.text.length())


func position_percent(c: int, offset: int, length: int) -> float:
	var sum := 0.0
	for i in c:
		sum += book.weights[i]
	return (sum + book.weights[c] * offset / maxf(1.0, length)) / _weight_total


func page_number(c: int, p: int) -> int:
	var n := p + 1
	for i in c:
		n += maxi(0, page_counts[i])
	return n


func page_total() -> int:
	var n := 0
	for c in page_counts:
		n += maxi(0, c)
	return n


func current() -> PageView.Spread:
	return flip.view().spread


## Shows the page that contains a text position.
func go_to(c: int, offset: int) -> void:
	c = clampi(c, 0, book.spine.size() - 1)
	var l := layout_of(c)
	var p := l.page_of(offset)
	p -= p % flip.metrics.columns
	flip.show_spread(_spread(c, p))
	chapter = c
	page = p
	_offset = offset
	_moved()


func go_to_page(number: int) -> void:
	var n := number - 1
	for c in page_counts.size():
		if n < page_counts[c]:
			go_to(c, layout_of(c).pages[n].start)
			return
		n -= page_counts[c]


func go_to_percent(value: float) -> void:
	var at := value * _weight_total
	for c in book.weights.size():
		if at <= book.weights[c] or c == book.weights.size() - 1:
			go_to(c, int(at / book.weights[c] * layout_of(c).chapter.text.length()))
			return
		at -= book.weights[c]


## Jumps somewhere else and offers a way back.
func jump(c: int, offset: int) -> void:
	var from := Vector2i(chapter, _offset)
	go_to(c, offset)
	message.emit("이동했습니다.", "돌아가기", func() -> void:
		if is_inside_tree():
			go_to(from.x, from.y))


func follow(base: String, href: String) -> void:
	if href.begins_with("http://") or href.begins_with("https://"):
		Sheet.confirm(self, "링크 열기", "브라우저에서 이 주소를 엽니다.\n" + href, "열기", func() -> void: OS.shell_open(href))
		return
	var c := book.spine_index(book.resolve(base, href))
	if c >= 0:
		var frag := href.get_slice("#", 1).uri_decode() if href.contains("#") else ""
		jump(c, layout_of(c).chapter.anchors.get(frag, 0))


func toc_index(c: int, offset: int) -> int:
	var best := -1
	for i in book.toc.size():
		var tc := _toc_chapters[i]
		if tc < 0 or tc > c:
			continue
		if tc == c:
			var frag: String = book.toc[i].frag
			if not frag.is_empty() and layout_of(c).chapter.anchors.get(frag, 0) > offset:
				continue
		best = i
	return best


func go_to_toc(i: int) -> void:
	var c := _toc_chapters[i]
	if c >= 0:
		jump(c, layout_of(c).chapter.anchors.get(book.toc[i].frag, 0))


func step_toc(dir: int) -> void:
	var i := toc_index(chapter, _spread_end(current()) - 1) + dir
	if i >= 0 and i < book.toc.size() and _toc_chapters[i] >= 0:
		go_to(_toc_chapters[i], layout_of(_toc_chapters[i]).chapter.anchors.get(book.toc[i].frag, 0))


func _neighbour(dir: int) -> PageView.Spread:
	var cols := flip.metrics.columns
	var c := chapter
	var p := page + dir * cols
	if p >= 0 and p < layout_of(c).pages.size():
		return _spread(c, p)
	c += dir
	while c >= 0 and c < book.spine.size():
		var l := layout_of(c)
		if not l.chapter.blocks.is_empty(): # skip empty files
			var last := l.pages.size() - 1
			return _spread(c, 0 if dir > 0 else last - last % cols)
		c += dir
	return null


func next_page() -> bool:
	return _turn(1)


func previous_page() -> bool:
	return _turn(-1)


func _turn(dir: int) -> bool:
	flip.finish_now()
	clear_selection()
	var s := _neighbour(dir)
	if s == null:
		message.emit("마지막 페이지입니다." if dir > 0 else "첫 페이지입니다.", "", Callable())
		return false
	flip.turn(s, dir > 0)
	return true


func _on_turned(s: PageView.Spread) -> void:
	chapter = s.chapter
	page = s.page
	_offset = s.layout.pages[s.page].start
	_moved()


func _moved() -> void:
	record.chapter = chapter
	record.offset = _offset
	record.percent = current().progress
	_auto_left = float(Store.setting("auto_seconds"))
	Store.touch()
	moved.emit()


## Redraws the current page with fresh header, footer and marks.
func refresh_page() -> void:
	if current() == null or flip.busy:
		return
	flip.view().spread = _spread(chapter, page)
	_update_marks()


# ------------------------------------------------------------------ bookmarks and highlights
func _bookmark_in(s: PageView.Spread) -> int:
	var from := s.layout.pages[s.page].start
	var to := _spread_end(s)
	for i in record.bookmarks.size():
		var b: Dictionary = record.bookmarks[i]
		if int(b.chapter) == s.chapter and int(b.offset) >= from and int(b.offset) < to:
			return i
	return -1


func toggle_bookmark() -> void:
	var s := current()
	var i := _bookmark_in(s)
	if i >= 0:
		record.bookmarks.remove_at(i)
	else:
		var from := s.layout.pages[s.page].start
		record.bookmarks.append({"chapter": chapter, "offset": from, "text": _excerpt(s.layout.chapter.text, from, 60), "time": Time.get_unix_time_from_system()})
	Store.touch()
	refresh_page()
	moved.emit()


func is_bookmarked() -> bool:
	return current() != null and _bookmark_in(current()) >= 0


func _excerpt(text: String, from: int, length: int) -> String:
	return text.substr(from, length * 2).replace(Chapter.OBJECT, "").replace("\n", " ").strip_edges().left(length)


func selected_text() -> String:
	if selection.x < 0:
		return ""
	return layout_of(chapter).chapter.text.substr(selection.x, selection.y - selection.x).replace(Chapter.OBJECT, "").strip_edges()


func highlight_at(from: int, to: int) -> Dictionary:
	for h: Dictionary in record.highlights:
		if int(h.chapter) == chapter and int(h.start) < to and int(h.end) > from:
			return h
	return {}


## Creates a highlight on the selection or recolours the one below it.
func set_highlight(color: String, note: Variant = null) -> void:
	if selection.x < 0:
		return
	var h := highlight_at(selection.x, selection.y)
	if h.is_empty() or int(h.start) > selection.x or int(h.end) < selection.y:
		# replace the parts that the new selection covers
		for old: Dictionary in record.highlights.duplicate():
			if int(old.chapter) == chapter and int(old.start) >= selection.x and int(old.end) <= selection.y:
				if note == null and not old.note.is_empty():
					note = old.note
				record.highlights.erase(old)
		h = {"chapter": chapter, "start": selection.x, "end": selection.y, "color": color, "note": "", "text": selected_text(), "time": Time.get_unix_time_from_system()}
		record.highlights.append(h)
	h.color = color
	if note != null:
		h.note = note
	Store.touch()
	clear_selection()


func remove_highlight(h: Dictionary) -> void:
	record.highlights.erase(h)
	Store.touch()
	clear_selection()
	_update_marks()


# ------------------------------------------------------------------ selection
func _start_selection() -> void:
	var w := flip.view().word_at(_pos)
	if w == null or flip.busy:
		_state = "ignore"
		return
	_state = "select"
	menu.hide_bars()
	_anchor = w.text_range()
	selection = _anchor
	Input.vibrate_handheld(15)
	_update_marks()


func _extend_selection(pos: Vector2) -> void:
	var w := flip.view().word_at(pos, true)
	if w:
		var word := w.text_range()
		var s := Vector2i(mini(_anchor.x, word.x), maxi(_anchor.y, word.y))
		if s != selection:
			selection = s
			_update_marks()


func clear_selection() -> void:
	if selection.x < 0:
		return
	selection = Vector2i(-1, -1)
	menu.hide_selection()
	_update_marks()


func _end_selection() -> void:
	menu.show_selection(flip.view().range_rect(selection.x, selection.y))


func _handle_points() -> Array[Vector2]:
	var out: Array[Vector2] = []
	var s := current()
	if selection.x < 0 or s == null:
		return out
	var a := Vector2.INF
	var b := Vector2.INF
	for c in s.columns:
		if s.page + c >= s.layout.pages.size():
			break
		var o := flip.metrics.text_rect(c).position
		for w in s.layout.pages[s.page + c].words:
			if w.end > selection.x and w.start < selection.y and w.end > w.start:
				var y := o.y + w.y + w.size * 0.42
				if a == Vector2.INF:
					a = Vector2(o.x + w.x - 2.0, y)
				b = Vector2(o.x + w.x + w.w + 2.0, y)
	if a != Vector2.INF:
		out = [a, b]
	return out


func _draw_handles() -> void:
	for p in _handle_points():
		_handles.draw_circle(p + Vector2(0, 5), 7.0, Ui.accent(), true, -1.0, true)


func _update_marks() -> void:
	var marks := []
	if _speech_chapter >= 0 and _speech.x >= 0:
		marks.append([_speech_chapter, _speech.x, _speech.y, Color(Ui.accent(), 0.2)])
		if _speech_word >= 0:
			marks.append([_speech_chapter, _speech_word, _speech_word + 1, Color(Ui.accent(), 0.4)])
	if not _flash.is_empty():
		marks.append(_flash)
	if selection.x >= 0:
		marks.append([chapter, selection.x, selection.y, Color(0.25, 0.55, 0.95, 0.35)])
	for v in flip.views():
		v.marks = marks
	flip.repaint()
	_handles.queue_redraw()


## Marks a search result for a moment.
func flash(c: int, start: int, end: int) -> void:
	_flash = [c, start, end, Color(1.0, 0.6, 0.1, 0.5)]
	_update_marks()
	var mine := _flash
	await get_tree().create_timer(2.5).timeout
	if _flash == mine and is_inside_tree():
		_flash = []
		_update_marks()


# ------------------------------------------------------------------ input
func _input(e: InputEvent) -> void:
	# two fingers change the text size
	if e is InputEventScreenTouch:
		if e.pressed:
			_touches[e.index] = e.position
		else:
			_touches.erase(e.index)
			if _pinch > 0.0 and _touches.size() < 2:
				_pinch = 0.0
				_state = "ignore"
		if _touches.size() == 2 and get_tree().get_nodes_in_group("sheet").is_empty():
			if _state == "flip":
				flip.release(false)
			_state = "pinch"
			_pinch = _touch_distance()
	elif e is InputEventScreenDrag and _touches.has(e.index):
		_touches[e.index] = e.position
		if _state == "pinch" and _touches.size() >= 2:
			_pinch_step(_touch_distance() / maxf(1.0, _pinch))


func _touch_distance() -> float:
	var v := _touches.values()
	return (v[0] as Vector2).distance_to(v[1])


func _pinch_step(ratio: float) -> void:
	if ratio > 1.12 or ratio < 0.89:
		change_font_size(1 if ratio > 1.0 else -1)
		_pinch = _touch_distance()


func change_font_size(by: int) -> void:
	var s := clampi(int(Store.setting("font_size")) + by, 12, 48)
	Store.set_setting("font_size", s)
	message.emit("글자 크기 %d" % s, "", Callable())


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_pressed() or not get_tree().get_nodes_in_group("sheet").is_empty():
		return
	_idle = 0.0
	var key: Key = e.keycode
	if key in [KEY_VOLUMEDOWN, KEY_VOLUMEUP] and not volume_turns_pages():
		return
	if e.ctrl_pressed:
		match key:
			KEY_EQUAL, KEY_KP_ADD: change_font_size(1)
			KEY_MINUS, KEY_KP_SUBTRACT: change_font_size(-1)
			KEY_F: menu.open_search()
			KEY_C: menu.copy_selection()
			KEY_B: toggle_bookmark()
			_: return
		get_viewport().set_input_as_handled()
		return
	match key:
		KEY_RIGHT, KEY_PAGEDOWN, KEY_DOWN, KEY_SPACE, KEY_VOLUMEDOWN: next_page()
		KEY_LEFT, KEY_PAGEUP, KEY_UP, KEY_BACKSPACE, KEY_VOLUMEUP: previous_page()
		KEY_HOME: go_to(0, 0)
		KEY_END: go_to(book.spine.size() - 1, 1 << 30)
		KEY_ENTER, KEY_MENU: menu.toggle()
		KEY_F11:
			var w := get_window()
			w.mode = Window.MODE_WINDOWED if w.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
		_: return
	get_viewport().set_input_as_handled()


func _on_page_input(e: InputEvent) -> void:
	_idle = 0.0
	if e is InputEventMouseButton:
		match e.button_index:
			MOUSE_BUTTON_LEFT:
				if e.pressed:
					_pointer_down(e.position)
				else:
					_pointer_up(e.position)
			MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP:
				if e.pressed and not flip.busy:
					if e.ctrl_pressed:
						change_font_size(1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1)
					elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
						next_page()
					else:
						previous_page()
	elif e is InputEventMouseMotion and not _state.is_empty():
		_pointer_move(e.position, e.velocity.x)
	elif e is InputEventMagnifyGesture:
		if absf(e.factor - 1.0) > 0.02:
			change_font_size(1 if e.factor > 1.0 else -1)


func _pointer_down(pos: Vector2) -> void:
	if _state == "pinch":
		return
	flip.finish_now()
	_press = pos
	_pos = pos
	_press_ms = Time.get_ticks_msec()
	_speed = 0.0
	_state = "press"
	var points := _handle_points()
	for i in points.size():
		if pos.distance_to(points[i] + Vector2(0, 5)) < 24.0:
			# keep the other end fixed while this one is dragged
			_anchor = Vector2i(selection.y - 1, selection.y) if i == 0 else Vector2i(selection.x, selection.x + 1)
			menu.hide_selection()
			_state = "select"


func _pointer_move(pos: Vector2, speed: float) -> void:
	_pos = pos
	_speed = lerpf(_speed, speed, 0.5)
	var d := pos - _press
	match _state:
		"press":
			if d.length() < 8.0:
				return
			if _press.x < 40.0 and absf(d.y) > absf(d.x):
				_state = "bright"
			elif absf(d.x) > absf(d.y) * 0.6:
				_start_drag(d)
			else:
				_state = "ignore"
		"flip":
			flip.drag(pos)
		"bright":
			var b := clampf(float(Store.setting("brightness")) + (_press.y - pos.y) / size.y, 0.1, 1.0)
			_press = pos
			Store.set_setting("brightness", b)
			message.emit("밝기 %d%%" % roundi(b * 100.0), "", Callable())
		"select":
			_extend_selection(pos)


func _start_drag(d: Vector2) -> void:
	clear_selection()
	menu.hide_bars()
	_forward = d.x < 0.0
	var s := _neighbour(1 if _forward else -1)
	if s == null:
		message.emit("마지막 페이지입니다." if _forward else "첫 페이지입니다.", "", Callable())
		_state = "ignore"
		return
	_state = "flip"
	flip.begin(s, _forward, _press)
	flip.drag(_pos)


func _pointer_up(pos: Vector2) -> void:
	if _state == "press":
		_pointer_move(pos, _speed) # a very fast swipe may arrive without any movement in between
	var state := _state
	_state = ""
	match state:
		"press":
			_tap(pos)
		"flip":
			var toward := (-_speed if _forward else _speed)
			var way := _press.x - pos.x if _forward else pos.x - _press.x
			var quick := Time.get_ticks_msec() - _press_ms < 350 or toward > 120.0
			# a short flick is enough; a slow drag has to go a little further; moving back cancels
			flip.release(toward > -120.0 and way > (16.0 if quick else minf(size.x * 0.12, 60.0)), absf(_speed))
		"select":
			_end_selection()


func _tap(pos: Vector2) -> void:
	if selection.x >= 0:
		clear_selection()
		return
	if menu.shown:
		menu.hide_bars()
		return
	var w := flip.view().word_at(pos)
	if w:
		if not w.style.link.is_empty():
			follow(layout_of(chapter).chapter.path, w.style.link)
			return
		var h := highlight_at(w.start, w.end)
		if not h.is_empty():
			selection = Vector2i(int(h.start), int(h.end))
			_update_marks()
			_end_selection()
			return
	if pos.x < size.x * 0.3:
		previous_page()
	elif pos.x > size.x * 0.7:
		next_page()
	else:
		menu.toggle()


# ------------------------------------------------------------------ speech and automatic turning
func start_speech() -> void:
	set_auto_turn(false)
	var from := current().layout.pages[page].start
	if selection.x >= 0:
		from = selection.x
	clear_selection()
	_speech_chapter = chapter
	speaker.play(current().layout.chapter.text, from)
	menu.update_player()


func stop_speech() -> void:
	speaker.stop()
	_speech = Vector2i(-1, -1)
	_speech_word = -1
	_speech_chapter = -1
	_update_marks()
	menu.update_player()


## Turns the page before a sentence of the next one, or within a sentence that runs on
## so early that the new page lies flat when the voice gets there.
func _follow_speech() -> void:
	var s := current()
	if s == null or _speech_chapter != s.chapter or flip.busy or speaker.paused:
		return
	var end := _spread_end(s)
	if _speech.x >= end or speaker.time_until(end) <= flip.turn_time() + 0.2: # a little spare for painting the page
		next_page()


func _on_sentence(start: int, end: int) -> void:
	_speech = Vector2i(start, end)
	_speech_word = -1
	_follow_speech()
	_update_marks()


func _on_spoken_word(offset: int) -> void:
	_speech_word = offset
	_update_marks()


func _on_chapter_spoken() -> void:
	var c := _speech_chapter + 1
	while c < book.spine.size() and layout_of(c).chapter.blocks.is_empty():
		c += 1
	if c >= book.spine.size():
		stop_speech()
		return
	if chapter == c - 1 and page + flip.metrics.columns >= layout_of(chapter).pages.size():
		next_page()
	else:
		go_to(c, 0)
	_speech_chapter = c
	_speech = Vector2i(-1, -1)
	speaker.play(layout_of(c).chapter.text, 0)


func set_auto_turn(on: bool) -> void:
	if on and speaker.playing:
		stop_speech()
	auto_turn = on
	_auto_left = float(Store.setting("auto_seconds"))
	menu.update_player()


# ------------------------------------------------------------------ settings
func _remember() -> void:
	for k: String in LAYOUT_KEYS + ["theme"]:
		_snapshot[k] = Store.setting(k)


func _on_settings() -> void:
	_apply_light()
	if Store.setting("hand_wave") and OS.get_name() == "Android" and not _camera_ok:
		OS.request_permission("android.permission.CAMERA")
	DisplayServer.screen_set_keep_on(Store.setting("keep_awake"))
	var old := _snapshot.duplicate()
	_remember()
	for k: String in LAYOUT_KEYS:
		if old[k] != _snapshot[k]:
			relayout()
			break
	if old.theme != _snapshot.theme:
		refresh_page()
		menu.rebuild.call_deferred()


func _apply_light() -> void:
	_shade.color = Color(0, 0, 0, (1.0 - float(Store.setting("brightness"))) * 0.85)
	_warm.color = Color(1.0, 0.52, 0.08, float(Store.setting("warmth")) * 0.35)
