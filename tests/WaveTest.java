import com.godot.game.Wave;

/** Waves drawn as a dark block moving over a light picture; run by tests/run.sh. */
public class WaveTest {
	static int fails;

	static void check(boolean ok, String what) {
		System.out.println((ok ? "ok   " : "FAIL ") + what);
		if (!ok)
			fails++;
	}

	/** A hand moving across the picture as the sensor sees it, from (x0, y0) to (x1, y1) in parts of the picture. */
	static int wave(Wave w, long[] t, float x0, float y0, float x1, float y1, int frames, int turn) {
		int got = 0;
		for (int f = 0; f <= frames + 8; f++) {
			float k = Math.min(1f, f / (float) frames);
			byte[] g = new byte[32 * 24];
			java.util.Arrays.fill(g, (byte) 200);
			if (f <= frames) {
				int cx = Math.round((x0 + (x1 - x0) * k) * 31), cy = Math.round((y0 + (y1 - y0) * k) * 23);
				for (int y = Math.max(0, cy - 5); y <= Math.min(23, cy + 5); y++)
					for (int x = Math.max(0, cx - 4); x <= Math.min(31, cx + 4); x++)
						g[y * 32 + x] = 40;
			}
			got |= w.feed(g, t[0] += 66, turn) & 3;
		}
		t[0] += 1000;
		return got == 3 ? -1 : got;
	}

	public static void main(String[] a) {
		Wave w = new Wave(32, 24);
		long[] t = { 0 };
		// a screen held the way the sensor lies: no turn; mirrored, so the hand going right on the sensor goes left on the screen
		check(wave(w, t, 0.1f, 0.5f, 0.9f, 0.5f, 8, 0) == Wave.NEXT, "right on the sensor: next page");
		check(wave(w, t, 0.9f, 0.5f, 0.1f, 0.5f, 8, 0) == Wave.PREVIOUS, "left on the sensor: previous page");
		// a tablet upright: front sensor at 270 degrees, turned 90 degrees clockwise to the screen
		check(wave(w, t, 0.5f, 0.1f, 0.5f, 0.9f, 8, 90) == Wave.NEXT, "upright: down on the sensor is left on the screen");
		check(wave(w, t, 0.5f, 0.9f, 0.5f, 0.1f, 8, 90) == Wave.PREVIOUS, "upright: up on the sensor is right on the screen");
		check(wave(w, t, 0.1f, 0.5f, 0.9f, 0.5f, 8, 90) == 0, "upright: a hand going up the screen turns nothing");
		check(wave(w, t, 0.4f, 0.5f, 0.6f, 0.5f, 4, 0) == 0, "a short movement turns nothing");
		w.sensitivity = 2;
		check(wave(w, t, 0.3f, 0.5f, 0.6f, 0.5f, 4, 0) == Wave.NEXT, "high sensitivity: a shorter wave is enough");
		w.sensitivity = 1;
		check(wave(w, t, 0.1f, 0.5f, 0.9f, 0.5f, 40, 0) == 0, "a slow movement turns nothing");
		int got = 0; // the whole picture changes: the light went on
		for (int f = 0; f < 6; f++) {
			byte[] g = new byte[32 * 24];
			java.util.Arrays.fill(g, (byte) (f % 2 == 0 ? 60 : 220));
			got |= w.feed(g, t[0] += 66, 0);
		}
		check(got == 0, "light changing turns nothing");
		System.out.println(fails == 0 ? "wave done, 0 failed" : "wave FAILED " + fails);
		System.exit(fails == 0 ? 0 : 1);
	}
}
