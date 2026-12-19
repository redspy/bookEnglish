class_name FreeBooks
extends Node
## Finds free books at Project Gutenberg and puts them on the shelf. Lives inside its sheet.

signal read_requested(id: String)

const SHELVES := {
	"인기 있는 책": "/ebooks/search.opds/?query=l.en&sort_order=downloads",
	"어린이 그림책": "/ebooks/bookshelf/22.opds",
	"동화와 신화": "/ebooks/bookshelf/216.opds",
	"어린이와 청소년 책": "/ebooks/bookshelf/636.opds",
	"새로 들어온 책": "/ebooks/search.opds/?query=l.en&sort_order=release_date",
}

static var site := "https://www.gutenberg.org"

var sheet: Sheet
var _tabs := HFlowContainer.new()
var _field := LineEdit.new()
var _list_request: HTTPRequest


static func open(host: Control) -> FreeBooks:
	var f := FreeBooks.new()
	f.sheet = Sheet.open(host, "무료 책", "full")
	f.sheet.add_child(f)
	return f


func _ready() -> void:
	if FileAccess.file_exists(_part_file()): # left over when the app was closed during a download
		DirAccess.remove_absolute(_part_file())
	_field.placeholder_text = "영어로 찾기: peter rabbit, sherlock holmes"
	_field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_field.clear_button_enabled = true
	_field.text_submitted.connect(func(_t: String) -> void: _search())
	sheet.add_fixed(Ui.row([_field, Ui.icon_button("search", "무료 책 찾기", _search)], 4))
	sheet.add_fixed(_tabs)
	sheet.body.add_theme_constant_override("separation", 2)
	_show_shelf(SHELVES.keys()[0])


func _part_file() -> String:
	return Store.book_file("download") + ".part"


func _search() -> void:
	var words := _field.text.strip_edges()
	if not words.is_empty():
		_field.release_focus() # hides the keyboard
		_fill_tabs("")
		_load_list("/ebooks/search.opds/?query=" + (words + " l.en").uri_encode())


func _show_shelf(shelf: String) -> void:
	_field.text = ""
	_fill_tabs(shelf)
	_load_list(SHELVES[shelf])


func _fill_tabs(chosen: String) -> void:
	Ui.clear(_tabs)
	for key: String in SHELVES:
		var b := Ui.button(key, _show_shelf.bind(key), "Primary" if key == chosen else "Flat")
		b.custom_minimum_size.y = 38
		_tabs.add_child(b)


func _request(parent: Node, address: String, file := "") -> HTTPRequest:
	var h := HTTPRequest.new()
	h.use_threads = true
	h.download_file = file
	h.timeout = 30.0 if file.is_empty() else 0.0 # a large book may take longer; _download watches it
	h.body_size_limit = (8 if file.is_empty() else 300) << 20
	parent.add_child(h)
	var url := site + address if address.begins_with("/") else address
	if h.request(url, ["User-Agent: BookEnglish/1.5 (e-book reader)"]) != OK:
		h.request_completed.emit.call_deferred(HTTPRequest.RESULT_CANT_CONNECT, 0, PackedStringArray(), PackedByteArray())
	return h


static func _problem(result: int, code: int) -> String:
	match result:
		HTTPRequest.RESULT_SUCCESS:
			return "" if code == 200 else "받아 오지 못했습니다. 잠시 뒤 다시 해 주세요. (%d)" % code
		HTTPRequest.RESULT_CANT_RESOLVE, HTTPRequest.RESULT_CANT_CONNECT:
			return "인터넷에 연결할 수 없습니다. 와이파이나 데이터를 확인해 주세요."
		HTTPRequest.RESULT_TLS_HANDSHAKE_ERROR:
			return "안전하게 연결할 수 없습니다. 기기의 날짜와 시간이 맞는지 확인해 주세요."
		HTTPRequest.RESULT_DOWNLOAD_FILE_CANT_OPEN, HTTPRequest.RESULT_DOWNLOAD_FILE_WRITE_ERROR:
			return "책을 저장할 수 없습니다. 저장 공간을 확인해 주세요."
	return "받아 오지 못했습니다. 잠시 뒤 다시 해 주세요."


## Shows the list at `address`, or adds it below the present one.
func _load_list(address: String, more := false) -> void:
	if _list_request: # only the latest choice counts
		_list_request.queue_free()
	if not more:
		Ui.clear(sheet.body)
		sheet.scroll_to_top()
	var note := Ui.label("목록을 받는 중입니다…", "Dim", true)
	sheet.body.add_child(note)
	var h := _request(self, address)
	_list_request = h
	h.request_completed.connect(func(result: int, code: int, _headers: PackedStringArray, data: PackedByteArray) -> void:
		h.queue_free()
		_list_request = null
		note.queue_free()
		var problem := _problem(result, code)
		if not problem.is_empty():
			var box := VBoxContainer.new()
			box.add_child(Ui.label(problem, "", true))
			box.add_child(Ui.button("다시 하기", func() -> void:
				box.queue_free()
				_load_list(address, more), "Primary"))
			sheet.body.add_child(box)
			return
		var found := Catalog.listing(data.get_string_from_utf8())
		for e: Dictionary in found.entries:
			sheet.body.add_child(_entry(e))
		if not found.next.is_empty():
			var b := Ui.button("더 보기", func() -> void: pass)
			b.pressed.connect(func() -> void:
				b.queue_free()
				_load_list(found.next, true))
			sheet.body.add_child(b)
		elif found.entries.is_empty() and not more:
			sheet.body.add_child(Ui.label("찾은 책이 없습니다. 영어 이름으로 찾아 보세요.", "", true)))


