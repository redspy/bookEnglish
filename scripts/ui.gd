class_name Ui
extends RefCounted
## Colours, icons and small widget factories shared by all screens.

const ICONS := {
	"back": "M15 5L8 12L15 19",
	"close": "M6 6L18 18M18 6L6 18",
	"search": "M11 4A7 7 0 1 0 11 18A7 7 0 1 0 11 4ZM16 16L21 21",
	"plus": "M12 5V19M5 12H19",
	"minus": "M5 12H19",
	"menu": "M4 6H20M4 12H20M4 18H20",
	"more": "M12 5V5.1M12 12V12.1M12 19V19.1",
	"sort": "M4 7H16M4 12H13M4 17H10M18 9V19M15 16L18 19L21 16",
	"bookmark": "M7 4H17V20L12 16L7 20Z",
	"star": "M12 4L14.4 9.2L20 9.9L15.9 13.7L17 19.3L12 16.5L7 19.3L8.1 13.7L4 9.9L9.6 9.2Z",
	"text": "M3 19L8.5 5L14 19M5 14.5H12M16 19L18.5 12L21 19M16.8 17H20.2",
	"moon": "M19 14.5A8 8 0 1 1 10 4.5A6.5 6.5 0 0 0 19 14.5Z",
	"sun": "M12 8A4 4 0 1 0 12 16A4 4 0 1 0 12 8ZM12 3V4.5M12 19.5V21M3 12H4.5M19.5 12H21M5.6 5.6L6.7 6.7M17.3 17.3L18.4 18.4M18.4 5.6L17.3 6.7M6.7 17.3L5.6 18.4",
	"sound": "M4 10V14H7L12 18V6L7 10ZM15.5 9A4 4 0 0 1 15.5 15M18 6.5A8 8 0 0 1 18 17.5",
	"timer": "M12 6A7.5 7.5 0 1 0 12 21A7.5 7.5 0 1 0 12 6ZM12 10V13.5L14.5 15M9.5 3H14.5",
	"play": "M8 5L19 12L8 19Z",
	"pause": "M8 5V19M16 5V19",
	"stop": "M7 7H17V17H7Z",
	"prev": "M18 6L10 12L18 18M6 6V18",
	"next": "M6 6L14 12L6 18M18 6V18",
	"copy": "M9 9H20V20H9ZM15 9V4H4V15H9",
	"note": "M5 19L6 15L16 5L19 8L9 18ZM14 7L17 10",
	"dict": "M5 5A2 2 0 0 1 7 3H19V17H7A2 2 0 0 0 5 19ZM5 19A2 2 0 0 0 7 21H19V17M9 7H15M9 11H13",
	"trash": "M5 7H19M9 7V4H15V7M7 7L8 20H16L17 7M10.5 11V16M13.5 11V16",
	"info": "M12 3.5A8.5 8.5 0 1 0 12 20.5A8.5 8.5 0 1 0 12 3.5ZM12 11V16M12 8V8.1",
	"globe": "M12 3.5A8.5 8.5 0 1 0 12 20.5A8.5 8.5 0 1 0 12 3.5ZM3.5 12H20.5M12 3.5C7.5 8 7.5 16 12 20.5C16.5 16 16.5 8 12 3.5",
	"check": "M5 12.5L10 17L19 7",
	"book": "M12 6.5C10 5 7 4.5 4 5V18C7 17.5 10 18 12 19.5C14 18 17 17.5 20 18V5C17 4.5 14 5 12 6.5ZM12 6.5V19.5",
}

static var dark := false
static var safe_top := 0.0
static var safe_bottom := 0.0
static var _icons := {}


static func text() -> Color: return Color("e9e6e0") if dark else Color("2c2622")
static func dim() -> Color: return Color("a29d94") if dark else Color("75695e")
static func surface() -> Color: return Color("232427") if dark else Color("fffcf6")
static func backdrop() -> Color: return Color("18191b") if dark else Color("f6efe2")
static func line() -> Color: return Color("3a3b3f") if dark else Color("e6dccb")
static func accent() -> Color: return Color("5fb3b3") if dark else Color("2f6f73")
static func soft() -> Color: return Color("33353a") if dark else Color("efe5d4")


static func icon(name: String, filled := false) -> Texture2D:
	var key := name + ("*" if filled else "")
	if not _icons.has(key):
		var im := Image.new()
		im.load_svg_from_string("<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'><path d='%s' fill='%s' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/></svg>" % [ICONS[name], "#fff" if filled else "none"], 4.0)
		im.generate_mipmaps()
		_icons[key] = ImageTexture.create_from_image(im)
	return _icons[key]


static func box(color: Color, radius := 12, pad := Vector2(12, 8)) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad.x
	s.content_margin_right = pad.x
	s.content_margin_top = pad.y
	s.content_margin_bottom = pad.y
	return s


