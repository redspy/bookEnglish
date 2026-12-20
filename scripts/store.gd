extends Node
## Library, settings and reading records. Everything lives in one JSON file plus copied books.

signal library_changed
signal settings_changed

const DEFAULTS := {
	"theme": "paper", "day_theme": "paper", "font": "andika", "font_size": 21, "line_spacing": 1.5, "paragraph_spacing": 0.6,
	# page margins, kept separately for the one-page and the two-page view
	"margin1_left": 26, "margin1_right": 26, "margin1_top": 16, "margin1_bottom": 16,
	"margin2_left": 26, "margin2_right": 26, "margin2_top": 16, "margin2_bottom": 16,
	"indent": true, "justify": true, "brightness": 1.0, "warmth": 0.0, "flip": "curl", "flip_time": 0.6, "two_pages": true, "status_bar": true,
	"keep_awake": true, "volume_keys": true, "hand_wave": false, "wave_sensitivity": "1", "auto_seconds": 20, "tts_rate": 1.0, "tts_voice": "0", "sort": "recent", "filter": "all",
}
## Settings that a book can keep for itself; all others always count for the whole app.
const VIEW_KEYS := ["theme", "day_theme", "font", "font_size", "line_spacing", "paragraph_spacing",
	"margin1_left", "margin1_right", "margin1_top", "margin1_bottom", "margin2_left", "margin2_right", "margin2_top", "margin2_bottom",
	"indent", "justify", "flip", "flip_time", "two_pages", "status_bar"]
const BUILTIN_DIR := "res://books"

var root := "user://"
var settings := {}
var books := {} ## id -> record
var _dirty := false
var _reading := "" ## the open book, whose own view settings count
var _dict := {}
var _known_builtins: Array = []


func _enter_tree() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--data="): # lets tests run without touching the real library
			root = a.trim_prefix("--data=").trim_suffix("/") + "/"
	for d in ["books", "covers"]:
		DirAccess.make_dir_recursive_absolute(root + d)
	_load()
	_install_builtins(false)


func _ready() -> void:
	var t := Timer.new()
	t.wait_time = 3.0
	t.autostart = true
	t.timeout.connect(flush)
	add_child(t)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_EXIT_TREE:
		flush()


func touch() -> void:
	_dirty = true


func flush() -> void:
	if not _dirty:
		return
	var path := root + "library.json"
	var f := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if f == null:
		push_warning("Cannot save library: %s" % error_string(FileAccess.get_open_error()))
		return
	f.store_string(JSON.stringify({"version": 1, "settings": settings, "books": books, "builtins": _known_builtins}, "\t"))
	f.close()
	if DirAccess.rename_absolute(path + ".tmp", path) == OK:
		_dirty = false


func setting(key: String) -> Variant:
	return _own_view().get(key, settings.get(key, DEFAULTS[key]))


func set_setting(key: String, value: Variant) -> void:
	if setting(key) == value:
		return
	if key in VIEW_KEYS and has_own_view():
		_own_view()[key] = value
	else:
		settings[key] = value
	touch()
	settings_changed.emit()


func _own_view() -> Dictionary:
	return books[_reading].get("view", {}) if books.has(_reading) else {}


## Tells which book is open, "" for none.
func set_reading(id: String) -> void:
	_reading = id
	settings_changed.emit()


func has_own_view() -> bool:
	return not _own_view().is_empty()


## Gives the open book its own copy of the view settings, or returns it to the shared ones.
func set_own_view(on: bool) -> void:
	if on == has_own_view() or not books.has(_reading):
		return
	if on:
		var view := {}
		for key: String in VIEW_KEYS:
			view[key] = setting(key)
		books[_reading].view = view
	else:
		books[_reading].erase("view")
	touch()
	settings_changed.emit()


## Makes the view of the open book the shared one and drops what other books kept for themselves.
func use_view_for_all() -> void:
	for key: String in VIEW_KEYS:
		settings[key] = setting(key)
	for id: String in books:
		books[id].erase("view")
	touch()
	settings_changed.emit()


func book_file(id: String) -> String:
	return root + "books/" + id + ".epub"


func cover_file(id: String) -> String:
	return root + "covers/" + id + ".png"


