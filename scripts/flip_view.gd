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
var _press := Vector2.INF ## where the finger took the page; INF when the page turns by itself
var _grab := Vector2.ZERO ## the point of the sheet's outer edge that is pulled ...
var _at := Vector2.ZERO ## ... and where it is now
var _arc := 1.0 ## how far the pulled point swings up (1) or down (-1) on its way
var _bend := 0.0 ## height of the point above that way when the finger let go
var _ready_to_show := false
var _tween: Tween
var _mat := ShaderMaterial.new()
var _will_finish := false
var _pending_speed := 0.0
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


## Prepares a turn; move it with drag() and end it with release().
func begin(target: PageView.Spread, forward: bool, press := Vector2.INF) -> void:
	cancel()
	busy = true
	_will_finish = false
	_target = target
	_forward = forward
	_mode = MODES.get(Store.setting("flip"), 4)
	_progress = 0.0 if forward else 1.0
	_press = press
	_grab = size
	_arc = 1.0
	_bend = 0.0
	if press.is_finite(): # near the top or the bottom the corner is pulled, in between the edge beside the finger
		_arc = clampf(press.y / size.y * 2.0 - 1.0, -1.0, 1.0)
		_grab.y = lerpf(press.y, size.y if _arc > 0.0 else 0.0, smoothstep(0.15, 0.6, absf(_arc)))
	_at = _way(_progress)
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
		release(_pending_release > 0, _pending_speed)


## Follows the finger. The pulled point starts at its place in the book and soon lies right under the finger.
func drag(finger: Vector2) -> void:
	var way := maxf(0.0, _press.x - finger.x if _forward else finger.x - _press.x)
	if _mode != 4:
		var amount := minf(way / (size.x * 0.92), 1.0)
		_progress = amount if _forward else 1.0 - amount
		_apply()
		return
	var room := _press.x if _forward else size.x - _press.x
	var rest := 1.0 - smoothstep(0.0, 1.0, way / clampf(room * 0.9, 60.0, size.x * 0.33))
	var start := Vector2(size.x if _forward else 2.0 * _spine() - size.x, _grab.y)
	_at = _under(finger) + (start - _under(_press)) * rest
	_at.x = clampf(_at.x, 2.0 * _spine() - size.x, size.x)
	_progress = (size.x - _at.x) / (2.0 * (size.x - _spine()))
	_apply()


## Where the pulled point has to be for a finger at `f`.
func _under(f: Vector2) -> Vector2:
	if _forward or _spine() > 0.0:
		return f
	# a single page comes back from outside the screen: there the fold follows the finger, not the edge
	return Vector2(2.0 * f.x - size.x, lerpf(_grab.y, f.y, sin(PI * clampf(f.x / size.x, 0.0, 1.0))))


func _spine() -> float:
	return size.x / 2.0 if metrics.columns == 2 else 0.0


## The way of the pulled point when no finger leads it.
func _way(p: float) -> Vector2:
	var sheet := size.x - _spine()
	return Vector2(size.x - 2.0 * sheet * p, _grab.y - _arc * sin(PI * p) * minf(size.y, sheet) * 0.28)


## `speed` is that of the finger in pixels per second; the page goes on as fast.
func release(finish: bool, speed := 0.0) -> void:
	if not busy:
		return
	_will_finish = finish
	if not _ready_to_show:
		_pending_release = 1 if finish else -1
		_pending_speed = speed
		return
	_pending_release = 0
	var goal := 1.0 if finish == _forward else 0.0
	var time: float = Store.setting("flip_time") * maxf(0.35, absf(goal - _progress))
	var led := _press.is_finite()
	if led and speed > 0.0: # an eased-out motion starts at PI / 2 times its mean speed
		var pixels := absf(goal - _progress) * 2.0 * (size.x - _spine())
		time = clampf(PI / 2.0 * pixels / speed, time * 0.5, time)
	if _mode == 0:
		time = 0.0
	if _tween:
		_tween.kill()
	if time <= 0.0:
		_end(finish)
		return
	var from := _progress
	_bend = _at.y - _way(from).y
	_tween = create_tween()
	_tween.tween_method(func(v: float) -> void:
		_progress = v
		_at = _way(v)
		_at.y += _bend * cos(PI / 2.0 * inverse_lerp(from, goal, v)) if not is_equal_approx(from, goal) else 0.0
		_apply(), from, goal, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT if led else Tween.EASE_IN_OUT)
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
		_fold()
	queue_redraw()


## Places the fold so that the pulled point of the sheet comes to lie at `_at`.
func _fold() -> void:
	var spine := _spine()
	var sheet := size.x - spine
	var at := _at
	for i in 2: # the sheet is bound: no point can get farther from the spine than it is on the sheet
		for s: Vector2 in [Vector2(spine, 0.0), Vector2(spine, size.y)]:
			at = s + (at - s).limit_length(_grab.distance_to(s))
	var v := _grab - at
	var way := v.length()
	var dir := v / way if way > 0.5 else Vector2.RIGHT
	# the roll opens as the sheet is lifted and flattens when it comes down on the other side
	var radius := minf(sheet * 0.11, way / PI) * (1.0 - smoothstep(0.72, 1.0, _progress))
	var axis := (_grab.dot(dir) + at.dot(dir) - PI * radius) / 2.0
	axis = maxf(axis, maxf(Vector2(spine, 0.0).dot(dir), Vector2(spine, size.y).dot(dir)))
	_mat.set_shader_parameter("dir", dir)
	_mat.set_shader_parameter("axis", axis)
	_mat.set_shader_parameter("radius", radius)
