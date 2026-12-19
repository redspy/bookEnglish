extends SceneTree
## godot --headless --path . -s crema/books.gd -- OUT_DIR
## Copies the built-in books with grey PNG pictures: the old Android of the Crema cannot show SVG.


func _init() -> void:
	var out := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	for f in DirAccess.get_files_at("res://books"):
		if not f.ends_with(".epub"):
			continue
		var from := ZIPReader.new()
		var to := ZIPPacker.new()
		if from.open("res://books/" + f) != OK or to.open(out + "/" + f) != OK:
			printerr("cannot convert ", f)
			quit(1)
			return
		for n in from.get_files():
			var b := from.read_file(n)
			if n.ends_with(".svg"):
				var im := Image.new()
				im.load_svg_from_buffer(b)
				im.load_svg_from_buffer(b, 720.0 / im.get_width())
				var white := Image.create(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8)
				white.fill(Color.WHITE)
				im.convert(Image.FORMAT_RGBA8)
				white.blend_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO)
				white.convert(Image.FORMAT_L8)
				b = white.save_png_to_buffer()
				n = n.trim_suffix(".svg") + ".png"
			elif n.get_extension() in ["opf", "xhtml", "css", "ncx"]:
				b = b.get_string_from_utf8().replace(".svg", ".png").replace("image/svg+xml", "image/png").to_utf8_buffer()
			to.start_file(n)
			to.write_file(b)
			to.close_file()
		to.close()
		from.close()
	quit()
