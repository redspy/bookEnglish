extends Control
## Drives the real app with pointer events and saves pictures.
## godot --path . --resolution 520x900 res://tests/ui_test.tscn -- --data=DIR --fixtures=DIR --shots=DIR --part=portrait|landscape|novel


## Ends the run at the first script error instead of waiting for a timeout.
class Guard extends Logger:
	var hit := false

	func _log_error(_f: String, _file: String, _l: int, _code: String, _why: String, _ed: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT:
			hit = true


var guard := Guard.new()
var args := {}
var main: Node
var fails := 0


func check(ok: bool, what: String) -> void:
	print("ok   " if ok else "FAIL ", what)
	if not ok:
		fails += 1


func _process(_delta: float) -> void:
	if guard.hit or Time.get_ticks_msec() > 55000:
		print("FAIL stopped by ", "a script error" if guard.hit else "the time limit")
		OS.remove_logger(guard)
		get_tree().quit(1)


func _ready() -> void:
	OS.add_logger(guard)
	WordFinder.site = "http://nowhere.invalid/%s"
	for a in OS.get_cmdline_user_args():
		args[a.get_slice("=", 0).trim_prefix("--")] = a.get_slice("=", 1)
	main = load("res://main.tscn").instantiate()
	add_child(main)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	await wait(0.6)
	await call(args.part)
	print("%s done, %d failed" % [args.part, fails])
	OS.remove_logger(guard) # a script logger must not outlive the script engine
	get_tree().quit(1 if fails else 0)


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func shot(n: String) -> void:
	main.queue_redraw() # nothing is drawn while the picture does not change
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s-%s.png" % [args.shots, args.part, n])


func press(p: Vector2, down := true) -> void:
	var k := get_window().content_scale_factor
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
	e.pressed = down
	e.position = p * k
	e.global_position = e.position
	get_viewport().push_input(e)


func move(p: Vector2, v := Vector2.ZERO) -> void:
	var k := get_window().content_scale_factor
	var e := InputEventMouseMotion.new()
	e.position = p * k
	e.global_position = e.position
	e.velocity = v * k
	e.button_mask = MOUSE_BUTTON_MASK_LEFT
	get_viewport().push_input(e)


func tap(p: Vector2) -> void:
	press(p)
	await wait(0.05)
	press(p, false)
	await wait(0.1)


func find_button(root: Node, text: String) -> Button:
	for b: Button in root.find_children("*", "Button", true, false):
		if (b.text == text or b.tooltip_text == text) and b.is_visible_in_tree():
			return b
	return null


func click(root: Node, text: String) -> void:
	var b := find_button(root, text)
	check(b != null, "button " + text)
	if b:
		await tap(b.get_global_rect().get_center())
		await wait(0.3)


func id_of(title: String) -> String:
	for id: String in Store.books:
		if Store.books[id].title == title:
			return id
	return ""


func portrait() -> void:
	var s: Vector2 = main.size
	await shot("01-library")
	main.open_book(id_of("LV.1 The Red Ball"))
	await wait(0.6)
	var r: ReaderView = main.reader
	await shot("02-cover")
	await tap(Vector2(s.x * 0.9, s.y * 0.5))
	await wait(1.0)
	check(r.chapter == 1 and r.page == 0, "tap right turns page")
	await shot("03-page1")
	check(r.indexed and r.page_total() == 11, "11 pages, got %d" % r.page_total())
	# drag slowly and look at the curl
	press(Vector2(s.x * 0.95, s.y * 0.85))
	for i in 12:
		move(Vector2(s.x * (0.95 - 0.035 * i), s.y * (0.85 - 0.012 * i)))
		await wait(0.02)
	await wait(0.1)
	await shot("04-curl")
	press(Vector2(s.x * 0.5, s.y * 0.7), false)
	await wait(0.9)
	check(r.page == 1, "drag turns page")
	press(Vector2(s.x * 0.8, s.y * 0.8))
	for i in 5:
		move(Vector2(s.x * 0.8 - 6 * i, s.y * 0.8))
		await wait(0.1)
	press(Vector2(s.x * 0.8 - 24, s.y * 0.8), false)
	await wait(0.9)
	check(r.page == 1 and not r.flip.busy, "slow short drag springs back")
	press(Vector2(s.x * 0.8, s.y * 0.8))
	for x: float in [0.7, 0.5, 0.4, 0.55]:
		move(Vector2(s.x * x, s.y * 0.8), Vector2(600 if x == 0.55 else -300, 0))
		await wait(0.03)
	press(Vector2(s.x * 0.6, s.y * 0.8), false)
	await wait(0.9)
	check(r.page == 1, "moving back cancels")
	press(Vector2(s.x * 0.6, s.y * 0.5))
	await wait(0.03)
	move(Vector2(s.x * 0.6 - 12, s.y * 0.5 + 8))
	await wait(0.03)
	press(Vector2(s.x * 0.6 - 24, s.y * 0.5 + 12), false)
	await wait(0.9)
	check(r.page == 2, "short flick turns page")
	press(Vector2(s.x * 0.6, s.y * 0.5))
	press(Vector2(s.x * 0.6 + 40, s.y * 0.5), false) # no movement events at all
	await wait(0.9)
	check(r.page == 1, "flick back turns back")
	press(Vector2(s.x * 0.2, s.y * 0.8))
	for i in 10:
		move(Vector2(s.x * (0.2 + 0.05 * i), s.y * 0.8))
		await wait(0.02)
	await shot("05-curl-back")
	press(Vector2(s.x * 0.7, s.y * 0.8), false)
	await wait(0.9)
	check(r.page == 0, "drag right goes back")
	for i in 3: # fast taps must all count
		await tap(Vector2(s.x * 0.9, s.y * 0.5))
	await wait(0.9)
	check(r.page == 3, "quick taps, page %d" % r.page)
	# selection
	var w: ChapterLayout.Word = null
	for x in r.current().layout.pages[3].words:
		if x.text == "kicks":
			w = x
	var o := r.flip.metrics.text_rect(0).position
	var p := o + Vector2(w.x + w.w / 2, w.y - 5)
	press(p)
	await wait(0.7)
	press(p, false)
	await wait(0.3)
	check(r.selected_text() == "kicks", "long press selects word")
	await shot("06-select")
	await meaning_from_internet(r)
	await click(r.menu, "하이라이트")
	check(r.record.highlights.size() == 1, "highlight stored")
	await tap(p)
	await wait(0.3)
	await click(r.menu, "메모")
	var edit: TextEdit = r.menu.find_children("*", "TextEdit", true, false)[0]
	edit.text = "찼다!"
	await shot("07-note")
	await click(r.menu, "저장")
	check(r.record.highlights.size() == 1 and r.record.highlights[0].note == "찼다!", "note stored")
	# menu
	await tap(s * Vector2(0.5, 0.75))
	await wait(0.4)
	check(r.menu.shown, "middle tap opens the menu")
	await click(r.menu, "책갈피")
	check(r.record.bookmarks.size() == 1 and r.is_bookmarked(), "bookmark stored")
	await shot("08-menu")
	await click(r.menu, "목차")
	await shot("09-contents")
	await click(r.menu, "하이라이트")
	await shot("10-highlights")
	await click(r.menu, "목차")
	await click(r.menu, "10. Good Dog!")
	await wait(0.3)
	check(r.page == 9 and r.record.percent == 1.0, "contents jump, finished")
	await tap(s * Vector2(0.5, 0.75))
	await click(r.menu, "본문 찾기")
	var line: LineEdit = r.menu.find_children("*", "LineEdit", true, false)[0]
	line.text = "apple"
	line.text_submitted.emit("apple")
	await wait(0.4)
	await shot("11-search")
	for b: Button in r.menu.find_children("*", "Button", true, false):
		if b.text.contains("an apple"):
			await tap(b.get_global_rect().get_center())
			break
	await wait(0.4)
	check(r.page == 5, "search jump")
	await shot("12-found")
	await tap(s * Vector2(0.5, 0.75))
	await click(r.menu, "보기 설정")
	await shot("13-settings")
	await click(r.menu, "밤")
	await wait(0.4)
	await shot("14-night-settings")
	check(Ui.dark, "dark theme")
	main._go_back()
	await wait(0.3)
	await shot("15-night")
	Store.set_setting("theme", "paper")
	Store.set_setting("font_size", 34)
	await wait(0.3)
	check(r.page_number(1, r.page) > 6, "bigger text keeps the place")
	await shot("16-big")
	Store.set_setting("font_size", 21)
	for mode: String in ["slide", "cover", "fade", "none"]:
		Store.set_setting("flip", mode)
		var before := r.page
		r.next_page()
		await wait(0.3)
		await shot("17-" + mode)
		await wait(0.6)
		check(r.page == before + 1, "flip " + mode)
	Store.set_setting("flip", "curl")
	r.go_to(1, 0)
	Store.set_setting("auto_seconds", 5)
	r.set_auto_turn(true)
	r._auto_left = 0.3
	var at := r.page
	await wait(1.4)
	check(r.page == at + 1, "automatic turning")
	main.close_book()
	await wait(0.4)
	await shot("19-library-after")
	check(main.library.visible and main.reader == null, "back in library")


func landscape() -> void:
	await shot("01-library")
	main.open_book(id_of("LV.1 A Rainy Day"))
	await wait(0.6)
	var r: ReaderView = main.reader
	check(r.flip.metrics.columns == 2, "two columns")
	r.next_page()
	await wait(1.0)
	await shot("02-spread")
	for tall: bool in [true, false]:
		r.next_page()
		for i in 4:
			await wait(0.13)
			await shot("03-flip%d-%d" % [int(tall), i])
		await wait(0.6)
	check(r.page == 4, "spreads advance by two, page %d" % r.page)
	r.previous_page()
	await wait(0.3)
	await shot("04-back")
	await wait(0.7)
	check(r.page == 2, "back by two")
	get_window().size = Vector2i(600, 900)
	await wait(0.5)
	check(r.flip.metrics.columns == 1 and r.page == 2, "resize to one column keeps page")


func novel() -> void:
	main.import_files(PackedStringArray([args.fixtures + "/novel.epub", args.fixtures + "/drm.epub"]))
	await wait(0.5)
	await shot("01-import")
	main.open_book(id_of("Long & Winding"))
	await wait(0.4)
	var r: ReaderView = main.reader
	check(r.page_total() >= 0, "open")
	r.next_page()
	await wait(0.9)
	await shot("02-special")
	var sp := r.layout_of(1)
	for w in sp.pages[0].words:
		if w.style.link == "#fn1":
			await tap(r.flip.metrics.text_rect(0).position + Vector2(w.x + 2, w.y))
			break
	await wait(0.3)
	check(r.page == sp.page_of(sp.chapter.anchors.fn1), "footnote link")
	await click(main, "돌아가기")
	check(r.page == 0, "way back")
	r.next_page()
	await wait(0.9)
	await shot("03-special2")
	r.go_to(5, 900)
	var t0 := Time.get_ticks_msec()
	while not r.indexed and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().process_frame
	print("indexed %d pages in %d ms" % [r.page_total(), Time.get_ticks_msec() - t0])
	check(r.indexed and r.page_total() > 100, "page numbers known")
	await shot("04-text")
	r.go_to_page(r.page_total())
	check(r.record.percent == 1.0, "last page")
	r.go_to_page(50)
	check(r.page_number(r.chapter, r.page) == 50, "page 50")
	var place := Vector2i(r.chapter, r.page)
	main.close_book()
	await wait(0.2)
	main.open_book(id_of("Long & Winding"))
	await wait(0.3)
	check(Vector2i(main.reader.chapter, main.reader.page) == place, "reopens at the same place")


# short runs that look for trouble when the program ends
func speech() -> void:
	main.open_book(id_of("LV.1 The Red Ball"))
	await wait(0.6)
	var r: ReaderView = main.reader
	r.go_to(1, 0)
	r.start_speech()
	if r.speaker.available():
		await wait(1.2)
		check(r.speaker.playing and r._speech.x >= 0, "speech runs")
		await shot("18-speech")
		var t0 := Time.get_ticks_msec()
		while r.page == 0 and Time.get_ticks_msec() - t0 < 20000:
			await wait(0.2)
		print("speech reached page %d after %d ms, sentence %s" % [r.page, Time.get_ticks_msec() - t0, r._speech])
		check(r.page >= 1, "speech turns pages, page %d" % r.page)
	else:
		print("no voices installed, speech skipped")
	r.stop_speech()


## The voice is silent while a page turns between sentences, and a sentence that runs on finds the new page in place.
func speech_turns() -> void:
	main.import_files(PackedStringArray([args.fixtures + "/novel.epub"]))
	var books := {"between": "LV.1 The Red Ball", "within": "Long & Winding"}
	for kind: String in books:
		main.open_book(id_of(books[kind]))
		await wait(0.3)
		if not main.reader.speaker.available():
			print("no voices installed, speech skipped")
			return
		var edge := page_edge(main.reader, kind)
		check(not edge.is_empty(), "page edge %s sentences found" % kind)
		if not edge.is_empty():
			await speak_over(main.reader, kind, edge)
		main.close_book()
		await wait(0.1)


## [chapter, start of the last sentence on a page, start of the next page]
func page_edge(r: ReaderView, kind: String) -> Array:
	for c in r.book.spine.size():
		var l := r.layout_of(c)
		var text := l.chapter.text
		for p in range(1, l.pages.size()):
			var edge: int = l.pages[p].start
			var from := 0
			while from < edge:
				var e := Speaker.sentence_end(text, from)
				var next := maxi(e, from + 1)
				while next < text.length() and text.unicode_at(next) <= 32:
					next += 1
				if next >= edge and from >= l.pages[p - 1].start and edge - from > 12 and edge - from < 150 and (e <= edge if kind == "between" else e - edge > 8):
					return [c, from, edge]
				from = next
	return []


func speak_over(r: ReaderView, kind: String, at: Array) -> void:
	r.go_to(at[0], at[1])
	await wait(0.2)
	var first := r.page
	var edge: int = at[2]
	var times := [0, 0] # when the new page lay flat, when the voice got there
	r.speaker.word_reached.connect(func(offset: int) -> void:
		if offset >= edge and times[1] == 0:
			times[1] = Time.get_ticks_msec())
	r._speech_chapter = r.chapter
	r.speaker.play(r.current().layout.chapter.text, at[1])
	var silent := true
	var t0 := Time.get_ticks_msec()
	while 0 in times and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().process_frame
		if r.page > first and times[0] == 0:
			times[0] = Time.get_ticks_msec()
		if r.flip.busy and r.speaker._start >= edge and not r.speaker._waiting:
			silent = false
	r.stop_speech()
	print("%s sentences, %s: the voice came %d ms after the page" % [kind, at, times[1] - times[0]])
	check(not 0 in times, "page and voice arrive, %s" % kind)
	check(silent, "no new sentence while the page turns, %s" % kind)
	check(times[1] - times[0] > (0 if kind == "between" else -350), "the page is there in time, %s" % kind)


## The page hangs on the finger wherever it is taken.
func curl2() -> void:
	await curl()


func curl() -> void:
	main.import_files(PackedStringArray([args.fixtures + "/novel.epub"]))
	main.open_book(id_of("Long & Winding"))
	await wait(0.5)
	var r: ReaderView = main.reader
	var s := r.size
	var two := r.flip.metrics.columns == 2
	r.go_to(3, 3000)
	await wait(0.3)
	# name: [from, to] as parts of the screen
	var ways := {
		"bottom": [Vector2(0.92, 0.9), Vector2(0.55, 0.78)], "middle": [Vector2(0.92, 0.5), Vector2(0.55, 0.5)],
		"top": [Vector2(0.92, 0.1), Vector2(0.55, 0.25)], "down": [Vector2(0.9, 0.45), Vector2(0.5, 0.62)],
		"inside": [Vector2(0.6, 0.8), Vector2(0.25, 0.7)], "back": [Vector2(0.1, 0.85), Vector2(0.5, 0.7)],
	}
	for n: String in ways:
		var from: Vector2 = ways[n][0] * s
		var to: Vector2 = ways[n][1] * s
		var last := Vector2.INF
		var jump := 0.0
		press(from)
		for i in 31:
			move(from.lerp(to, i / 30.0))
			await get_tree().process_frame
			if r.flip.busy:
				if last.is_finite():
					jump = maxf(jump, last.distance_to(r.flip._at))
				last = r.flip._at
		await wait(0.05)
		check(r.flip.busy and r._state == "flip", "dragging, " + n)
		var want := to if n != "back" or two else Vector2(2.0 * to.x - s.x, r.flip._at.y)
		check(r.flip._at.distance_to(want) < 1.0, "page under the finger, %s: %s for %s" % [n, r.flip._at, want])
		check(jump < from.distance_to(to) / 30.0 * 6.5, "no jump, %s: %.1f" % [n, jump])
		await shot("curl-" + n)
		move(from, Vector2(3000 if n != "back" else -3000, 0)) # carry it back and let go
		press(from, false)
		await wait(0.9)
		check(not r.flip.busy, "lies flat again, " + n)
	# a quick flick goes on as fast as the finger, a tap takes the usual time
	var took := []
	for quick: bool in [true, false]:
		var before := r.page
		var t0 := Time.get_ticks_msec()
		if quick:
			press(Vector2(s.x * 0.9, s.y * 0.5))
			for i in 4:
				move(Vector2(s.x * (0.9 - 0.06 * i), s.y * 0.5), Vector2(-4000, 0))
				await get_tree().process_frame
			press(Vector2(s.x * 0.7, s.y * 0.5), false)
		else:
			await tap(Vector2(s.x * 0.95, s.y * 0.5))
		while r.page == before and Time.get_ticks_msec() - t0 < 3000:
			await get_tree().process_frame
		took.append(Time.get_ticks_msec() - t0)
	print("flick %d ms, tap %d ms" % took)
	check(took[0] < took[1] and took[1] < 1500, "flick is faster than a tap")


func word_span(r: ReaderView, column: int) -> Vector2:
	var o := r.flip.metrics.text_rect(column).position.x
	var out := Vector2(INF, 0)
	for w in r.current().layout.pages[r.page + column].words:
		out = Vector2(minf(out.x, o + w.x), maxf(out.y, o + w.x + w.w))
	return out


func margins() -> void:
	main.import_files(PackedStringArray([args.fixtures + "/novel.epub"]))
	main.open_book(id_of("Long & Winding"))
	await wait(0.6)
	var r: ReaderView = main.reader
	r.go_to(5, 3000)
	check(r.flip.metrics.columns == 2, "two pages")
	for k: Array in [["margin2_left", 48], ["margin2_right", 12], ["margin2_top", 60], ["margin2_bottom", 80], ["margin1_left", 8], ["margin1_right", 60]]:
		Store.set_setting(k[0], k[1])
	await wait(0.2)
	var half: float = r.size.x / 2.0
	for c in 2:
		var s := word_span(r, c)
		check(absf(s.x - c * half - 48.0) < 1.0 and absf((c + 1) * half - s.y - 12.0) < 1.0, "page %d margins: %s" % [c, s])
	check(r.flip.metrics.text_rect(0).position.y == 90.0 and r.flip.metrics.bottom == 106.0, "top and bottom")
	await shot("01-two")
	r.menu.open_settings()
	await wait(0.4)
	var scroll: ScrollContainer = r.menu.find_children("*", "ScrollContainer", true, false)[0]
	scroll.ensure_control_visible(find_button(r.menu, "두쪽 보기").get_parent().get_parent())
	await wait(0.2)
	await shot("02-settings")
	var plus: Array = r.menu.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.icon == Ui.icon("plus"))
	check(plus.size() >= 7, "steppers")
	await click(r.menu, "한쪽 보기")
	await shot("03-settings-one")
	check(Store.setting("margin2_left") == 48, "views keep their own values")
	main._go_back()
	get_window().size = Vector2i(600, 900)
	await wait(0.6)
	var one := word_span(r, 0)
	check(r.flip.metrics.columns == 1 and absf(one.x - 8.0) < 1.0 and absf(r.size.x - one.y - 60.0) < 1.0, "one page margins: %s" % one)
	await shot("04-one")


