class_name CssRules
extends RefCounted
## The subset of CSS a reflowing reader needs: element, class, id and descendant selectors.

const KEEP := ["text-align", "text-indent", "font-weight", "font-style", "font-size", "font-variant", "text-decoration", "margin", "margin-left", "margin-right", "margin-top",
	"margin-bottom", "page-break-before", "break-before", "display", "vertical-align", "white-space", "text-transform"]

var _by_key := {} # last simple selector -> [[compounds, declarations, order]]


func _init(src := "") -> void:
	var re := RegEx.create_from_string("(?s)/\\*.*?\\*/")
	src = re.sub(src, "", true)
	var i := 0
	var order := 0
	while true:
		var open := src.find("{", i)
		if open < 0:
			break
		var sel := src.substr(i, open - i).strip_edges()
		var close := src.find("}", open)
		if close < 0:
			break
		if sel.contains(";"): # @import / @charset before the first rule
			sel = sel.get_slice(";", sel.get_slice_count(";") - 1).strip_edges()
		if sel.begins_with("@"):
			if sel.begins_with("@media") and not sel.contains("print"):
				i = open + 1 # look inside
			elif sel.begins_with("@media") or sel.begins_with("@supports"):
				i = _block_end(src, open)
			else:
				i = close + 1
			continue
		i = close + 1
		var decl := parse_declarations(src.substr(open + 1, close - open - 1))
		if decl.is_empty():
			continue
		for one in sel.trim_prefix("}").split(","):
			_add(one.replace(">", " ").strip_edges().to_lower(), decl, order)
			order += 1


static func parse_declarations(src: String) -> Dictionary:
	var out := {}
	for d in src.split(";", false):
		var c := d.find(":")
		if c > 0:
			var key := d.left(c).strip_edges().to_lower()
			if key in KEEP:
				out[key] = d.substr(c + 1).to_lower().replace("!important", "").strip_edges()
	return out


## `path` is the chain of open elements as [tag, classes, id]; the last one is being styled.
func collect(path: Array, into: Array) -> void:
	if _by_key.is_empty():
		return
	var last: Array = path[-1]
	_match_key(last[0], path, into, 0)
	for c: String in last[1]:
		_match_key("." + c, path, into, 1)
	if not (last[2] as String).is_empty():
		_match_key("#" + last[2], path, into, 2)


func _match_key(key: String, path: Array, into: Array, weight: int) -> void:
	for rule: Array in _by_key.get(key, []):
		if _matches(rule[0], path):
			into.append([weight * 100000 + (rule[0] as Array).size() * 10000 + rule[2], rule[1]])


func _matches(compounds: Array, path: Array) -> bool:
	if not _fits(compounds[-1], path[-1]):
		return false
	var c := compounds.size() - 2
	var p := path.size() - 2
	while c >= 0:
		while p >= 0 and not _fits(compounds[c], path[p]):
			p -= 1
		if p < 0:
			return false
		p -= 1
		c -= 1
	return true


func _fits(comp: Dictionary, el: Array) -> bool:
	if not comp.tag.is_empty() and comp.tag != el[0]:
		return false
	if not comp.id.is_empty() and comp.id != el[2]:
		return false
	for c: String in comp.classes:
		if not c in el[1]:
			return false
	return true


func _add(sel: String, decl: Dictionary, order: int) -> void:
	if sel.is_empty() or sel.contains(":") or sel.contains("[") or sel.contains("+") or sel.contains("~"):
		return
	var compounds := []
	for part in sel.split(" ", false):
		var comp := {"tag": "", "id": "", "classes": []}
		var word := ""
		var kind := ""
		for ch in part + ".":
			if ch == "." or ch == "#":
				if not word.is_empty() and word != "*":
					match kind:
						"": comp.tag = word
						".": comp.classes.append(word)
						"#": comp.id = word
				word = ""
				kind = ch
			else:
				word += ch
		compounds.append(comp)
	if compounds.is_empty():
		return
	var last: Dictionary = compounds[-1]
	var key: String = "#" + last.id if not last.id.is_empty() else ("." + last.classes[0] if not last.classes.is_empty() else last.tag)
	if key.is_empty():
		return
	_by_key.get_or_add(key, []).append([compounds, decl, order])


func _block_end(src: String, open: int) -> int:
	var depth := 0
	var i := open
	while i < src.length():
		var a := src.find("{", i)
		var b := src.find("}", i)
		if b < 0:
			return src.length()
		if a >= 0 and a < b:
			depth += 1
			i = a + 1
		else:
			depth -= 1
			i = b + 1
			if depth == 0:
				return i
	return i
