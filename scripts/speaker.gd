class_name Speaker
extends Node
## Reads a chapter aloud sentence by sentence with the voices of the operating system.

signal sentence_started(start: int, end: int)
signal word_reached(offset: int)
signal finished ## the text given to play() has been read to its end
signal failed(message: String)

var playing := false
var paused := false
var _text := ""
var _at := 0
var _end := 0
var _start := 0
var _id := 0
var _single := false


func _ready() -> void:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return
	# the callbacks may arrive on another thread
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_ENDED, func(id: int) -> void: _on_ended.call_deferred(id))
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_BOUNDARY, func(pos: int, id: int) -> void: _on_word.call_deferred(pos, id))


## Script callbacks left behind in the display server crash the engine when it shuts down.
func _exit_tree() -> void:
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()
		for event: int in [DisplayServer.TTS_UTTERANCE_ENDED, DisplayServer.TTS_UTTERANCE_BOUNDARY]:
			DisplayServer.tts_set_utterance_callback(event, Callable())


func available() -> bool:
	return DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH) and not DisplayServer.tts_get_voices().is_empty()


func play(text: String, from: int) -> void:
	stop()
	if not available():
		failed.emit("이 기기에 설치된 음성이 없습니다.")
		return
	_text = text
	_at = from
	_single = false
	playing = true
	_next()


## Says a short piece once, such as a selected word.
func say(text: String) -> void:
	stop()
	if not available():
		failed.emit("이 기기에 설치된 음성이 없습니다.")
		return
	_single = true
	_speak(text)


func stop() -> void:
	playing = false
	paused = false
	_id += 1
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()


func toggle_pause() -> void:
	if not playing:
		return
	paused = not paused
	if paused: # restart the sentence later: not every platform can pause
		_id += 1
		DisplayServer.tts_stop()
	else:
		_at = _start
		_next()


## Speaks the current sentence again, used after the speed changed.
func restart_sentence() -> void:
	if playing and not paused:
		_id += 1
		DisplayServer.tts_stop()
		_at = _start
		_next()


func _next() -> void:
	while _at < _text.length() and (_text.unicode_at(_at) <= 32 or _text[_at] == Chapter.OBJECT or _text.unicode_at(_at) == 0xA0):
		_at += 1
	if _at >= _text.length():
		playing = false
		finished.emit()
		return
	_start = _at
	_end = sentence_end(_text, _at)
	_at = _end
	sentence_started.emit(_start, _end)
	if playing and not paused:
		_speak(_text.substr(_start, _end - _start))


static func sentence_end(text: String, from: int) -> int:
	var i := from
	var n := text.length()
	while i < n:
		var c := text[i]
		if c == "\n":
			return i
		if c in ".!?…。！？":
			while i + 1 < n and text[i + 1] in ".!?…”’\"')」』":
				i += 1
			if i + 1 >= n or text.unicode_at(i + 1) <= 32 or c in "。！？":
				return i + 1
		i += 1
	return n


func _speak(s: String) -> void:
	_id += 1
	DisplayServer.tts_speak(s, _voice(s), 80, 1.0, Store.setting("tts_rate"), _id, true)


func _voice(s: String) -> String:
	var lang := "en"
	for ch in s:
		var c := ch.unicode_at(0)
		if c >= 0xAC00 and c <= 0xD7A3:
			lang = "ko"
			break
		if c >= 0x3040 and c <= 0x30FF:
			lang = "ja"
			break
	var voices := DisplayServer.tts_get_voices_for_language(lang)
	return voices[0] if not voices.is_empty() else DisplayServer.tts_get_voices()[0].id


func _on_ended(id: int) -> void:
	if id == _id and playing and not paused and not _single:
		_next()


func _on_word(pos: int, id: int) -> void:
	if id == _id and playing and not _single:
		word_reached.emit(_start + pos)
