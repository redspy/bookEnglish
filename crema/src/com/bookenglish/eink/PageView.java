package com.bookenglish.eink;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.util.LruCache;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;

import com.bookenglish.eink.core.Epub;
import com.bookenglish.eink.core.Layout;

import org.json.JSONArray;
import org.json.JSONObject;

/** Draws one page and tells the reader what the finger did. */
final class PageView extends View {
	interface Listener {
		void tapped(float x, float y);

		void swiped(boolean forward);

		void selected(int start, int end, float y);
	}

	// what to show; set by the reader before invalidate()
	Layout.Page page;
	Fonts fonts;
	Epub book;
	int left, top, chapter;
	String header = "", clock = "", footerLeft = "", footerRight = "", message = "";
	boolean bars = true, bookmarked;
	float progress;
	JSONArray highlights = new JSONArray();
	int selectionStart, selectionEnd;

	private final Listener listener;
	private final Paint small = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
	private final Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
	private final Paint picture = new Paint(Paint.FILTER_BITMAP_FLAG | Paint.DITHER_FLAG);
	private final LruCache<String, Bitmap> pictures = new LruCache<String, Bitmap>(12 << 20) {
		@Override
		protected int sizeOf(String key, Bitmap b) {
			return b.getByteCount();
		}
	};
	private final float slop;
	private float downX, downY;
	private boolean selecting, moved;
	private Layout.Word from;
	private final Runnable hold = this::held;

	PageView(Context c, Listener listener) {
		super(c);
		this.listener = listener;
		slop = ViewConfiguration.get(c).getScaledTouchSlop();
		small.setTextSize(Ui.dp(12));
	}

	void forget() {
		pictures.evictAll();
	}

	@Override
	protected void onDraw(Canvas c) {
		c.drawColor(Color.WHITE);
		int w = getWidth(), h = getHeight();
		if (!message.isEmpty()) {
			small.setTextSize(Ui.dp(17));
			c.drawText(message, (w - small.measureText(message)) / 2, h / 2f, small);
			small.setTextSize(Ui.dp(12));
		}
		if (page == null) {
			return;
		}
		for (int i = 0; i < highlights.length(); i++) {
			JSONObject o = highlights.optJSONObject(i);
			if (o.optInt("chapter") == chapter) {
				mark(c, o.optInt("start"), o.optInt("end"), 0xFFCFCFCF);
			}
		}
		mark(c, selectionStart, selectionEnd, 0xFFA8A8A8);
		for (Layout.Picture p : page.pictures) {
			RectF r = new RectF(left + p.x, top + p.y, left + p.x + p.w, top + p.y + p.h);
			Bitmap b = p.rule ? null : picture(p);
			if (b != null) {
				c.drawBitmap(b, null, r, picture);
			} else {
				fill.setColor(p.rule ? 0xFF666666 : 0xFFE0E0E0);
				c.drawRect(r, fill);
			}
		}
		for (Layout.Word word : page.words) {
			float x = left + word.x, y = top + word.y;
			c.drawText(word.text, x, y, fonts.paint(word.font, word.size));
			if (word.style.underline || word.style.strike || !word.style.link.isEmpty()) {
				float ly = y + word.size * (word.style.strike ? -0.28f : 0.14f);
				fill.setColor(word.style.link.isEmpty() || word.style.underline ? Color.BLACK : 0xFF777777);
				c.drawRect(x, ly, x + word.w, ly + Math.max(1, Ui.dp(1)), fill);
			}
		}
		if (bars) {
			bars(c, w, h);
		}
		if (bookmarked) {
			float x = w - Ui.dp(34), tip = Ui.dp(30);
			Path p = new Path();
			p.moveTo(x, 0);
			p.lineTo(x + Ui.dp(16), 0);
			p.lineTo(x + Ui.dp(16), tip);
			p.lineTo(x + Ui.dp(8), tip - Ui.dp(8));
			p.lineTo(x, tip);
			p.close();
			fill.setColor(Color.BLACK);
			c.drawPath(p, fill);
		}
	}