static func make_theme() -> Theme:
	var t := Theme.new()
	var font := FontVariation.new()
	font.base_font = load("res://assets/fonts/NanumGothic-Regular.ttf")
	var bold := FontVariation.new()
	bold.base_font = load("res://assets/fonts/NanumGothic-Bold.ttf")
	t.default_font = font
	t.default_font_size = 16
	t.set_color("font_color", "Label", text())
	t.set_type_variation("Title", "Label")
	t.set_font("font", "Title", bold)
	t.set_font_size("font_size", "Title", 20)
	t.set_type_variation("Dim", "Label")
	t.set_color("font_color", "Dim", dim())
	t.set_font_size("font_size", "Dim", 13)
	# plain buttons
	for s: String in ["font_color", "font_hover_color", "font_focus_color", "font_hover_pressed_color", "icon_normal_color", "icon_hover_color", "icon_focus_color"]:
		t.set_color(s, "Button", text())
	for s: String in ["font_pressed_color", "icon_pressed_color", "icon_hover_pressed_color"]:
		t.set_color(s, "Button", accent())
	for s: String in ["font_disabled_color", "icon_disabled_color"]:
		t.set_color(s, "Button", Color(dim(), 0.5))
	t.set_stylebox("normal", "Button", box(soft()))
	t.set_stylebox("hover", "Button", box(soft().lerp(accent(), 0.12)))
	t.set_stylebox("pressed", "Button", box(soft().lerp(accent(), 0.28)))
	t.set_stylebox("hover_pressed", "Button", box(soft().lerp(accent(), 0.28)))
	t.set_stylebox("disabled", "Button", box(Color(soft(), 0.5)))
	var focus := box(Color.TRANSPARENT)
	focus.draw_center = false
	focus.set_border_width_all(2)
	focus.border_color = Color(accent(), 0.7)
	t.set_stylebox("focus", "Button", focus)
	t.set_constant("icon_max_width", "Button", 24)
	t.set_constant("h_separation", "Button", 10)
	t.set_type_variation("Flat", "Button")
	t.set_stylebox("normal", "Flat", box(Color.TRANSPARENT))
	t.set_stylebox("disabled", "Flat", box(Color.TRANSPARENT))
	t.set_stylebox("hover", "Flat", box(Color(soft(), 0.7)))
	t.set_stylebox("pressed", "Flat", box(soft()))
	t.set_stylebox("hover_pressed", "Flat", box(soft()))
	t.set_type_variation("Primary", "Button")
	for s: String in ["normal", "hover", "pressed"]:
		t.set_stylebox(s, "Primary", box(accent().lightened(0.1) if s == "hover" else accent(), 12, Vector2(18, 10)))
	for s: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_focus_color"]:
		t.set_color(s, "Primary", Color("102022") if dark else Color.WHITE)
	# panels
	t.set_stylebox("panel", "PanelContainer", box(surface(), 0, Vector2(12, 8)))
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())
	# text fields
	for type: String in ["LineEdit", "TextEdit"]:
		var field := box(backdrop(), 10, Vector2(12, 10))
		field.set_border_width_all(1)
		field.border_color = line()
		t.set_stylebox("normal", type, field)
		t.set_stylebox("focus", type, focus)
		t.set_color("font_color", type, text())
		t.set_color("font_placeholder_color", type, dim())
		t.set_color("caret_color", type, accent())
		t.set_color("selection_color", type, Color(accent(), 0.35))
	# slider
	var track := box(line(), 3, Vector2(0, 3))
	var fill := box(accent(), 3, Vector2(0, 3))
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", fill)
	for s: String in ["grabber", "grabber_highlight", "grabber_disabled"]:
		t.set_icon(s, "HSlider", _knob(accent()))
	var bar := box(Color(dim(), 0.35), 3, Vector2(3, 3))
	t.set_stylebox("scroll", "VScrollBar", box(Color.TRANSPARENT, 3, Vector2(3, 0)))
	for s: String in ["grabber", "grabber_highlight", "grabber_pressed"]:
		t.set_stylebox(s, "VScrollBar", bar)
	t.set_stylebox("background", "ProgressBar", box(line(), 2, Vector2.ZERO))
	t.set_stylebox("fill", "ProgressBar", box(accent(), 2, Vector2.ZERO))
	var tip := box(text(), 8, Vector2(10, 6))
	t.set_stylebox("panel", "TooltipPanel", tip)
	t.set_color("font_color", "TooltipLabel", surface())
	t.set_font_size("font_size", "TooltipLabel", 13)
	return t


static func _knob(c: Color) -> Texture2D:
	var im := Image.new()
	im.load_svg_from_string("<svg xmlns='http://www.w3.org/2000/svg' width='22' height='22'><circle cx='11' cy='11' r='9' fill='#%s'/></svg>" % c.to_html(false))
	return ImageTexture.create_from_image(im)


static func label(s: String, kind := "", wrap := false) -> Label:
	var l := Label.new()
	l.text = s
	l.theme_type_variation = kind
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func button(s: String, on_press: Callable, kind := "", icon_name := "") -> Button:
	var b := Button.new()
	b.text = s
	b.theme_type_variation = kind
	b.custom_minimum_size = Vector2(44, 44)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.focus_mode = Control.FOCUS_NONE
	if not icon_name.is_empty():
		b.icon = icon(icon_name)
		b.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	b.pressed.connect(on_press)
	return b


static func icon_button(icon_name: String, tip: String, on_press: Callable) -> Button:
	var b := button("", on_press, "Flat", icon_name)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.tooltip_text = tip
	return b


## An icon with a caption below, as used in the reader menu.
static func tool_button(icon_name: String, caption: String, on_press: Callable) -> Button:
	var b := button(caption, on_press, "Flat", icon_name)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	b.add_theme_font_size_override("font_size", 12)
	b.add_theme_constant_override("h_separation", 2)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size = Vector2(48, 58)
	return b


static func row(children: Array, gap := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	for c: Control in children:
		h.add_child(c)
	return h


static func spacer() -> Control:
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func clear(node: Node) -> void:
	for c in node.get_children():
		node.remove_child(c)
		c.queue_free()


static func duration(seconds: float) -> String:
	var m := int(seconds / 60.0)
	if m < 1:
		return "1분 미만"
	return "%d분" % m if m < 60 else "%d시간 %d분" % [m / 60, m % 60]
