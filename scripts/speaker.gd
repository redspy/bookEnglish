class_name Speaker
extends Node
## Reads a chapter aloud sentence by sentence, with the voice inside the Android app (tools/voice)
## or with the voices of the operating system.

signal sentence_started(start: int, end: int)
signal word_reached(offset: int)
signal finished ## the text given to play() has been read to its end
signal failed(message: String)
signal preparing ## the voice has to be loaded first, which takes a moment

var hold := Callable() ## the next sentence waits as long as this returns true, such as while a page turns
var playing := false
var paused := false
var _text := ""
var _at := 0
var _end := 0
var _start := 0
var _id := 0
var _single := false
var _neural: Object ## Java class of the voice inside the app, or null
var _loaded := false ## it has spoken before
var _sounding := false ## the voice can be heard
var _waiting := false ## the sentence is chosen but not spoken yet
var _began := 0 ## when the voice started the sentence, in ms
var _heard := 0 ## last known place of the voice ...
var _heard_ms := 0 ## ... and when it was there
var _pace := {"en": 14.0, "ko": 7.0, "ja": 7.0} ## letters per second at normal speed, corrected while reading


func _ready() -> void:
	if OS.get_name() == "Android":
		var voice := JavaClassWrapper.wrap("com.godot.game.NeuralVoice")
		if voice and voice.init(Engine.get_singleton("AndroidRuntime").getApplicationContext()):
			_neural = voice
	if not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return
	# the callbacks may arrive on another thread
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_STARTED, func(id: int) -> void: _on_began.call_deferred(id))
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_ENDED, func(id: int) -> void: _on_ended.call_deferred(id))
	DisplayServer.tts_set_utterance_callback(DisplayServer.TTS_UTTERANCE_BOUNDARY, func(pos: int, id: int) -> void: _on_word.call_deferred(pos, id))


## Script callbacks left behind in the display server crash the engine when it shuts down.
func _exit_tree() -> void:
	if _neural:
		_neural.stop()
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()
		for event: int in [DisplayServer.TTS_UTTERANCE_STARTED, DisplayServer.TTS_UTTERANCE_ENDED, DisplayServer.TTS_UTTERANCE_BOUNDARY]:
			DisplayServer.tts_set_utterance_callback(event, Callable())


func _process(_delta: float) -> void:
	if _neural and not _waiting:
		_listen()
	if _waiting and not hold.call():
		_waiting = false
		_speak_sentence()


## Follows the voice inside the app.
func _listen() -> void:
	var now: PackedStringArray = str(_neural.status()).split(" ")
	if int(now[0]) != _id:
		return
	match int(now[1]):
		1:
			if not _sounding:
				_loaded = true
				_on_began(_id)
			if playing and _start + int(now[2]) > _heard:
				_heard = _start + int(now[2])
				_heard_ms = Time.get_ticks_msec()
		2:
			_on_ended(_id)
		3: # never leave the reader without a voice
			_neural.stop()
			_neural = null
			if playing and not paused:
				_at = _start
				_next()


func has_neural() -> bool:
	return _neural != null


func _uses_neural() -> bool:
	return _neural != null and Store.setting("tts_voice") != "system"


func available() -> bool:
	return _uses_neural() or DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH) and not DisplayServer.tts_get_voices().is_empty()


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
	_hush()


func _hush() -> void:
	_id += 1
	_sounding = false
	if _neural:
		_neural.stop()
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		DisplayServer.tts_stop()


func toggle_pause() -> void:
	if not playing:
		return
	paused = not paused
	if paused: # restart the sentence later: not every platform can pause
		_waiting = false
		_hush()
	else:
		_at = _start
		_next()


## Speaks the current sentence again, used after the speed or the voice changed.
func restart_sentence() -> void:
	if playing and not paused:
		_hush()
		_at = _start
		_next()


func _next() -> void:
	_at = _sentence_start(_at)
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


func _sentence_start(at: int) -> int:
	while at < _text.length() and (_text.unicode_at(at) <= 32 or _text[at] == Chapter.OBJECT or _text.unicode_at(at) == 0xA0):
		at += 1
	return at


func _speak_sentence() -> void:
	_speak(_spoken(_start, _end))
	if not _uses_neural():
		_on_began(_id)
		return
	var next := _end
	for i in 5: # the following sentences are made while this one is heard; short ones take longer to make than to say
		next = _sentence_start(next)
		if next < _text.length():
			var s := _spoken(next, sentence_end(_text, next))
			_neural.prepare(s, _language(s), int(Store.setting("tts_voice")), float(Store.setting("tts_rate")))
			next += s.length()


## Seconds until the voice gets to `offset`; INF when the sentence being spoken ends before it.
## Not every voice reports its words, so the place is estimated from the last one that is known.
func time_until(offset: int) -> float:
	if not playing or paused or _waiting or not _sounding or offset >= _end:
		return INF
	var pace: float = _pace[_language(_text.substr(_start, _end - _start))] * Store.setting("tts_rate")
	return (offset - _heard) / pace - (Time.get_ticks_msec() - _heard_ms) / 1000.0


## A sentence may run over the end of a line.
func _spoken(from: int, to: int) -> String:
	return _text.substr(from, to - from).replace("\n", " ")


static func sentence_end(text: String, from: int) -> int:
	var i := from
	var n := text.length()
	while i < n:
		var c := text[i]
		if c == "\n" and not (i > from and text[i - 1] in ",;”\"" and _goes_on(text, i)):
			return i
		if c in ".!?…。！？":
			while i + 1 < n and text[i + 1] in ".!?…”’\"')」』":
				i += 1
			if c in "。！？" or i + 1 >= n or (text.unicode_at(i + 1) <= 32 and not _goes_on(text, i + 1) and not (text[i] == "." and _is_short_form(text, from, i))):
				return i + 1
		i += 1
	return n


## “Oh no!” says Tom: a small letter after the mark belongs to the same sentence.
static func _goes_on(text: String, at: int) -> bool:
	while at < text.length() and text.unicode_at(at) <= 32:
		at += 1
	return at < text.length() and text[at] != text[at].to_upper()


## Mr. Fox, J. Smith: the dot at `dot` does not end a sentence.
static func _is_short_form(text: String, from: int, dot: int) -> bool:
	var i := dot
	while i > from and text[i - 1].to_upper() != text[i - 1].to_lower():
		i -= 1
	var word := text.substr(i, dot - i)
	return word in ["Mr", "Mrs", "Ms", "Dr", "St", "Prof"] or (word.length() == 1 and word != "I" and word == word.to_upper())


func _speak(s: String) -> void:
	_id += 1
	_sounding = false
	if _uses_neural():
		if not _loaded:
			preparing.emit()
		_neural.speak(_id, s, _language(s), int(Store.setting("tts_voice")), float(Store.setting("tts_rate")))
		return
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
	if id == _id:
		_sounding = true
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
