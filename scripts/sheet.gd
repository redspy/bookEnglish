class_name Sheet
extends Control
## Modal panel: slides up from the bottom, in from the left ("side"), sits near the top ("dialog") or fills the screen ("full").

signal closed

var body := VBoxContainer.new()
var header := HBoxContainer.new()
var _kind := ""
var _panel := PanelContainer.new()
var _scroll := ScrollContainer.new()
var _closing := false


static func open(host: Control, title: String, kind := "bottom") -> Sheet:
	var s := Sheet.new()
	s._kind = kind
	s._build(title)
	host.add_child(s)
	return s


func _build(title: String) -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_to_group("sheet")
	z_index = 35
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.25 if _kind == "bottom" else 0.4)
	dim.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	dim.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			close())
	add_child(dim)
	var style := Ui.box(Ui.surface(), 0, Vector2(18, 12))
	match _kind:
		"bottom":
			style.corner_radius_top_left = 20
			style.corner_radius_top_right = 20
			style.content_margin_bottom = 16 + Ui.safe_bottom
		"side", "full":
			style.content_margin_top = 12 + Ui.safe_top
			style.content_margin_bottom = 8 + Ui.safe_bottom
		_:
			style.set_corner_radius_all(18)
	_panel.add_theme_stylebox_override("panel", style)
	add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_panel.add_child(v)
	var l := Ui.label(title, "Title")
	l.size_flags_horizontal = SIZE_EXPAND_FILL
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	header.add_child(l)
	header.add_child(Ui.icon_button("close", "닫기", close))
	v.add_child(header)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.scroll_deadzone = 12
	_scroll.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(_scroll)
	body.size_flags_horizontal = SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 10)
	_scroll.add_child(body)
	body.minimum_size_changed.connect(_arrange)


func _ready() -> void:
	resized.connect(_arrange)
	_arrange()
	_panel.modulate.a = 0.0
	var from := Vector2(0, 40) if _kind != "side" else Vector2(-60, 0)
	await get_tree().process_frame
	_arrange()
	var to := _panel.position
	_panel.position += from
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(_panel, "position", to, 0.2)
	t.tween_property(_panel, "modulate:a", 1.0, 0.15)


## Space kept above the scrolling part, e.g. for a fixed search field.
func add_fixed(c: Control) -> void:
	var v: Node = _scroll.get_parent()
	v.add_child(c)
	v.move_child(c, _scroll.get_index())


func scroll_to_top() -> void:
	_scroll.scroll_vertical = 0


func close() -> void:
	if _closing:
		return
	_closing = true
	closed.emit()
	queue_free()


func _arrange() -> void:
	if not is_inside_tree():
		return
	var w := minf(size.x, 560.0)
	match _kind:
		"side":
			_panel.position = Vector2.ZERO
			_panel.size = Vector2(minf(size.x * 0.88, 420.0), size.y)
		"full":
			_panel.position = Vector2.ZERO
			_panel.size = size
		"bottom":
			_scroll.custom_minimum_size.y = minf(body.get_combined_minimum_size().y, size.y * 0.62)
			_panel.size = Vector2(w, 0)
			_panel.position = Vector2((size.x - w) / 2.0, size.y - _panel.get_combined_minimum_size().y)
		_:
			w = minf(size.x - 32.0, 460.0)
			_scroll.custom_minimum_size.y = minf(body.get_combined_minimum_size().y, size.y * 0.6)
			_panel.size = Vector2(w, 0)
			_panel.position = Vector2((size.x - w) / 2.0, maxf(Ui.safe_top + 16.0, size.y * 0.12))


static func confirm(host: Control, title: String, message: String, action: String, on_yes: Callable) -> void:
	var s := Sheet.open(host, title, "dialog")
	s.body.add_child(Ui.label(message, "", true))
	var yes := Ui.button(action, func() -> void:
		s.close()
		on_yes.call(), "Primary")
	s.body.add_child(Ui.row([Ui.spacer(), Ui.button("취소", s.close, "Flat"), yes]))
