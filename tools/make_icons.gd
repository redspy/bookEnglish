extends SceneTree
## godot --headless --path . -s tools/make_icons.gd : renders the launcher icons from tools/icon_*.svg
func _init() -> void:
	for n: String in ["fg", "bg", "192"]:
		var im := Image.new()
		im.load_svg_from_buffer(FileAccess.get_file_as_bytes("res://tools/icon_%s.svg" % n))
		im.save_png("res://assets/icon_%s.png" % n)
	quit()
