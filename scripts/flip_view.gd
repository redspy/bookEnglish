class_name FlipView
extends Control
## Shows the current spread and animates the change to another one.
## Pages are painted into two textures, and a shader bends the upper one.

signal turned(target: PageView.Spread)

const MODES := {"none": 0, "slide": 1, "cover": 2, "fade": 3, "curl": 4}

var metrics := PageView.Metrics.new()
var busy := false ## a turn is prepared or running
var _ports: Array[SubViewport] = []
var _views: Array[PageView] = []
var _current := 0
var _target: PageView.Spread
var _forward := true
var _mode := 0
var _progress := 0.0 ## 0 = current page flat, 1 = turned (always counted forward)
var _tilt := 1.0
var _from_bottom := true
var _ready_to_show := false
var _tween: Tween
var _mat := ShaderMaterial.new()
var _will_finish := false
var _pending_release := 0 # 1 = finish, -1 = go back, as soon as the page is painted


func _init() -> void:
	mouse_filter = MOUSE_FILTER_STOP
	_mat.shader = preload("res://shaders/page_flip.gdshader")
	material = _mat
	for i in 2:
		var p := SubViewport.new()
		p.render_target_update_mode = SubViewport.UPDATE_DISABLED
		p.size_2d_override_stretch = true
		p.disable_3d = true
		p.gui_disable_input = true
		add_child(p)
		var v := PageView.new()
		v.metrics = metrics
		p.add_child(v)
		_ports.append(p)
		_views.append(v)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color.WHITE)


func view() -> PageView:
	return _views[_current]


func views() -> Array[PageView]:
	return _views


func resize_pages(scale: float) -> void:
	for i in 2:
		_ports[i].size = Vector2i((size * scale).round()).max(Vector2i(2, 2))
		_ports[i].size_2d_override = Vector2i(size.round())
		_views[i].size = size
	_mat.set_shader_parameter("size", size)


func show_spread(s: PageView.Spread) -> void:
	cancel()
	view().spread = s
	repaint()


## Paints the current page again, for example after a highlight changed.
func repaint() -> void:
	_paint(_current)
	if not busy:
		_mat.set_shader_parameter("mode", 0)
		_mat.set_shader_parameter("tex_from", _ports[_current].get_texture())
	queue_redraw()


func cancel() -> void:
	if _tween:
		_tween.kill()
	busy = false
	_ready_to_show = false
	_pending_release = 0
	_mat.set_shader_parameter("mode", 0)
	_mat.set_shader_parameter("tex_from", _ports[_current].get_texture())


## Prepares a turn; move it with drag_to() and end it with release().
func begin(target: PageView.Spread, forward: bool, from_bottom := true, tilt := 1.0) -> void:
	cancel()
	busy = true
	_will_finish = false
	_target = target
	_forward = forward
	_from_bottom = from_bottom
	_tilt = tilt
	_mode = MODES.get(Store.setting("flip"), 4)
	_progress = 0.0 if forward else 1.0
	var other := 1 - _current
	_views[other].spread = target
	_paint(other)
	await RenderingServer.frame_post_draw
	if not busy or _target != target:
		return
	var from := _current if forward else other
	_mat.set_shader_parameter("tex_from", _ports[from].get_texture())
	_mat.set_shader_parameter("tex_to", _ports[1 - from].get_texture())
	_mat.set_shader_parameter("paper", ReadingTheme.bg())
	_mat.set_shader_parameter("spine", size.x / 2.0 if metrics.columns == 2 else 0.0)
	_mat.set_shader_parameter("mode", _mode if _mode > 0 else 1)
	_ready_to_show = true
	_apply()
	if _pending_release != 0:
		release(_pending_release > 0)


## `amount` runs from 0 (untouched) to 1 (turned).
func drag_to(amount: float, tilt := 1.0) -> void:
	_tilt = tilt
	_progress = clampf(amount, 0.0, 1.0) if _forward else 1.0 - clampf(amount, 0.0, 1.0)
	_apply()


func release(finish: bool) -> void:
	if not busy:
		return
	_will_finish = finish
	if not _ready_to_show:
		_pending_release = 1 if finish else -1
		return
	_pending_release = 0
	var goal := 1.0 if finish == _forward else 0.0
	var time: float = Store.setting("flip_time") * maxf(0.35, absf(goal - _progress))
	if _mode == 0:
		time = 0.0
	if _tween:
		_tween.kill()
	if time <= 0.0:
		_end(finish)
		return
	_tween = create_tween()
	_tween.tween_method(func(v: float) -> void:
		_progress = v
		_apply(), _progress, goal, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_callback(_end.bind(finish))


## Completes a running turn at once, so that quick taps are never lost.
func finish_now() -> void:
	if busy:
		_end(_will_finish)


## Seconds that turn() takes.
func turn_time() -> float:
	return 0.0 if Store.setting("flip") == "none" else float(Store.setting("flip_time"))


func turn(target: PageView.Spread, forward: bool) -> void:
	begin(target, forward)
	release(true)


func _end(finish: bool) -> void:
	var t := _target
	if finish:
		_current = 1 - _current
	cancel()
	queue_redraw()
	if finish:
		turned.emit(t)


func _paint(i: int) -> void:
	_views[i].queue_redraw()
	_ports[i].render_target_update_mode = SubViewport.UPDATE_ONCE


func _apply() -> void:
	if not _ready_to_show:
		return
	_mat.set_shader_parameter("progress", _progress)
	if _mode == 4:
		_fold(_progress)
	queue_redraw()


## Places the fold so that the dragged corner travels from the outer edge across the binding.
func _fold(p: float) -> void:
	var spine := size.x / 2.0 if metrics.columns == 2 else 0.0
	var sheet := size.x - spine
	var corner := Vector2(size.x, size.y if _from_bottom else 0.0)
	var lift := sin(PI * p) * minf(size.y, sheet) * 0.28 * _tilt
	var at := Vector2(lerpf(size.x, 2.0 * spine - size.x, p), corner.y + (-lift if _from_bottom else lift))
	var v := corner - at
	var dir := v.normalized() if v.length() > 0.5 else Vector2.RIGHT
	var radius := sheet * 0.11 * smoothstep(0.0, 0.18, p) * (1.0 - smoothstep(0.72, 1.0, p))
	var axis := (corner.dot(dir) + at.dot(dir) - PI * radius) / 2.0
	# the sheet is bound: the fold must not cross the spine
	axis = maxf(axis, maxf(Vector2(spine, 0.0).dot(dir), Vector2(spine, size.y).dot(dir)))
	_mat.set_shader_parameter("dir", dir)
	_mat.set_shader_parameter("axis", axis)
	_mat.set_shader_parameter("radius", radius)
