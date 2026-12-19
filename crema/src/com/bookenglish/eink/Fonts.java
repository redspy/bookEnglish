package com.bookenglish.eink;

import android.content.res.AssetManager;
import android.graphics.Paint;
import android.graphics.Typeface;

import com.bookenglish.eink.core.Layout;

import java.util.HashMap;
import java.util.Map;

/** The four faces of the chosen font. Letters that it lacks come from the fonts of the device. */
final class Fonts implements Layout.Meter {
	static final String[] KEYS = { "andika", "kopub", "nanum", "literata" };
	static final String[] NAMES = { "Andika (쉬운 글씨)", "KoPub 바탕체", "나눔고딕", "Literata (책 글씨)" };
	private static final String[][] FILES = {
		{ "Andika-Regular", "Andika-Bold", "Andika-Italic", "Andika-BoldItalic" },
		{ "KoPubBatang-Regular", "KoPubBatang-Bold", "KoPubBatang-Regular", "KoPubBatang-Bold" },
		{ "NanumGothic-Regular", "NanumGothic-Bold", "NanumGothic-Regular", "NanumGothic-Bold" },
		{ "Literata", "Literata", "Literata-Italic", "Literata-Italic" },
	};
	private static final Map<String, Typeface> LOADED = new HashMap<>(); // old Android never frees a typeface

	private final Paint[] paints = new Paint[4];
	private final Map<String, Float> widths = new HashMap<>();

	/** `weight` 0 to 3 makes thin letters darker on the grey screen. */
	Fonts(AssetManager assets, String key, int weight) {
		int f = index(key);
		for (int i = 0; i < 4; i++) {
			Paint p = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG | Paint.DEV_KERN_TEXT_FLAG);
			p.setTypeface(face(assets, FILES[f][i]));
			p.setFakeBoldText(f == 3 && i % 2 == 1);
			p.setTextSkewX((f == 1 || f == 2) && i > 1 ? -0.2f : 0);
			if (weight > 0) {
				p.setStyle(Paint.Style.FILL_AND_STROKE);
				p.setStrokeWidth(weight * 0.35f);
			}
			paints[i] = p;
		}
	}

	static int index(String key) {
		for (int i = 0; i < KEYS.length; i++) {
			if (KEYS[i].equals(key)) {
				return i;
			}
		}
		return 0;
	}

	private static synchronized Typeface face(AssetManager assets, String file) {
		Typeface t = LOADED.get(file);
		if (t == null) {
			t = Typeface.createFromAsset(assets, "fonts/" + file + ".ttf");
			LOADED.put(file, t);
		}
		return t;
	}

	/** Only for drawing on the main thread. */
	Paint paint(int font, int px) {
		Paint p = new Paint(paints[font]);
		p.setTextSize(px);
		return p;
	}

	@Override
	public synchronized float width(String s, int font, int px) {
		String key = (char) (px * 4 + font) + s;
		Float w = widths.get(key);
		if (w == null) {
			paints[font].setTextSize(px);
			w = paints[font].measureText(s);
			if (widths.size() > 20000) {
				widths.clear();
			}
			widths.put(key, w);
		}
		return w;
	}

	@Override
	public synchronized float ascent(int px) {
		paints[0].setTextSize(px);
		return -paints[0].ascent();
	}

	@Override
	public synchronized float descent(int px) {
		paints[0].setTextSize(px);
		return paints[0].descent();
	}
}