	private void bars(Canvas c, int w, int h) {
		float side = Math.max(Ui.dp(12), left), y = Ui.dp(19);
		float end = w - side - (bookmarked ? Ui.dp(30) : 0) - small.measureText(clock);
		c.drawText(clock, end, y, small);
		float room = end - side - Ui.dp(12);
		String s = header;
		if (small.measureText(s) > room) {
			s = s.substring(0, small.breakText(s, true, Math.max(0, room - small.measureText("…")), null)) + "…";
		}
		c.drawText(s, side, y, small);
		y = h - Ui.dp(10);
		c.drawText(footerLeft, side, y, small);
		c.drawText(footerRight, w - side - small.measureText(footerRight), y, small);
		fill.setColor(0xFFCCCCCC);
		c.drawRect(0, h - Ui.dp(3), w, h, fill);
		fill.setColor(0xFF444444);
		c.drawRect(0, h - Ui.dp(3), w * progress, h, fill);
	}

	private Bitmap picture(Layout.Picture p) {
		Bitmap b = pictures.get(p.path);
		if (b == null) {
			b = Store.decode(book.readBytes(p.path), Math.round(p.w));
			if (b != null) {
				pictures.put(p.path, b);
			}
		}
		return b;
	}

	private void mark(Canvas c, int start, int end, int color) {
		if (end <= page.start || start >= page.end || end <= start) {
			return;
		}
		fill.setColor(color);
		RectF run = null;
		for (Layout.Word w : page.words) {
			if (w.end <= start || w.start >= end || w.end == w.start) {
				continue;
			}
			RectF r = new RectF(left + w.x - 2, top + w.y - w.size, left + w.x + w.w + 2, top + w.y + w.size * 0.34f);
			if (run != null && Math.abs(run.bottom - r.bottom) < w.size * 0.3f) { // same line: join, so that gaps are covered
				run.union(r);
			} else {
				if (run != null) {
					c.drawRect(run, fill);
				}
				run = r;
			}
		}
		if (run != null) {
			c.drawRect(run, fill);
		}
	}

	/** Word at a position of this view, or null. With `nearest` the closest word of the page is returned. */
	Layout.Word wordAt(float x, float y, boolean nearest) {
		Layout.Word best = null;
		float distance = Float.MAX_VALUE;
		x -= left;
		y -= top;
		for (Layout.Word w : page == null ? java.util.Collections.<Layout.Word>emptyList() : page.words) {
			if (w.end == w.start) {
				continue;
			}
			float dx = Math.max(0, Math.max(w.x - x, x - w.x - w.w)), dy = Math.max(0, Math.max(w.lineTop - y, y - w.lineTop - w.lineHeight));
			if (dx + dy * 20 < distance) {
				distance = dx + dy * 20;
				best = w;
			}
		}
		return nearest || distance < Ui.dp(10) ? best : null;
	}

	private void held() {
		from = wordAt(downX, downY, false);
		if (from != null) {
			selecting = true;
			select(from, from);
		}
	}

	private void select(Layout.Word a, Layout.Word b) {
		int start = Math.min(a.wholeStart, b.wholeStart), end = Math.max(a.wholeEnd, b.wholeEnd);
		if (start != selectionStart || end != selectionEnd) {
			selectionStart = start;
			selectionEnd = end;
			invalidate();
		}
	}

	@Override
	public boolean onTouchEvent(MotionEvent e) {
		float x = e.getX(), y = e.getY(), dx = x - downX, dy = y - downY;
		switch (e.getActionMasked()) {
			case MotionEvent.ACTION_DOWN:
				downX = x;
				downY = y;
				selecting = moved = false;
				postDelayed(hold, 450);
				break;
			case MotionEvent.ACTION_MOVE:
				if (selecting) {
					select(from, wordAt(x, y, true));
				} else if (Math.abs(dx) > slop || Math.abs(dy) > slop) {
					moved = true;
					removeCallbacks(hold);
				}
				break;
			case MotionEvent.ACTION_UP:
				removeCallbacks(hold);
				if (selecting) {
					listener.selected(selectionStart, selectionEnd, y);
				} else if (!moved) {
					listener.tapped(x, y);
				} else if (Math.abs(dx) > Ui.dp(24) && Math.abs(dx) > Math.abs(dy)) {
					listener.swiped(dx < 0);
				}
				break;
			case MotionEvent.ACTION_CANCEL:
				removeCallbacks(hold);
				break;
			default:
		}
		return true;
	}
}