func hold(p: Vector2, s: float) -> void:
	move(p)
	press(p)
	await wait(s)
	press(p, false)
	await wait(0.4)


func sheets() -> int:
	return get_tree().get_nodes_in_group("sheet").size()


func shelf() -> void:
	main.library.refresh()
	await wait(0.2)
	await click(main.library, "책 메뉴")
	check(sheets() == 1 and main.reader == null, "menu button opens the menu, not the book")
	await shot("01-menu")
	main._go_back()
	await wait(0.2)
	var cover: Control = find_button(main.library, "책 메뉴").get_parent().get_child(0)
	var at := cover.get_global_rect().get_center()
	await hold(at, 0.7)
	check(sheets() == 1 and main.reader == null, "holding a book opens the menu")
	main._go_back()
	await wait(0.2)
	press(at)
	for i in 14:
		move(at - Vector2(0, 6 * i))
		await wait(0.04)
	press(at - Vector2(0, 84), false)
	await wait(0.3)
	check(sheets() == 0, "no menu after moving")
	if main.reader == null:
		await tap(at)
	await wait(0.5)
	check(main.reader != null, "tap opens the book")
	main.close_book()
	await wait(0.3)
	# view settings for one book or for all
	var a := id_of("LV.1 The Red Ball")
	var b := id_of("LV.1 I See a Cat")
	main.open_book(a)
	await wait(0.4)
	main.reader.menu.open_settings()
	await wait(0.4)
	await shot("02-settings")
	await click(main.reader.menu, "이 설정을 모든 책에 적용")
	check(sheets() == 0, "sheet closes")
	Store.set_own_view(true)
	Store.set_setting("font_size", 30)
	Store.set_setting("theme", "night")
	Store.set_setting("brightness", 0.8)
	await wait(0.2)
	check(main.reader._cfg.size == 30 and Ui.dark, "own settings count in this book")
	main.close_book()
	await wait(0.2)
	check(Store.setting("font_size") == 21 and not Ui.dark and Store.setting("brightness") == 0.8, "other books keep the shared settings")
	main.open_book(b)
	await wait(0.4)
	check(main.reader._cfg.size == 21, "other book unchanged")
	Store.set_own_view(true)
	Store.set_setting("font_size", 40)
	main.close_book()
	main.open_book(a)
	await wait(0.4)
	main.reader.menu.open_settings()
	await wait(0.4)
	await shot("03-own")
	await click(main.reader.menu, "이 설정을 모든 책에 적용")
	main.close_book()
	main.open_book(b)
	await wait(0.4)
	check(main.reader._cfg.size == 30 and not Store.has_own_view(), "applied to all books")
	# volume keys
	var r: ReaderView = main.reader
	check(r.volume_turns_pages() and r._volume_held, "volume keys belong to the reader")
	r.menu.open_settings()
	await wait(0.2)
	check(not r._volume_held, "volume is free while a sheet is open")
	main._go_back()
	Store.set_setting("volume_keys", false)
	await wait(0.2)
	check(not r._volume_held, "volume is free when switched off")


