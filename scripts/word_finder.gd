class_name WordFinder
extends Node
## Short Korean meanings of one or two English words, from Wiktionary. crema/…/core/Words.java does the same.

const PARTS := {"Noun": "명사", "Proper noun": "고유명사", "Verb": "동사", "Adjective": "형용사", "Adverb": "부사", "Preposition": "전치사",
	"Conjunction": "접속사", "Pronoun": "대명사", "Interjection": "감탄사", "Determiner": "한정사", "Article": "관사", "Numeral": "수사",
	"Contraction": "줄임말", "Phrase": "구", "Prepositional phrase": "구"}

static var site := "https://%s.wiktionary.org"
static var _found := {} # text -> meaning, until the app is closed
static var _plain := RegEx.create_from_string("^\\p{Latin}[\\p{Latin}'.-]*$")
static var _korean := RegEx.create_from_string("\\{\\{tt?\\+?\\|ko\\|((?:\\[\\[[^\\]]*\\]\\]|[^|}])+)")
static var _form := RegEx.create_from_string("(?m)^#.*?\\{\\{([a-z -]*(?:past|participle|plural|comparative|superlative|singular|infl|inflection|form|spelling)[a-z -]*) of\\|(?:en\\||[a-z0-9]+=[^|}]*\\|)*([^|}=\\[#]+)(?=[|}#])")
static var _link := RegEx.create_from_string("\\[\\[(?:[^\\]|]*\\|)?([^\\]]*)\\]\\]")
static var _word := RegEx.create_from_string("\\{\\{(?:l|m|link|mention|gloss|gl|ngd|non-gloss|w)\\|(?:en\\|)?([^|}]+)[^}]*\\}\\}")
static var _round := RegEx.create_from_string("\\([^)]*\\)")
static var _ending := RegEx.create_from_string("(?<=\\S)-(?=[가-힣])")
static var _hangul := RegEx.create_from_string("[가-힣]")
static var _sense := RegEx.create_from_string("(?m)^#+ *([^#*: ].*)$")
static var _extra := RegEx.create_from_string("\\{\\{[^}]*\\}\\}|<[^>]*>|〔[^〕]*〕|'{2,}|㉶|\\([^)]*\\)")

var failed := false ## there was no answer, so nothing is known about the word
var _en := {} # title -> source of the page
var _ko := {}


## The words of a selection, empty when there are more than two or something that is not English.
static func words_of(text: String) -> PackedStringArray:
	var out := PackedStringArray()
	for w in text.replace("—", " ").replace("–", " ").replace("\n", " ").split(" ", false):
		w = Store.clean_word(w).replace("’", "'").trim_suffix("'s")
		if w.is_empty():
			continue
		if out.size() == 2 or w.length() > 40 or not _plain.search(w):
			return []
		out.append(w)
	return out


## "" when nothing was found.
func find(text: String) -> String:
	var words := words_of(text)
	if words.is_empty():
		return ""
	var all := " ".join(words)
	if _found.has(all):
		return _found[all]
	var ask := _spellings(all)
	if words.size() == 2:
		for w in words:
			if Store.lookup(w).is_empty():
				ask.append_array(_spellings(w))
	await _get_english(ask)
	var bases := PackedStringArray()
	for t in ask:
		var b := base_of(_en.get(t, ""))
		if not b.is_empty() and not _en.has(b[0]):
			bases.append(b[0])
	await _get_english(bases)
	var without := PackedStringArray()
	for t in ask:
		if _meaning(t).is_empty():
			without.append(t)
			var b := base_of(_en.get(t, ""))
			if not b.is_empty():
				without.append(b[0])
	await _load("ko", without, _ko)
	var out := _best(all)
	if out.is_empty() and words.size() == 2:
		var lines := PackedStringArray()
		for w in words:
			var m := Store.lookup(w)
			if m.is_empty():
				m = _best(w)
			if not m.is_empty():
				lines.append(w + "  " + m)
		out = "\n".join(lines)
	if not failed:
		_found[all] = out
	return out


static func _spellings(t: String) -> PackedStringArray:
	return [t] if t == t.to_lower() else [t.to_lower(), t]


func _best(t: String) -> String:
	for s in _spellings(t):
		var m := _meaning(s)
		if not m.is_empty():
			return m
	for s in _spellings(t): # better than nothing
		var b := base_of(_en.get(s, ""))
		var m := english_sense(_en.get(b[0] if not b.is_empty() else s, ""))
		if not m.is_empty():
			return m
	return ""


