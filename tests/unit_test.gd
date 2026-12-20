extends Node
## Run headless: godot --headless --path . res://tests/unit_test.tscn -- --data=DIR --fixtures=DIR

var fails := 0
var count := 0


func check(ok: bool, what: String) -> void:
	count += 1
	if not ok:
		fails += 1
		print("FAIL ", what)


func _ready() -> void:
	var fx := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fixtures="):
			fx = a.trim_prefix("--fixtures=")
	builtins()
	special(fx)
	layouts(fx)
	margins(fx)
	korean(fx)
	first_lines(fx)
	importing(fx)
	sentences()
	catalog()
	words()
	print("%d checks, %d failed" % [count, fails])
	get_tree().quit(1 if fails else 0)


func config(w: float, h: float, font := "andika", size := 21) -> ChapterLayout.Config:
	var c := ChapterLayout.Config.new()
	c.fonts = ReadingTheme.fonts(font)
	c.width = w
	c.height = h
	c.size = size
	return c


func builtins() -> void:
	var files := 0
	for f in DirAccess.get_files_at("res://books"):
		if not f.ends_with(".epub"):
			continue
		files += 1
		var b := EpubBook.new()
		check(b.open("res://books/" + f), f + " opens")
		check(b.spine.size() == 2 and b.toc.size() == 6 + 5 * int(f[2]), f + " structure")
		check(b.cover_path().ends_with("cover.svg"), f + " cover")
		for s: Vector2 in [Vector2(468, 812), Vector2(320, 560), Vector2(460, 620)]:
			var l := ChapterLayout.new(b, b.load_chapter(1), config(s.x, s.y))
			l.run()
			check(l.pages.size() == b.toc.size() - 1, "%s pages at %s, got %d" % [f, s, l.pages.size()])
			for i in b.toc.size() - 1:
				check(l.page_of(l.chapter.anchors["p%d" % (i + 1)]) == i, "%s anchor p%d" % [f, i + 1])
		b.close()
	check(files == 36, "thirty-six books")
	check(Store.books.size() == 36, "thirty-six books installed")
	for id: String in Store.books:
		check(FileAccess.file_exists(Store.cover_file(id)), "cover picture")
	# a library of 1.6.0: one book was read, another one deleted
	var read := ""
	for id: String in Store.books.keys():
		if Store.books[id].title == "LV.1 The Red Ball":
			read = id
		elif Store.books[id].title == "LV.1 Where Is Momo?":
			Store.remove_book(id)
	DirAccess.copy_absolute(Store.book_file(read), Store.book_file("old"))
	Store.books.old = Store.books[read].duplicate(true)
	Store.books.old.merge({"title": "The Red Ball", "offset": 77}, true)
	Store.remove_book(read)
	for f: String in ["01-the-red-ball.epub", "02-where-is-momo.epub"]:
		Store._known_builtins.erase("lv1-" + f)
		Store._known_builtins.append(f)
	Store._install_builtins(false)
	check(Store.books.size() == 35 and not Store.books.has("old") and not FileAccess.file_exists(Store.book_file("old")), "old copy replaced")
	check(Store.books[read].title == "LV.1 The Red Ball" and Store.books[read].offset == 77 and FileAccess.file_exists(Store.book_file(read)), "reading record kept")
	# the Korean books of 1.9.0: one was read, another one deleted
	for id: String in Store.books.keys():
		if Store.books[id].title == "LV.3 라푼젤":
			read = id
		elif Store.books[id].title == "LV.3 백설 공주":
			Store.remove_book(id)
	Store.books.old = Store.books[read].duplicate(true)
	Store.books.old.offset = 55
	DirAccess.copy_absolute(Store.book_file(read), Store.book_file("old"))
	Store.remove_book(read)
	for f: String in ["-rapunzel-ko.epub", "-snow-white-ko.epub"]:
		var n := "lv3-04" if "rapunzel" in f else "lv3-05"
		Store._known_builtins.erase(n + "b" + f)
		Store._known_builtins.append(n + f)
	Store._install_builtins(false)
	check(Store.books.size() == 34 and not Store.books.has("old") and Store.books.has(read) and int(Store.books[read].offset) == 55, "old Korean copy replaced")
	Store.restore_builtins()
	check(Store.books.size() == 36, "deleted book restored")


