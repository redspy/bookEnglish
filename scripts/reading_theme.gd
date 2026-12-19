class_name ReadingTheme
extends RefCounted
## Page colours and reading fonts.

const THEMES := {
	"white": {"name": "낮", "bg": "ffffff", "fg": "1d1d1f", "dark": false},
	"paper": {"name": "종이", "bg": "fbf3e4", "fg": "3b3029", "dark": false},
	"sepia": {"name": "세피아", "bg": "ecdab9", "fg": "4a3522", "dark": false},
	"green": {"name": "초록", "bg": "d3e7cf", "fg": "243a2a", "dark": false},
	"gray": {"name": "회색", "bg": "4a4d52", "fg": "e4e4e2", "dark": true},
	"navy": {"name": "남색", "bg": "16203a", "fg": "c9d3ea", "dark": true},
	"night": {"name": "밤", "bg": "101012", "fg": "b4b1aa", "dark": true},
}
const FONTS := {"andika": "Andika (쉬운 글씨)", "literata": "Literata (책 글씨)", "kopub": "KoPub 바탕체", "nanum": "나눔고딕", "serif": "시스템 명조", "sans": "시스템 고딕"}
const HIGHLIGHTS := ["ffd84d", "8fdc8a", "8ec9ff", "ffa3bd"]

static var _fonts := {}


static func current() -> Dictionary:
	return THEMES.get(Store.setting("theme"), THEMES.paper)


static func is_dark() -> bool:
	return current().dark


static func bg() -> Color:
	return Color(current().bg)


static func fg() -> Color:
	return Color(current().fg)


static func link() -> Color:
	return Color("8ab8ff") if is_dark() else Color("1c62b8")


## Regular, bold, italic and bold italic of a reading font.
## Korean falls back to a face of the same kind, and so do the accented letters the Korean fonts lack.
static func fonts(key: String) -> Array[Font]:
	if _fonts.has(key):
		return _fonts[key]
	var out: Array[Font] = []
	for i in 4:
		var bold := i % 2 == 1
		var italic := i >= 2
		var weight := "Bold" if bold else "Regular"
		var gothic := _file("NanumGothic-" + weight)
		var batang := _file("KoPubBatang-" + weight)
		var literata := _variation(_file("Literata-Italic" if italic else "Literata"), 700 if bold else 400)
		var andika := _file("Andika-" + ["Regular", "Bold", "Italic", "BoldItalic"][i])
		match key:
			"literata":
				literata.fallbacks = [batang, gothic]
				out.append(literata)
			"kopub":
				out.append(_variation(batang, 0, italic, [literata, gothic]))
			"nanum":
				out.append(_variation(gothic, 0, italic, [andika]))
			"serif", "sans":
				var f := SystemFont.new()
				f.font_names = PackedStringArray(["Georgia", "Noto Serif", "Batang", "serif"] if key == "serif" else ["Segoe UI", "Roboto", "Malgun Gothic", "sans-serif"])
				f.font_weight = 700 if bold else 400
				f.font_italic = italic
				f.fallbacks = [batang, gothic] if key == "serif" else [gothic]
				out.append(f)
			_:
				out.append(_variation(andika, 0, false, [gothic]))
	_fonts[key] = out
	return out


static func _file(name: String) -> Font:
	return load("res://assets/fonts/%s.ttf" % name)


static func _variation(base: Font, weight := 0, slant := false, fallbacks: Array[Font] = []) -> FontVariation:
	var v := FontVariation.new()
	v.base_font = base
	if weight > 0:
		v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
	if slant:
		v.variation_transform = Transform2D(Vector2(1, 0.2), Vector2(0, 1), Vector2.ZERO)
	v.fallbacks = fallbacks
	return v