func _meaning(t: String) -> String:
	var own := glosses(_en.get(t + "/translations", "") + "\n" + _en.get(t, ""))
	if own.is_empty():
		own = korean_senses(_ko.get(t, ""))
	var b := base_of(_en.get(t, ""))
	if b.is_empty() or b[0] == t:
		return own
	var other := Store.lookup(b[0])
	if other.is_empty():
		other = glosses(_en.get(b[0] + "/translations", "") + "\n" + _en.get(b[0], ""), b[1])
	if other.is_empty():
		other = korean_senses(_ko.get(b[0], ""))
	if other.is_empty():
		return own
	other = "(%s) %s" % [b[0], other]
	return other if own.is_empty() else other + "\n" + own


## Only what belongs to `name`, a language, of a page.
static func _section(source: String, name: String) -> String:
	var out := PackedStringArray()
	var inside := false
	for line in source.split("\n"):
		if line.begins_with("==") and not line.begins_with("==="):
			inside = line.replace("=", "").strip_edges() == name
		elif inside:
			out.append(line)
	return "\n".join(out)


## [the word that this one is a form of, the part of speech to show first], or empty.
static func base_of(source: String) -> Array:
	var m := _form.search(_section(source, "English"))
	if m == null:
		return []
	var kind := m.get_string(1)
	return [m.get_string(2).strip_edges(), "명사" if "plural" in kind else "형용사" if "ative" in kind and not "alt" in kind else "동사"]


static func glosses(source: String, first := "") -> String:
	var found := {} # part of speech -> meanings
	var seen := {}
	var part := ""
	for line in _section(source, "English").split("\n"):
		if line.begins_with("==="):
			part = PARTS.get(line.replace("=", "").strip_edges(), part)
			continue
		for m in _korean.search_all(line):
			var s := _link.sub(m.get_string(1), "$1", true)
			var hanja := _round.search(s)
			s = _ending.sub(_round.sub(s, "", true), "", true).replace("...", "~").replace("^", "").strip_edges()
			# the North Korean spelling of the same Chinese characters follows the usual one
			var key := part + (hanja.get_string() if hanja else s)
			if seen.has(key) or not _hangul.search(s):
				continue
			seen[key] = true
			var list: Array = found.get_or_add(part, [])
			if list.size() < 3 and not s in list:
				list.append(s)
	var out := PackedStringArray()
	for p: String in ([first] if found.has(first) else []) + found.keys().filter(func(k: String) -> bool: return k != first):
		if out.size() < 2:
			out.append((p + " " + ", ".join(found[p])).strip_edges())
	return " / ".join(out)


static func korean_senses(source: String) -> String:
	var out := PackedStringArray()
	for m in _sense.search_all(_section(source, "영어")):
		var s := _extra.sub(_link.sub(m.get_string(1), "$1", true), "", true).strip_edges().trim_suffix(".")
		if out.size() < 2 and _hangul.search(s) and s.length() < 60:
			out.append(s)
	return " / ".join(out)


static func english_sense(source: String) -> String:
	for m in _sense.search_all(_section(source, "English")):
		var s := _extra.sub(_word.sub(_link.sub(m.get_string(1), "$1", true), "$1", true), "", true).replace(" .", ".").strip_edges()
		if s.length() > 3:
			return s if s.length() < 120 else s.left(s.rfind(" ", 120)) + "…"
	return ""


func _get_english(titles: PackedStringArray) -> void:
	var all := titles.duplicate()
	for t in titles:
		all.append(t + "/translations")
	await _load("en", all, _en)


func _load(language: String, titles: PackedStringArray, into: Dictionary) -> void:
	if titles.is_empty() or failed:
		return
	var h := HTTPRequest.new()
	h.use_threads = true
	h.timeout = 10.0
	h.body_size_limit = 8 << 20
	add_child(h)
	var url := site % language + "/w/api.php?action=query&format=json&formatversion=2&prop=revisions&rvprop=content&rvslots=main&titles=" + "|".join(titles).uri_encode()
	var a := []
	for again in 2:
		if h.request(url, ["User-Agent: BookEnglish/1.9 (e-book reader)"]) != OK:
			failed = true
			return
		a = await h.request_completed
		if a[1] != 429 or again == 1:
			break
		# too many questions in a short time; the answer tells how long to wait
		var pause := 5.0
		for line: String in a[2]:
			if line.to_lower().begins_with("retry-after:"):
				pause = clampf(line.get_slice(":", 1).to_float(), 1.0, 15.0)
		await get_tree().create_timer(pause).timeout
	h.queue_free()
	var data: Variant = JSON.parse_string((a[3] as PackedByteArray).get_string_from_utf8()) if a[0] == HTTPRequest.RESULT_SUCCESS and a[1] == 200 else null
	if not (data is Dictionary and data.get("query") is Dictionary):
		failed = true
		return
	for p: Dictionary in data.query.get("pages", []):
		if p.has("revisions"):
			into[p.title] = p.revisions[0].slots.main.content