func fonts() -> void:
	var bg := ColorRect.new()
	bg.color = Color.WHITE
	bg.size = size
	bg.z_index = 90
	add_child(bg)
	var y := 4.0
	var seen := {}
	for key: String in ReadingTheme.FONTS:
		var f := ReadingTheme.fonts(key)
		var widths := []
		for i in 4:
			var l := Label.new()
			l.text = "%s: The quick brown fox — “it’s” café 12 가을 하늘 똠방각하" % key
			l.add_theme_font_override("font", f[i])
			l.add_theme_font_size_override("font_size", 23)
			l.add_theme_color_override("font_color", Color.BLACK)
			l.position = Vector2(8, y)
			bg.add_child(l)
			y += 29
			widths.append(f[i].get_string_size("Hamburgefonstiv", HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x)
			for c in "Aé“”’—…가똠힣":
				check(f[i].has_char(c.unicode_at(0)), "%s %d has %s" % [key, i, c])
		seen[snappedf(widths[0], 0.1)] = true
		# the Korean fonts have equal widths in both weights, so compare the files as well
		check(absf(widths[0] - widths[1]) > 0.5 or f[0].base_font != f[1].base_font, "%s bold is different: %s" % [key, widths])
		y += 6
	check(seen.size() == ReadingTheme.FONTS.size(), "all fonts differ: %s" % [seen.keys()])
	await shot("all")


func korean() -> void:
	main.import_files(PackedStringArray([args.fixtures + "/korean.epub"]))
	Store.set_setting("font", "kopub")
	Store.set_setting("font_size", 16)
	main.open_book(id_of("한국어 책"))
	await wait(3.0)
	var r: ReaderView = main.reader
	var part: ChapterLayout.Word = null
	for w in r.current().layout.pages[0].words:
		if w.whole.y > 0 and part == null:
			part = w
	check(part != null, "a word is broken between syllables")
	await shot("page")
	await hold(r.flip.metrics.text_rect(0).position + Vector2(part.x + part.w / 2.0, part.y - 4.0), 0.7)
	check(r.selection == part.whole, "holding a part selects the whole word: " + r.selected_text())


func textbook() -> void:
	await shot("01-library")
	main.open_book(id_of("LV.1 I See a Cat"))
	await wait(0.6)
	await shot("02-cover")
	main.reader.next_page()
	await wait(1.0)
	check(main.reader.page_total() == 11, "11 pages")
	await shot("03-page")
	main.reader.go_to_page(5)
	await shot("04-page")
	var d: Dictionary = Store.books[id_of("LV.1 I See a Cat")]
	check(d.title == "LV.1 I See a Cat" and not d.description.is_empty(), "metadata")


func exit_none() -> void:
	await wait(0.3)


func exit_open() -> void:
	main.open_book(id_of("LV.1 A Rainy Day"))
	await wait(0.5)


func exit_turned() -> void:
	await exit_open()
	main.reader.next_page()
	await wait(1.0)


func exit_closed() -> void:
	await exit_turned()
	main.close_book()
	await wait(0.5)


## The toolbar of a selection shows the meaning that comes from the internet by itself.
func meaning_from_internet(r: ReaderView) -> void:
	var web := FakeSite.new()
	add_child(web)
	web.server.listen(0, "127.0.0.1")
	WordFinder.site = "http://127.0.0.1:%d/%%s" % web.server.get_local_port()
	var query := "/w/api.php?action=query&format=json&formatversion=2&prop=revisions&rvprop=content&rvslots=main&titles="
	var page := func(title: String, text: String) -> PackedByteArray:
		return JSON.stringify({"query": {"pages": [{"title": title, "revisions": [{"slots": {"main": {"content": "==English==\n===Verb===\n" + text}}}]}]}}).to_utf8_buffer()
	var area := r.flip.view().range_rect(r.selection.x, r.selection.y)
	Store._dict = {"the": "그"} # as if the app did not know the word
	r.menu.show_selection(area)
	await wait(0.5)
	check(meaning_shown(r) == "kicks  뜻을 받지 못했습니다. 인터넷 연결을 확인해 주세요.", "without an answer: " + meaning_shown(r))
	web.pages["/en" + query + "kicks|kicks/translations".uri_encode()] = page.call("kicks", "# {{infl of|en|kick||s-verb-form}}")
	web.pages["/en" + query + "kick|kick/translations".uri_encode()] = page.call("kick", "* Korean: {{t|ko|걷어차다}}, {{t|ko|발로 차다}}")
	r.menu.show_selection(area)
	await wait(0.5)
	check(meaning_shown(r) == "kicks  (kick) 동사 걷어차다, 발로 차다  (Wiktionary)", "meaning from the internet: " + meaning_shown(r))
	var place := r.menu._select.get_global_rect()
	check(not place.intersects(area) and get_viewport_rect().encloses(place), "the toolbar stays beside the word")
	await shot("06-select-online")
	Store._dict = {}
	r.menu.show_selection(area)
	await wait(0.2)
	web.queue_free()
	WordFinder.site = "http://nowhere.invalid/%s"


func meaning_shown(r: ReaderView) -> String:
	return (r.menu._select.find_children("*", "Label", true, false)[0] as Label).text


## Answers like Project Gutenberg, from this computer.
class FakeSite extends Node:
	var server := TCPServer.new()
	var pages := {} # path -> bytes
	var asked := PackedStringArray()
	var _open := []

	func _process(_delta: float) -> void:
		while server.is_connection_available():
			_open.append([server.take_connection(), ""])
		for c: Array in _open.duplicate():
			var s: StreamPeerTCP = c[0]
			s.poll()
			if s.get_status() != StreamPeerTCP.STATUS_CONNECTED:
				_open.erase(c)
				continue
			if s.get_available_bytes() > 0:
				c[1] += s.get_utf8_string(s.get_available_bytes())
			if not (c[1] as String).contains("\r\n\r\n"):
				continue
			var path := (c[1] as String).get_slice(" ", 1)
			c[1] = ""
			asked.append(path)
			var data: PackedByteArray = pages.get(path, PackedByteArray())
			s.put_data(("HTTP/1.1 %s\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % ["200 OK" if pages.has(path) else "404 Not Found", data.size()]).to_utf8_buffer())
			s.put_data(data)


func free_books() -> void:
	var web := FakeSite.new()
	add_child(web)
	check(web.server.listen(0, "127.0.0.1") == OK, "test server")
	FreeBooks.site = "http://127.0.0.1:%d" % web.server.get_local_port()
	var entry := "<entry><title>%s</title><content type=\"text\">%s</content><link href=\"/ebooks/%d.opds\"/></entry>"
	var first := "<feed><link rel=\"next\" href=\"/more\"/>"
	for i in 25:
		first += entry % ["Book %d with a rather long name that does not fit on one line of a phone" % i if i % 5 == 1 else "Book %d" % i, "" if i == 3 else "Some Writer", i + 1]
	web.pages[FreeBooks.SHELVES.values()[0]] = (first + "</feed>").to_utf8_buffer()
	web.pages["/more"] = ("<feed>" + entry % ["The Last One", "X", 99] + "</feed>").to_utf8_buffer()
	web.pages["/ebooks/search.opds/?query=long%20%26%20winding%20l.en"] = ("<feed>" + entry % ["Long & Winding".xml_escape(), "A. Writer", 7] + entry % ["Broken", "B", 8] + "</feed>").to_utf8_buffer()
	web.pages["/ebooks/search.opds/?query=nothing%20l.en"] = "<feed><entry><title>No records found.</title></entry></feed>".to_utf8_buffer()
	var page := "<feed><entry><title>Long &amp; Winding</title><content><p>Author: Writer, A., 1850-1910</p><p>Language: English</p><p>Reading Level: Reading ease score: 85.0 (6th grade).</p><p>Summary: " + "A story about a long road. ".repeat(12) + "</p></content><rights>Public domain in the USA.</rights><link type=\"application/epub+zip\" rel=\"http://opds-spec.org/acquisition\" length=\"90000\" href=\"/%s\"/></entry></feed>"
	web.pages["/ebooks/7.opds"] = (page % "7.epub3.images").to_utf8_buffer()
	web.pages["/ebooks/8.opds"] = (page % "8.epub3.images").to_utf8_buffer()
	web.pages["/7.epub3.images"] = FileAccess.get_file_as_bytes(args.fixtures + "/novel.epub")
	web.pages["/8.epub3.images"] = FileAccess.get_file_as_bytes(args.fixtures + "/broken.epub")
	await click(main, "무료 책")
	await wait(0.5)
	check(sheets() == 1 and find_button(main, "Book 3") != null, "list of a shelf")
	await shot("01-list")
	var more := find_button(main, "더 보기")
	check(more != null, "more button")
	more.pressed.emit()
	await wait(0.4)
	check(find_button(main, "The Last One") != null and find_button(main, "Book 3") != null and find_button(main, "더 보기") == null, "more books are added below")
	await click(main, "동화와 신화")
	await wait(0.4)
	check(find_button(main, "다시 하기") != null and find_button(main, "Book 3") == null, "an error can be tried again")
	var field: LineEdit = main.find_children("*", "FreeBooks", true, false)[0]._field
	field.text = "nothing"
	field.text_submitted.emit(field.text)
	await wait(0.4)
	check(find_button(main, "No records found.") == null and find_button(main, "다시 하기") == null, "nothing found")
	await shot("02-nothing")
	field.text = " long & winding "
	await click(main, "무료 책 찾기")
	await wait(0.4)
	await click(main, "Broken")
	await wait(0.3)
	await click(main, "서재에 넣기")
	await wait(0.6)
	check(find_button(main, "지금 읽기") == null and find_button(main, "다시 하기") != null and Store.books.size() == 36, "a damaged book is refused")
	main._go_back()
	await wait(0.2)
	check(sheets() == 1, "back closes only the book's page")
	await click(main, "Long & Winding")
	await wait(0.3)
	await shot("03-book")
	await click(main, "서재에 넣기")
	await wait(0.6)
	check(Store.books.size() == 37 and not FileAccess.file_exists(Store.book_file("download") + ".part"), "downloaded to the shelf")
	await shot("04-added")
	await click(main, "지금 읽기")
	await wait(0.6)
	check(sheets() == 0 and main.reader != null and Store.books[id_of("Long & Winding")].opened > 0.0, "reads the new book")
	main.close_book()
	web.server.stop()
	FreeBooks.site = "http://nowhere.invalid"
	await wait(0.4)
	var bar := find_button(main, "가져오기").get_global_rect()
	check(bar.end.x <= main.size.x - 13.0, "the bar of the shelf fits, ends at %.0f of %.0f" % [bar.end.x, main.size.x])
	await click(main, "무료 책")
	check(sheets() == 1, "opens again")
	var from := Time.get_ticks_msec()
	while find_button(main, "다시 하기") == null and Time.get_ticks_msec() - from < 15000:
		await wait(0.2)
	check(find_button(main, "다시 하기") != null, "message without internet after %d ms" % (Time.get_ticks_msec() - from))
	await shot("05-offline")
	main._go_back()
