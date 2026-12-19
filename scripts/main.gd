extends Control
## Switches between the bookshelf and the reader, and handles importing.

var library: LibraryView
var reader: ReaderView
var _toast_box: PanelContainer
var _toast_tween: Tween


func _ready() -> void:
	_setup_window()
	if OS.has_feature("mobile"):
		get_window().size_changed.connect(_measure_screen) # rotating, folding and unfolding
	Ui.dark = ReadingTheme.is_dark()
	get_window().theme = Ui.make_theme()
	library = LibraryView.new()
	library.open_requested.connect(open_book)
	library.import_requested.connect(_choose_files)
	library.free_requested.connect(func() -> void: FreeBooks.open(self).read_requested.connect(open_book))
	add_child(library)
	Store.settings_changed.connect(_on_settings)
	get_window().files_dropped.connect(import_files)


func _setup_window() -> void:
	var w := get_window()
	var mobile := OS.has_feature("mobile")
	if mobile:
		_measure_screen()
	else:
		var scale := clampf(DisplayServer.screen_get_dpi() / 96.0, 1.0, 4.0)
		w.content_scale_factor = scale
		w.min_size = Vector2i(Vector2(340, 480) * scale)
		if scale > 1.0 and not OS.get_cmdline_args().has("--resolution"):
			w.size = (Vector2i(Vector2(w.size) * scale)).min(DisplayServer.screen_get_usable_rect().size - Vector2i(40, 80))
			w.move_to_center()


func _measure_screen() -> void:
	var scale := clampf(DisplayServer.screen_get_dpi() / 160.0, 1.0, 4.0)
	var safe := DisplayServer.get_display_safe_area()
	var top := maxf(0.0, safe.position.y / scale)
	var bottom := maxf(0.0, (get_window().size.y - safe.end.y) / scale)
	var changed := top != Ui.safe_top or bottom != Ui.safe_bottom
	Ui.safe_top = top
	Ui.safe_bottom = bottom
	if get_window().content_scale_factor != scale:
		get_window().content_scale_factor = scale
	if changed and library:
		library.rebuild()
		if reader:
			reader.relayout()
			reader.menu.rebuild()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_go_back()


func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo() and e.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		if reader or not get_tree().get_nodes_in_group("sheet").is_empty():
			_go_back()


func _go_back() -> void:
	var sheets := get_tree().get_nodes_in_group("sheet")
	if not sheets.is_empty():
		(sheets[-1] as Sheet).close()
	elif reader:
		if not reader.handle_back():
			close_book()
	else:
		Store.flush()
		get_tree().quit()


func open_book(id: String) -> void:
	if reader:
		return
	var book := EpubBook.new()
	if not book.open(Store.book_file(id)):
		toast(book.error)
		return
	Store.set_reading(id)
	reader = ReaderView.new()
	reader.setup(id, book)
	reader.closed.connect(close_book)
	reader.message.connect(toast)
	add_child(reader)
	library.visible = false


func close_book() -> void:
	if reader == null:
		return
	reader.shutdown()
	reader.queue_free()
	reader = null
	Store.set_reading("")
	library.visible = true
	library.refresh()
	Store.flush()


func _on_settings() -> void:
	if Ui.dark == ReadingTheme.is_dark():
		return
	Ui.dark = ReadingTheme.is_dark()
	get_window().theme = Ui.make_theme()
	library.rebuild()


func _choose_files() -> void:
	var filters := PackedStringArray(["*.epub;EPUB 책;application/epub+zip"])
	if DisplayServer.has_feature(DisplayServer.FEATURE_NATIVE_DIALOG_FILE):
		DisplayServer.file_dialog_show("EPUB 가져오기", OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS), "", false, DisplayServer.FILE_DIALOG_MODE_OPEN_FILES, filters,
			func(ok: bool, paths: PackedStringArray, _filter: int) -> void:
				if ok:
					import_files.call_deferred(paths))
		return
	var d := FileDialog.new()
	d.file_mode = FileDialog.FILE_MODE_OPEN_FILES
	d.access = FileDialog.ACCESS_FILESYSTEM
	d.filters = PackedStringArray(["*.epub;EPUB"])
	d.files_selected.connect(import_files)
	d.visibility_changed.connect(func() -> void:
		if not d.visible:
			d.queue_free())
	add_child(d)
	d.popup_centered_ratio(0.8)


func import_files(paths: PackedStringArray) -> void:
	var added := 0
	var problem := ""
	for p in paths:
		# content:// addresses on Android carry no reliable extension; the parser decides
		if not p.begins_with("content://") and p.get_extension().to_lower() != "epub":
			problem = "EPUB 파일만 가져올 수 있습니다."
			continue
		var r: Dictionary = Store.import_epub(p)
		if r.ok:
			added += 1
		else:
			problem = r.message
	if added > 0:
		toast("책 %d권을 서재에 넣었습니다.%s" % [added, "" if problem.is_empty() else "\n일부 파일: " + problem])
	elif not problem.is_empty():
		toast(problem)


func toast(text: String, action := "", on_action := Callable()) -> void:
	if _toast_box:
		_toast_box.queue_free()
	_toast_box = PanelContainer.new()
	_toast_box.add_theme_stylebox_override("panel", Ui.box(Color(Ui.text(), 0.95), 12, Vector2(16, 10)))
	var l := Ui.label(text)
	l.add_theme_color_override("font_color", Ui.surface())
	var h := Ui.row([l])
	if not action.is_empty():
		var b := Ui.button(action, func() -> void:
			_toast_box.hide()
			on_action.call(), "Primary")
		h.add_child(b)
	_toast_box.add_child(h)
	_toast_box.mouse_filter = MOUSE_FILTER_IGNORE if action.is_empty() else MOUSE_FILTER_STOP
	_toast_box.z_index = 30 # below sheets
	add_child(_toast_box)
	_toast_box.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	_toast_box.grow_horizontal = GROW_DIRECTION_BOTH
	_toast_box.grow_vertical = GROW_DIRECTION_BEGIN
	_toast_box.offset_bottom = -90.0 - Ui.safe_bottom
	_toast_box.offset_top = _toast_box.offset_bottom
	if _toast_tween:
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_interval(5.0 if not action.is_empty() else 2.2)
	_toast_tween.tween_property(_toast_box, "modulate:a", 0.0, 0.3)
	_toast_tween.tween_callback(_toast_box.hide)