func special(fx: String) -> void:
	var b := EpubBook.new()
	check(b.open(fx + "/novel.epub"), "novel opens")
	check(b.title == "Long & Winding" and b.author == "A. Writer, B. Writer" and b.description.strip_edges() == "A test", "metadata: %s|%s|%s" % [b.title, b.author, b.description])
	check(b.toc.size() == 26 and b.toc[1].level == 1 and b.spine_index(b.toc[1].path) == 2, "ncx")
	check(b.image_size("OPS/img/a b.png") == Vector2(400, 300), "png size")
	var ch := b.load_chapter(1)
	var t := ch.text
	check(t.begins_with("Special & café\nCentered\u00a0text\nOne bold, italic, both.1 A “quote”."), "text: " + t.left(90).c_escape())
	check(not t.contains("HIDDEN") and not t.contains("SCRIPT") and not t.contains("no</p>"), "hidden parts")
	var markers := []
	var images := 0
	for bl in ch.blocks:
		if bl.marker:
			markers.append(bl.marker)
		images += 0 if bl.image.is_empty() else 1
		var s := ""
		for r: Array in bl.runs:
			s += r[0]
		check(s.is_empty() or t.substr(bl.start, s.length()) == s, "offsets of " + s.left(20))
	check(markers == ["•", "•", "1.", "2."], "markers %s" % [markers])
	check(images == 1, "image")
	check(t.substr(ch.anchors.get("fn1", -1), 8) == "Footnote", "anchor")
	check(b.load_chapter(0).blocks.is_empty(), "empty chapter")


func layouts(fx: String) -> void:
	var b := EpubBook.new()
	b.open(fx + "/novel.epub")
	for font: String in ReadingTheme.FONTS:
		for w: float in [240.0, 460.0]:
			var cfg := config(w, 600, font, 24)
			for c: int in [1, 4]:
				var ch := b.load_chapter(c)
				var l := ChapterLayout.new(b, ch, cfg)
				l.run()
				var covered := {}
				var last := -1
				for p in l.pages.size():
					for word in l.pages[p].words:
						if word.end == word.start:
							continue
						if word.x < -0.5 or word.x + word.w > w + 0.5 or word.line_top + word.line_height > 601.0:
							check(false, "word outside page: %s %s x=%.1f w=%.1f" % [font, word.text.left(12), word.x, word.w])
						if word.start < last:
							check(false, "order")
						last = word.end
						if l.page_of(word.start) != p:
							check(false, "page_of %d" % word.start)
						for k in range(word.start, word.end):
							covered[k] = true
				var missing := 0
				for k in ch.text.length():
					if ch.text.unicode_at(k) > 32 and ch.text[k] != Chapter.OBJECT and not covered.has(k):
						missing += 1
				check(missing == 0, "%s %d: %d characters missing" % [font, int(w), missing])
	# work spread over frames gives the same result as one go
	var cfg := config(400, 600)
	var one := ChapterLayout.new(b, b.load_chapter(3), cfg)
	one.run()
	var two := ChapterLayout.new(b, b.load_chapter(3), cfg)
	var steps := 1
	while not two.run(500):
		steps += 1
	check(one.pages.size() == two.pages.size() and steps > 1, "incremental layout")
	var t0 := Time.get_ticks_msec()
	for c in b.spine.size():
		ChapterLayout.new(b, b.load_chapter(c), cfg).run()
	print("novel: %d chapters in %d ms" % [b.spine.size(), Time.get_ticks_msec() - t0])


func margins(fx: String) -> void:
	var b := EpubBook.new()
	b.open(fx + "/novel.epub")
	var ch := b.load_chapter(b.spine.size() - 3)
	var sides := ch.blocks.map(func(x: Chapter.Block) -> Vector2: return Vector2(x.left, x.right))
	check(sides == [Vector2(0, 0), Vector2(1, 1), Vector2(0, 2), Vector2(1.4, 0)], "side margins %s" % [sides])
	var cfg := config(400, 2000, "literata", 20)
	var l := ChapterLayout.new(b, ch, cfg)
	l.run()
	var bl := ch.blocks[1]
	var low := INF
	var high := 0.0
	for w in l.pages[0].words:
		if w.start >= bl.start and w.end < ch.blocks[2].start:
			low = minf(low, w.x)
			high = maxf(high, w.x + w.w)
	check(absf(low - 20.0) < 0.6 and absf(high - 380.0) < 0.6, "equal space on both sides: %.1f to %.1f" % [low, high])