func _entry(e: Dictionary) -> Button:
	var b := Ui.button("", _open_book.bind(e), "Flat")
	b.tooltip_text = e.title
	b.custom_minimum_size.y = 62
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for l: Label in [Ui.label(e.title), Ui.label(e.author, "Dim")]:
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		l.visible = not l.text.is_empty()
		v.add_child(l)
	b.add_child(v)
	return b


func _open_book(e: Dictionary) -> void:
	var s := Sheet.open(sheet, "책 정보", "dialog")
	s.body.add_child(Ui.label(e.title, "Title", true))
	var note := Ui.label("책 정보를 받는 중입니다…", "Dim", true)
	s.body.add_child(note)
	var h := _request(s, e.href)
	var answer: Array = await h.request_completed
	h.queue_free()
	var problem := _problem(answer[0], answer[1])
	var b := {} if not problem.is_empty() else Catalog.book((answer[3] as PackedByteArray).get_string_from_utf8())
	if b.is_empty():
		note.text = problem if not problem.is_empty() else "이 책은 EPUB 파일이 없습니다."
		return
	Ui.clear(s.body)
	if not b.cover.is_empty():
		_load_cover(s, b.cover)
	s.body.add_child(Ui.label(b.title, "Title", true))
	if not b.author.is_empty():
		s.body.add_child(Ui.label(b.author, "Dim", true))
	var facts := "언어: %s · 그림: %s" % ["영어" if b.language == "English" else b.language, "있을 수 있음" if b.pictures else "없음"]
	if b.size > 0:
		facts += " · 크기: " + ("%d KB" % (b.size / 1024) if b.size < 1 << 20 else "%.1f MB" % (b.size / 1048576.0))
	if b.ease >= 0.0:
		facts = "읽기 난이도: %s (%d점, 높을수록 쉬움)\n" % [Catalog.ease_name(b.ease), roundi(b.ease)] + facts
	s.body.add_child(Ui.label(facts, "", true))
	var action := VBoxContainer.new()
	action.add_child(Ui.button("서재에 넣기", func() -> void: _download(s, b, action), "Primary", "plus"))
	s.body.add_child(action)
	if not b.summary.is_empty():
		s.body.add_child(Ui.label(b.summary, "", true))
	s.body.add_child(Ui.label("미국에서 저작권이 끝난 책입니다. 다른 나라에서는 다를 수 있습니다." if b.rights.begins_with("Public domain") else "저작권: " + b.rights, "Dim", true))


func _load_cover(s: Sheet, address: String) -> void:
	var t := TextureRect.new()
	t.custom_minimum_size = Vector2(0, 170) # kept free, so that nothing jumps when the picture arrives
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.body.add_child(t)
	var h := _request(s, address)
	var answer: Array = await h.request_completed
	h.queue_free()
	var data: PackedByteArray = answer[3]
	var im := Image.new()
	if answer[0] == HTTPRequest.RESULT_SUCCESS and answer[1] == 200 and data.size() > 3 and data[0] == 0xff and data[1] == 0xd8 and im.load_jpg_from_buffer(data) == OK:
		im.generate_mipmaps()
		t.texture = ImageTexture.create_from_image(im)
	else:
		t.hide()


## Closing the sheet `s` stops the download.
func _download(s: Sheet, b: Dictionary, action: VBoxContainer) -> void:
	Ui.clear(action)
	var note := Ui.label("내려받는 중입니다…", "Dim", true)
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size.y = 6
	bar.max_value = maxf(1.0, b.size)
	action.add_child(note)
	action.add_child(bar)
	var h := _request(s, b.epub, _part_file())
	var watch := Timer.new()
	var state := {"bytes": 0, "idle": 0.0}
	watch.wait_time = 0.25
	watch.autostart = true
	h.add_child(watch)
	watch.timeout.connect(func() -> void:
		var got := h.get_downloaded_bytes()
		state.idle = state.idle + watch.wait_time if got == state.bytes else 0.0
		state.bytes = got
		bar.value = got
		if state.idle > 30.0:
			watch.stop()
			h.cancel_request()
			h.request_completed.emit(HTTPRequest.RESULT_TIMEOUT, 0, PackedStringArray(), PackedByteArray()))
	var answer: Array = await h.request_completed
	h.queue_free()
	var problem := _problem(answer[0], answer[1])
	var id := ""
	if problem.is_empty():
		var r: Dictionary = Store.import_epub(_part_file())
		id = r.id
		problem = r.message
	if FileAccess.file_exists(_part_file()):
		DirAccess.remove_absolute(_part_file())
	Ui.clear(action)
	if id.is_empty():
		action.add_child(Ui.label(problem, "", true))
		action.add_child(Ui.button("다시 하기", func() -> void: _download(s, b, action), "Primary"))
		return
	action.add_child(Ui.label("서재에 넣었습니다." if problem.is_empty() else problem, "", true))
	action.add_child(Ui.button("지금 읽기", func() -> void:
		s.close()
		sheet.close()
		read_requested.emit(id), "Primary", "book"))
