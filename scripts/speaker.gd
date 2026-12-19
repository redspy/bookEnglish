class_name Speaker
extends Node
## Reads a chapter aloud sentence by sentence with the voices of the operating system.

signal sentence_started(start: int, end: int)
signal word_reached(offset: int)
signal finished ## the text given to play() has been read to its end
signal failed(message: String)

var hold := Callable() ## the next sentence waits as long as this returns true, such as while a page turns
var playing := false
var paused := false
var _text := ""
var _at := 0
var _end := 0
var _start := 0
var _id := 0
var _single := false
var _waiting := false ## the sentence is chosen but not spoken yet
var _began := 0 ## when the voice started the sentence, in ms
var _heard := 0 ## last known place of the voice ...
var _heard_ms := 0 ## ... and when it was there
var _pace := {"en": 14.0, "ko": 7.0, "ja": 7.0} ## letters per second at normal speed, corrected while reading


func _ready() -> void:
	if not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return
	# the callbacks may arrive on another thread
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_STARTED, func(id: int) -> void: _on_began.call_deferred(id))
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_ENDED, func(id: int) -> void: _on_ended.call_deferred(id))
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_BOUNDARY, func(pos: int, id: int) -> void: _on_word.call_deferred(pos, id))


## Script callbacks left behind in the display server crash the engine when it shuts down.
func _exit_tree() -> void:
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()
		for event: int in [DisplayServer.TTS_UTTERANCE_STARTED, DisplayServer.TTS_UTTERANCE_ENDED, DisplayServer.TTS_UTTERANCE_BOUNDARY]:
			DisplayServer.tts_set_utterance_callback(event, Callable())


func _process(_delta: float) -> void:
	if _waiting and not hold.call():
		_waiting = false
		_speak_sentence()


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
	_waiting = false
	_id += 1
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()


func toggle_pause() -> void:
	if not playing:
		return
	paused = not paused
	if paused: # restart the sentence later: not every platform can pause
		_waiting = false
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
	_heard = _start
	_heard_ms = Time.get_ticks_msec()
	sentence_started.emit(_start, _end)
	_waiting = playing and not paused and hold.is_valid() and hold.call()
	if playing and not paused and not _waiting:
		_speak_sentence()


func _speak_sentence() -> void:
	_speak(_text.substr(_start, _end - _start))
	_on_began(_id)


## Seconds until the voice gets to `offset`; INF when the sentence being spoken ends before it.
## Not every voice reports its words, so the place is estimated from the last one that is known.
func time_until(offset: int) -> float:
	if not playing or paused or _waiting or offset >= _end:
		return INF
	var pace: float = _pace[_language(_text.substr(_start, _end - _start))] * Store.setting("tts_rate")
	return (offset - _heard) / pace - (Time.get_ticks_msec() - _heard_ms) / 1000.0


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


func _language(s: String) -> String:
	for ch in s:
		var c := ch.unicode_at(0)
		if c >= 0xAC00 and c <= 0xD7A3:
			return "ko"
		if c >= 0x3040 and c <= 0x30FF:
			return "ja"
	return "en"


func _voice(s: String) -> String:
	var voices := DisplayServer.tts_get_voices_for_language(_language(s))
	return voices[0] if not voices.is_empty() else DisplayServer.tts_get_voices()[0].id


func _on_began(id: int) -> void:
	if id == _id and playing and not _single:
		_began = Time.get_ticks_msec()
		_heard = _start
		_heard_ms = _began


func _on_ended(id: int) -> void:
	if id == _id and playing and not paused and not _single:
		var seconds := (Time.get_ticks_msec() - _began) / 1000.0
		if _end - _start >= 20 and seconds > 0.5: # short sentences are mostly silence
			var lang := _language(_text.substr(_start, _end - _start))
			_pace[lang] = clampf(lerpf(_pace[lang], (_end - _start) / seconds / Store.setting("tts_rate"), 0.4), 3.0, 30.0)
		_next()


func _on_word(pos: int, id: int) -> void:
	if id == _id and playing and not _single:
		_heard = _start + pos
		_heard_ms = Time.get_ticks_msec()
		word_reached.emit(_heard)
