class_name Catalog
extends RefCounted
## Understands the OPDS catalogue that Project Gutenberg offers to e-book readers.

const ACQUIRE := "http://opds-spec.org/acquisition"

static var _book_link := RegEx.create_from_string("/ebooks/\\d+\\.opds$")
static var _score := RegEx.create_from_string("score:\\s*(\\d+(?:\\.\\d+)?)")
static var _downloads := RegEx.create_from_string("^\\d+ downloads?$")
static var _space := RegEx.create_from_string("\\s+")


static func _plain(s: String) -> String:
	return _space.sub(s, " ", true).strip_edges()


## Returns {entries: [{title, author, href}], next}; `next` is the address of the following part, "" at the end.
static func listing(xml: String) -> Dictionary:
	var out := {"entries": [], "next": ""}
	var cur := {}
	var field := ""
	for t: Array in Markup.tokenize(xml):
		match t[0]:
			Markup.TEXT:
				if not cur.is_empty() and cur.has(field):
					cur[field] += t[3]
			Markup.CLOSE:
				if t[1] == "entry" and not cur.is_empty():
					var author := _plain(cur.content)
					if not cur.href.is_empty():
						# the number of downloads stands there when there is no author
						out.entries.append({"title": _plain(cur.title), "author": "" if _downloads.search(author) else author, "href": cur.href})
					cur = {}
				field = ""
			_:
				var href: String = t[2].get("href", "")
				if t[1] == "entry":
					cur = {"title": "", "content": "", "href": ""}
				elif t[1] != "link":
					field = t[1]
				elif cur.is_empty():
					if t[2].get("rel", "") == "next":
						out.next = href
				elif _book_link.search(href):
					cur.href = href
	return out


## Empty when there is no EPUB. The same book is offered in several files; the one with pictures is preferred.
static func book(xml: String) -> Dictionary:
	var b := {"title": "", "author": "", "summary": "", "language": "", "rights": "", "cover": "", "ease": -1.0, "epub": "", "size": 0, "pictures": false}
	var best := 0
	var text := ""
	var entry := false
	for t: Array in Markup.tokenize(xml):
		if t[0] == Markup.TEXT:
			text += t[3]
			continue
		var s := _plain(text)
		text = ""
		if t[0] == Markup.CLOSE:
			if entry and t[1] == "title" and b.title.is_empty():
				b.title = s
			elif entry and t[1] == "rights":
				b.rights = s
			elif t[1] != "p":
				continue
			elif s.begins_with("Author:") and b.author.is_empty():
				b.author = s.substr(7).strip_edges()
			elif s.begins_with("Summary:"):
				b.summary = s.substr(8).replace("(This is an automatically generated summary.)", "").strip_edges()
			elif s.begins_with("Language:"):
				b.language = s.substr(9).strip_edges()
			elif s.begins_with("Reading Level:"):
				var m := _score.search(s)
				b.ease = m.get_string(1).to_float() if m else -1.0
		elif t[1] == "entry":
			entry = true
		elif t[1] == "link":
			var href: String = t[2].get("href", "")
			var rel: String = t[2].get("rel", "")
			if rel == "http://opds-spec.org/image":
				b.cover = href
			elif rel == ACQUIRE and t[2].get("type", "") == "application/epub+zip":
				var rank := 3 if href.ends_with(".epub3.images") else (2 if href.ends_with(".epub.images") else 1)
				if rank > best:
					best = rank
					b.epub = href
					b.size = (t[2].get("length", "0") as String).to_int()
					b.pictures = rank > 1
	return {} if b.epub.is_empty() else b


## Words for the Flesch reading ease: 100 is very easy, 0 very hard.
static func ease_name(score: float) -> String:
	var from := [90, 80, 70, 60, 50, 30]
	var names := ["매우 쉬움", "쉬움", "조금 쉬움", "보통", "조금 어려움", "어려움"]
	for i in from.size():
		if score >= from[i]:
			return names[i]
	return "매우 어려움"