## Justified Korean text has no wide holes, loses no letter and stays inside its column.
## Paragraphs below a title are indented when the chapter indents its paragraphs.
func first_lines(fx: String) -> void:
	var b := EpubBook.new()
	b.open(fx + "/novel.epub")
	for want: Array in [[b.spine.size() - 2, "ABDE"], [b.spine.size() - 1, ""]]:
		var l := ChapterLayout.new(b, b.load_chapter(want[0]), config(468, 812))
		l.run()
		var got := ""
		for p in l.pages:
			for w in p.words:
				if w.text.length() == 1 and w.text >= "A" and w.text <= "H" and w.x > 20.0 and w.x < 40.0:
					got += w.text
		check(got == want[1], "first lines indented: %s for %s" % [got, want[1]])
	b.close()


func korean(fx: String) -> void:
	var b := EpubBook.new()
	check(b.open(fx + "/korean.epub"), "Korean book opens")
	var ch := b.load_chapter(0)
	for font: String in ["kopub", "andika"]:
		for width: float in [250.0, 391.0, 520.0]:
			var cfg := config(width, 700, font, 16)
			var l := ChapterLayout.new(b, ch, cfg)
			l.run()
			var widest := 0.0
			var over := 0
			var parts := 0
			var joined := ""
			var old: ChapterLayout.Word = null
			for p in l.pages:
				for w in p.words:
					joined += w.text
					if w.x + w.w > width + 0.5:
						over += 1
					if w.whole.y > 0:
						parts += 1
						if not (w.whole.x <= w.start and w.whole.y >= w.end and w.text == ch.text.substr(w.start, w.end - w.start)):
							check(false, "range of a word part")
					if old and is_equal_approx(old.y, w.y) and w.start > old.end:
						widest = maxf(widest, w.x - old.x - old.w)
					old = w
			check(joined == ch.text.replace(" ", "").replace("\n", ""), "%s %d: nothing lost" % [font, width])
			check(over == 0 and parts > 10, "%s %d: %d too wide, %d parts" % [font, width, over, parts])
			# a narrow line may have a single gap, and Latin words like “Open” are never broken
			check(widest < 16 * (2.2 if width < 300.0 else 1.3), "%s %d: widest gap %.1f" % [font, width, widest])
			print("korean %s %d: widest gap %.2f em, %d parts" % [font, width, widest / 16.0, parts])
	b.close()


func importing(fx: String) -> void:
	var r: Dictionary = Store.import_epub(fx + "/novel.epub")
	check(r.ok, "import")
	check(not Store.import_epub(fx + "/novel.epub").ok, "duplicate refused")
	for bad: String in ["drm", "nobook", "broken", "missing"]:
		var x: Dictionary = Store.import_epub(fx + "/%s.epub" % bad)
		check(not x.ok and not x.message.is_empty(), bad + " refused: " + x.message)
	check(DirAccess.get_files_at(Store.root + "books").size() == 37, "no leftovers")
	Store.books[r.id].bookmarks.append({"chapter": 1, "offset": 5, "text": "t", "time": 0})
	Store.touch()
	Store.flush()
	Store.books = {}
	Store._load()
	check(Store.books.size() == 37 and Store.books[r.id].bookmarks.size() == 1, "saved and loaded")
	Store.remove_book(r.id)
	check(not FileAccess.file_exists(Store.book_file(r.id)), "removed")
	Store.settings = {"margin": 40.0}
	Store.touch()
	Store.flush()
	Store._load()
	check(Store.setting("margin1_left") == 40.0 and Store.setting("margin2_right") == 40.0 and not Store.settings.has("margin"), "old margin setting is taken over")
	check(Store.lookup("“Seeds!”") == "씨앗" and Store.lookup("Let’s") == "~하자" and Store.lookup("running").is_empty() == false and Store.lookup("zzz") == "", "dictionary")


func sentences() -> void:
	var t := "“Woof! Woof!”\nIt is 3.5 m. Go… “Yes.” End\nsmall heading\n“Oh no!” says Tom. “Who?”\nasked Mr. Fox.\nA bear,\nand J. Smith. It is I. Bye"
	var out := []
	var i := 0
	while i < t.length():
		var e := Speaker.sentence_end(t, i)
		out.append(t.substr(i, e - i).strip_edges())
		i = maxi(e, i + 1)
	out = out.filter(func(s: String) -> bool: return not s.is_empty())
	check(out == ["“Woof!", "Woof!”", "It is 3.5 m.", "Go…", "“Yes.”", "End", "small heading", "“Oh no!” says Tom.", "“Who?”\nasked Mr. Fox.", "A bear,\nand J. Smith.", "It is I.", "Bye"], "sentences %s" % [out])


