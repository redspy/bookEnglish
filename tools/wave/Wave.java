package com.godot.game;

/**
 * Finds a hand waved in front of the camera: the middle of what changed between two small grey pictures
 * must travel far enough sideways within a moment. Knows nothing of Android, so tests/WaveTest.java runs it on a PC.
 */
public final class Wave {
	public static final int NEXT = 1, PREVIOUS = -1;
	private static final int STEP = 18; // a grey value changing more than this counts as movement
	private static final float[] FAR = { 0.4f, 0.27f, 0.16f }; // part of the picture the hand must cross, by sensitivity
	private final int w, h;
	private byte[] last;
	private final float[] xs = new float[64], ys = new float[64];
	private int count;
	private long began, moved, rest;
	public int sensitivity = 1;

	public Wave(int w, int h) {
		this.w = w;
		this.h = h;
	}

	/**
	 * grey: w * h values of the camera picture as the sensor sees it; turn: how far the picture must be turned clockwise
	 * after mirroring, in degrees, to look like a mirror held in front of the reader. Returns NEXT when the hand went
	 * to the left of the screen (as when turning a paper page), PREVIOUS when it went to the right, or 0.
	 */
	public int feed(byte[] grey, long ms, int turn) {
		byte[] before = last;
		last = grey.clone();
		if (before == null)
			return 0;
		int n = 0;
		float sx = 0, sy = 0;
		for (int y = 0; y < h; y++)
			for (int x = 0; x < w; x++) {
				int i = y * w + x;
				if (Math.abs((grey[i] & 255) - (before[i] & 255)) > STEP) {
					n++;
					sx += x;
					sy += y;
				}
			}
		float part = n / (float) (w * h);
		if (ms < rest || part > 0.6f) { // just turned, or the whole picture changed: light or the device itself moved
			count = 0;
			return 0;
		}
		int found = 0;
		if (part >= 0.03f) {
			if (count == 0)
				began = ms;
			if (count < xs.length) {
				xs[count] = sx / n / (w - 1);
				ys[count] = sy / n / (h - 1);
				count++;
			}
			moved = ms;
			if (ms - began > 900)
				found = end(turn);
		} else if (count > 0 && ms - moved > 120)
			found = end(turn);
		if (found != 0)
			rest = ms + 900;
		return found;
	}

	private int end(int turn) {
		int n = count;
		count = 0;
		if (n < 3)
			return 0;
		float dx = (xs[n - 1] + xs[n - 2] - xs[0] - xs[1]) / 2, dy = (ys[n - 1] + ys[n - 2] - ys[0] - ys[1]) / 2;
		float x = -dx, y = dy; // mirrored
		for (int t = ((turn % 360) + 360) % 360; t >= 90; t -= 90) { // clockwise on a screen whose y grows downwards
			float k = x;
			x = -y;
			y = k;
		}
		if (Math.abs(x) < FAR[Math.max(0, Math.min(2, sensitivity))] || Math.abs(x) < 1.5f * Math.abs(y))
			return 0;
		return x < 0 ? NEXT : PREVIOUS;
	}
}
