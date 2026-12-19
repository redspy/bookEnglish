"""Adds volume key handling to Godot's Android activity (see build_android.sh)."""
import sys

CODE = '''
	private static volatile boolean volumeKeysTurnPages = false;

	/** Called from ReaderView: while true, volume keys reach the app but leave the phone volume alone. */
	public static void setVolumeKeysTurnPages(boolean on) {
		volumeKeysTurnPages = on;
	}

	@Override
	public boolean dispatchKeyEvent(android.view.KeyEvent event) {
		boolean used = super.dispatchKeyEvent(event);
		int key = event.getKeyCode();
		boolean volume = key == android.view.KeyEvent.KEYCODE_VOLUME_UP || key == android.view.KeyEvent.KEYCODE_VOLUME_DOWN;
		return used || (volume && volumeKeysTurnPages);
	}
'''
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
if "volumeKeysTurnPages" not in text:
    start = "public class GodotApp extends GodotActivity {\n"
    if text.count(start) != 1:
        sys.exit("GodotApp.java looks different; check tools/patch_activity.py")
    open(path, "w", encoding="utf-8", newline="\n").write(text.replace(start, start + CODE))
