package com.bookenglish.eink;

import android.content.Context;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.util.List;

/** Plain black and white building blocks: no animation, no shadows, large targets. */
final class Ui {
	static float density = 1;

	private Ui() {
	}

	static int dp(float v) {
		return Math.round(v * density);
	}

	static TextView text(Context c, CharSequence s, float size) {
		TextView t = new TextView(c);
		t.setText(s);
		t.setTextColor(Color.BLACK);
		t.setTextSize(size);
		return t;
	}

	static TextView line(Context c, CharSequence s, float size) {
		TextView t = text(c, s, size);
		t.setSingleLine();
		t.setEllipsize(TextUtils.TruncateAt.END);
		t.setGravity(Gravity.CENTER_VERTICAL);
		return t;
	}

	static TextView button(Context c, CharSequence s, final Runnable action) {
		TextView t = text(c, s, 16);
		t.setGravity(Gravity.CENTER);
		t.setPadding(dp(12), 0, dp(12), 0);
		t.setMinimumHeight(dp(48));
		t.setSingleLine();
		t.setBackground(frame(6));
		t.setOnClickListener(v -> action.run());
		return t;
	}

	static GradientDrawable frame(float radius) {
		GradientDrawable d = new GradientDrawable();
		d.setColor(Color.WHITE);
		d.setStroke(Math.max(1, dp(1)), Color.BLACK);
		d.setCornerRadius(dp(radius));
		return d;
	}

	static LinearLayout box(Context c, boolean vertical) {
		LinearLayout l = new LinearLayout(c);
		l.setOrientation(vertical ? LinearLayout.VERTICAL : LinearLayout.HORIZONTAL);
		l.setGravity(vertical ? Gravity.NO_GRAVITY : Gravity.CENTER_VERTICAL);
		return l;
	}

	/** Puts views side by side; the ones with weight share the remaining room. */
	static LinearLayout row(Context c, Object... viewsAndWeights) {
		LinearLayout l = box(c, false);
		for (int i = 0; i < viewsAndWeights.length; i += 2) {
			float weight = ((Number) viewsAndWeights[i + 1]).floatValue();
			LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(weight > 0 ? 0 : ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT, weight);
			p.leftMargin = i > 0 ? dp(8) : 0;
			l.addView((View) viewsAndWeights[i], p);
		}
		return l;
	}

	static View divider(Context c) {
		View v = new View(c);
		v.setBackgroundColor(Color.BLACK);
		v.setLayoutParams(new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, Math.max(1, dp(1))));
		return v;
	}

	/** One entry of a list. */
	static final class Item {
		final CharSequence text, detail;
		final Runnable action;
		final float indent;

		Item(CharSequence text, CharSequence detail, float indent, Runnable action) {
			this.text = text;
			this.detail = detail;
			this.indent = indent;
			this.action = action;
		}
	}

	/** A list that turns pages instead of scrolling. Fills the view it is put into. */
	static final class Pages extends LinearLayout {
		private final List<Item> items;
		private final LinearLayout rows;
		private final TextView where;
		private final LinearLayout foot;
		private int first, perPage;

		Pages(Context c, CharSequence title, List<Item> items, int start, Runnable close) {
			this(c, title, items, start, "닫기", close);
		}

		Pages(Context c, CharSequence title, List<Item> items, int start, String closeLabel, Runnable close) {
			super(c);
			this.items = items;
			first = start;
			setOrientation(VERTICAL);
			setBackgroundColor(Color.WHITE);
			setPadding(dp(16), dp(10), dp(16), dp(10));
			setClickable(true); // nothing below may be touched
			TextView head = line(c, title, 20);
			head.getPaint().setFakeBoldText(true);
			addView(row(c, head, 1, button(c, closeLabel, close), 0));
			rows = box(c, true);
			LayoutParams p = new LayoutParams(LayoutParams.MATCH_PARENT, 0, 1);
			p.topMargin = dp(8);
			addView(rows, p);
			where = line(c, "", 15);
			where.setGravity(Gravity.CENTER);
			foot = row(c, button(c, "◀ 이전", () -> turn(-1)), 0, where, 1, button(c, "다음 ▶", () -> turn(1)), 0);
			addView(foot);
		}

		@Override
		protected void onSizeChanged(int w, int h, int oldW, int oldH) {
			super.onSizeChanged(w, h, oldW, oldH);
			post(() -> {
				perPage = Math.max(1, rows.getHeight() / dp(57));
				first = first / perPage * perPage;
				fill();
			});
		}

		void turn(int by) {
			int next = first + by * perPage;
			if (perPage > 0 && next >= 0 && next < items.size()) {
				first = next;
				fill();
			}
		}

		private void fill() {
			rows.removeAllViews();
			Context c = getContext();
			if (items.isEmpty()) {
				TextView none = text(c, "아직 없습니다.", 17);
				none.setPadding(0, dp(24), 0, 0);
				rows.addView(none);
			}
			for (int i = first; i < Math.min(items.size(), first + perPage); i++) {
				final Item it = items.get(i);
				LinearLayout lines = box(c, true);
				lines.addView(line(c, it.text, 17));
				if (it.detail.length() > 0) {
					lines.addView(line(c, it.detail, 13));
				}
				LinearLayout r = box(c, false);
				r.addView(lines, new LayoutParams(0, LayoutParams.WRAP_CONTENT, 1));
				r.setPadding(dp(4 + 16 * it.indent), 0, dp(4), 0);
				r.setOnClickListener(v -> it.action.run());
				rows.addView(r, new LayoutParams(LayoutParams.MATCH_PARENT, dp(56)));
				rows.addView(divider(c));
			}
			int count = (items.size() + perPage - 1) / perPage;
			where.setText((first / perPage + 1) + " / " + count);
			foot.setVisibility(count > 1 ? VISIBLE : INVISIBLE);
		}
	}
}