## Shortened answers of Project Gutenberg.
func catalog() -> void:
	var l := Catalog.listing("<?xml version=\"1.0\"?><feed xmlns=\"a\"><title>Books</title><link rel=\"next\" href=\"/ebooks/search.opds/?query=a&amp;start_index=26\"/>"
		+ "<entry><title>The Fables\r\n</title><content type=\"text\">A &amp; B</content><link rel=\"subsection\" href=\"/ebooks/12.opds\"/><link type=\"image/png\" href=\"data:image/png;base64,ab+/=\"/></entry>"
		+ "<entry><title>Tales</title><content type=\"text\">3103 downloads</content><link href=\"/ebooks/13.opds\"/></entry>"
		+ "<entry><title>No records found.</title><content type=\"text\">x</content></entry></feed>")
	check(l == {"entries": [{"title": "The Fables", "author": "A & B", "href": "/ebooks/12.opds"}, {"title": "Tales", "author": "", "href": "/ebooks/13.opds"}],
		"next": "/ebooks/search.opds/?query=a&start_index=26"}, "list of free books %s" % l)
	var link := "<link type=\"application/epub+zip\" rel=\"http://opds-spec.org/acquisition\" length=\"%d\" href=\"https://x/1.%s\"/>"
	var b := Catalog.book("<feed><title>T by A</title><entry><title>T</title><content><div><p>Summary: Good. (This is an automatically generated summary.)</p>"
		+ "<p>Reading Level: Reading ease score: 72.4 (7th grade).</p><p>Author: Potter, B., 1866-1943</p><p>Language: English</p></div></content><rights>Public domain in the USA.</rights>"
		+ link % [5, "epub.noimages"] + "<link rel=\"http://opds-spec.org/image\" href=\"https://x/c.jpg\"/></entry><entry><title>T</title>" + link % [2048, "epub3.images"] + link % [7, "epub.images"] + "</entry></feed>")
	check(b == {"title": "T", "author": "Potter, B., 1866-1943", "summary": "Good.", "language": "English", "rights": "Public domain in the USA.", "cover": "https://x/c.jpg",
		"ease": 72.4, "epub": "https://x/1.epub3.images", "size": 2048, "pictures": true}, "page of a free book %s" % b)
	check(Catalog.book("<feed><entry><title>Sound only</title></entry></feed>").is_empty(), "book without EPUB")
	check(Catalog.ease_name(95) == "매우 쉬움" and Catalog.ease_name(72.4) == "조금 쉬움" and Catalog.ease_name(10) == "매우 어려움", "reading ease")


## Shortened pages of Wiktionary.
func words() -> void:
	var f := WordFinder.new()
	f._en = {"candle": "==English==\n===Noun===\n# A light.\n====Translations====\n* Korean: {{t+|ko|양초}}, {{t|ko|납촉(蠟燭)}}, {{t|ko|랍촉(蠟燭)}}, {{t|ko|[[초|초]][[-를]]}}\n==Danish==\n===Verb===\n* {{t|ko|가짜}}", "whispered": "==English==\n===Verb===\n{{head|en|verb form}}\n# {{infl of|en|whisper||ed-form}}", "whisper": "==English==\n===Noun===\n* Korean: {{t|ko|속삭임}}\n===Verb===\n{{see translation subpage|Verb}}", "whisper/translations": "==English==\n===Verb===\n* Korean: {{t+|ko|속삭이다}}", "look after": "==English==\n===Verb===\n* Korean: {{t|ko|돌보다}}", "faintly": "==English==\n===Adverb===\n# In a faint manner."}
	f._ko = {"faintly": "== 영어 ==\n=== 부사 ===\n# [[희미하다|희미하게]]. 〔weak〕\n#: 보기\n== 독일어 ==\n# 가짜"}
	f._en["zeal"] = "==English==\n===Noun===\n# {{lb|en|formal}} The [[fervour]] of a {{l|en|person}}."
	f._en["parlour"] = "==English==\n===Noun===\n# {{standard spelling of|en|from=UK|whisper}}"
	for c: Array in [["parlour", "(whisper) 속삭이다"], ["zeal", "The fervour of a person."], ["Candle", "명사 양초, 납촉, 초를"], ["whispered", "(whisper) 속삭이다"], ["Look after", "동사 돌보다"], ["faintly", "희미하게"], ["zzz", ""]]:
		check(f._best(c[0]) == c[1], "meaning of %s: %s" % [c[0], f._best(c[0])])
	f.free()
	check(WordFinder.words_of("one two three").is_empty() and WordFinder.words_of("한글").is_empty() and WordFinder.words_of("“Tom’s dog.”") == PackedStringArray(["Tom", "dog"]), "words of a selection")