## Copies an EPUB into the library. Returns {ok, message, id}.
func import_epub(path: String, builtin := false) -> Dictionary:
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.is_empty():
		return {"ok": false, "message": "파일을 읽을 수 없습니다.", "id": ""}
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	ctx.update(bytes)
	var id := ctx.finish().hex_encode()
	if books.has(id):
		return {"ok": false, "message": "이미 서재에 있는 책입니다.", "id": id}
	var target := book_file(id)
	var f := FileAccess.open(target, FileAccess.WRITE)
	if f == null or not f.store_buffer(bytes):
		return {"ok": false, "message": "책을 저장할 수 없습니다. 저장 공간을 확인해 주세요.", "id": ""}
	f.close()
	var book := EpubBook.new()
	if not book.open(target):
		book.close()
		DirAccess.remove_absolute(target)
		return {"ok": false, "message": book.error, "id": ""}
	var cover := book.cover_path()
	if not cover.is_empty():
		var im := book.load_image(cover, 480.0)
		if im:
			if im.is_compressed():
				im.decompress()
			if im.get_width() > 480:
				im.resize(480, maxi(1, im.get_height() * 480 / im.get_width()), Image.INTERPOLATE_LANCZOS)
			im.save_png(cover_file(id))
	books[id] = {
		"title": book.title, "author": book.author, "language": book.language, "description": book.description, "builtin": builtin,
		"added": Time.get_unix_time_from_system(), "opened": 0.0, "favorite": false, "chapter": 0, "offset": 0, "percent": 0.0,
		"seconds": 0.0, "bookmarks": [], "highlights": [],
	}
	book.close()
	touch()
	flush()
	library_changed.emit()
	return {"ok": true, "message": "", "id": id}


func remove_book(id: String) -> void:
	books.erase(id)
	for p: String in [book_file(id), cover_file(id)]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	touch()
	flush()
	library_changed.emit()


func restore_builtins() -> void:
	_install_builtins(true)


## Korean meaning of an English word, or "" when it is not in the small built-in dictionary.
func lookup(word: String) -> String:
	if _dict.is_empty():
		_dict = JSON.parse_string(FileAccess.get_file_as_string("res://assets/dict.json"))
	var w := clean_word(word).to_lower().replace("'", "’")
	var forms := [w, w.trim_suffix("’s")]
	if w.ends_with("s"):
		forms.append_array([w.left(-1), w.left(-2)])
	if w.ends_with("ies"):
		forms.append(w.left(-3) + "y")
	if w.ends_with("ing"):
		forms.append_array([w.left(-3), w.left(-3) + "e", w.left(-4)])
	if w.ends_with("ed"):
		forms.append_array([w.left(-2), w.left(-1), w.left(-3)])
	for f: String in forms:
		if _dict.has(f):
			return _dict[f]
	return ""


func clean_word(word: String) -> String:
	const EDGE := " .,!?;:\"'“”‘’()[]{}<>…—–-*"
	return word.lstrip(EDGE).rstrip(EDGE)


func _install_builtins(all: bool) -> void:
	for f in DirAccess.get_files_at(BUILTIN_DIR):
		if f.ends_with(".epub") and (all or not f in _known_builtins):
			var id: String = import_epub(BUILTIN_DIR + "/" + f, true).id
			if not f in _known_builtins:
				_known_builtins.append(f)
				touch()
				var before := f.trim_prefix("lv1-") if f.begins_with("lv1-") else f.replace("b-", "-") if f.ends_with("-ko.epub") else f
				if before != f and before in _known_builtins and books.has(id):
					_replace_old_builtin(id, all)


## Up to 1.6.0 the books of level 1 had no level in their names, and 1.9.0 had harder Korean books. The new copy takes over the reading record of
## the old one, and is dropped when the reader had deleted the old one.
func _replace_old_builtin(id: String, keep: bool) -> void:
	var title: String = books[id].title
	for old: String in books:
		if old != id and books[old].get("builtin", false) and books[old].title == title.trim_prefix("LV.1 "):
			books[id] = books[old]
			books[id].title = title
			remove_book(old)
			return
	if not keep:
		remove_book(id)


func _load() -> void:
	var path := root + "library.json"
	if not FileAccess.file_exists(path):
		return
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
		# keep the damaged file for recovery instead of silently overwriting it
		DirAccess.rename_absolute(path, path + ".broken")
		push_warning("library.json is damaged; kept as library.json.broken")
		return
	settings = json.data.get("settings", {})
	if settings.has("margin"): # up to 1.1.1 one value served all sides
		for key: String in ["margin1_left", "margin1_right", "margin2_left", "margin2_right"]:
			settings[key] = settings.margin
		settings.erase("margin")
	_known_builtins = json.data.get("builtins", [])
	var all: Dictionary = json.data.get("books", {})
	for id: String in all:
		if FileAccess.file_exists(book_file(id)):
			books[id] = all[id]
