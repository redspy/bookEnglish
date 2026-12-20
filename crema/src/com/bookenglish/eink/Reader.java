package com.bookenglish.eink;

import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Color;
import android.os.BatteryManager;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.bookenglish.eink.core.Chapter;
import com.bookenglish.eink.core.Epub;
import com.bookenglish.eink.core.Layout;
import com.bookenglish.eink.core.Words;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The reading screen: shows pages, remembers the place and offers the menu. */
final class Reader extends FrameLayout implements PageView.Listener {
	private static final int END = Integer.MAX_VALUE; // last page of a chapter

	/** A place in a chapter: an offset, an element id or a part of its length. */
	private static final class Target {
		int offset;
		String frag = "";
		float part = -1;

		Target(int offset) {
			this.offset = offset;
		}

		int in(Chapter c) {
			Integer a = c.anchors.get(frag);
			return a != null ? a : part >= 0 ? (int) (part * c.text.length()) : offset;
		}
	}

	private final MainActivity main;
	private final Store store;
	private final String id;
	private final JSONObject record;
	private final Epub book;
	private final PageView view;
	private final FrameLayout overlay;
	private final ExecutorService worker = Executors.newSingleThreadExecutor();
	private final Map<Integer, Layout> layouts = new HashMap<>(); // only touched while holding its lock
	private final List<int[]> jumps = new ArrayList<>(); // places to return to
	private volatile Layout.Config config;
	private volatile int version; // grows when the text has to be laid out again
	private volatile int wanted = -1; // chapter that shall be shown
	private Layout layout;
	private int chapter, page, at, turns;
	private Ui.Pages list;

	Reader(MainActivity main, Store store, String id) throws Epub.BadBook {
		super(main);
		this.main = main;
		this.store = store;
		this.id = id;
		record = store.book(id);
		book = new Epub(store.bookFile(id));
		view = new PageView(main, this);
		view.book = book;
		view.message = "책을 펴는 중…";
		overlay = new FrameLayout(main);
		addView(view);
		addView(overlay);
		setBackgroundColor(Color.WHITE);
		chapter = Math.min(Math.max(0, record.optInt("chapter")), book.spine.size() - 1);
		at = record.optInt("offset");
		store.put(record, "opened", (double) System.currentTimeMillis());
		work(store::save);
	}

	void close() {
		version++;
		worker.shutdown();
		store.save();
		view.forget();
		book.close();
	}

	@Override
	protected void onSizeChanged(int w, int h, int oldW, int oldH) {
		super.onSizeChanged(w, h, oldW, oldH);
		post(this::restyle);
	}

	/** Reads the view settings and breaks the pages anew. */
	private void restyle() {
		if (getWidth() == 0) {
			return;
		}
		Fonts fonts = new Fonts(main.getAssets(), store.word("font", "andika"), (int) store.number("weight", 1));
		boolean bars = store.flag("status_bar", true);
		int left = Ui.dp(store.number("margin_left", 26)), right = Ui.dp(store.number("margin_right", 26));
		int top = Ui.dp(store.number("margin_top", 16) + (bars ? 20 : 0)), bottom = Ui.dp(store.number("margin_bottom", 16) + (bars ? 20 : 0));
		Layout.Config c = new Layout.Config();
		c.meter = fonts;
		c.size = Ui.dp(store.number("font_size", 21));
		c.lineSpacing = store.number("line_spacing", 1.5);
		c.paragraphSpacing = store.number("paragraph_spacing", 0.6);
		c.indent = store.flag("indent", true);
		c.justify = store.flag("justify", true);
		c.width = getWidth() - left - right;
		c.height = getHeight() - top - bottom;
		version++;
		config = c;
		synchronized (layouts) {
			layouts.clear();
		}
		nextStyle = new Object[] { fonts, left, top, bars };
		load(chapter, new Target(at), 0);
	}

	private Object[] nextStyle; // used as soon as the first page in the new style is ready

	/** Shows a place, if needed after laying out its chapter. `dir` tells where to go on when the chapter is empty. */
	private void load(final int ch, final Target target, final int dir) {
		wanted = ch;
		final int v = version;
		Layout have;
		synchronized (layouts) {
			have = layouts.get(ch);
		}
		if (have != null && have.done()) {
			place(have, ch, target.in(have.chapter), dir);
			return;
		}
		work(() -> layOut(ch, v, target, dir));
	}

	private void work(Runnable r) {
		if (!worker.isShutdown()) {
			worker.execute(r);
		}
	}

	private void layOut(final int ch, final int v, final Target target, final int dir) {
		if (v != version || (target == null && Math.abs(ch - wanted) > 1)) {
			return;
		}
		Layout found;
		synchronized (layouts) {
			found = layouts.get(ch);
		}
		final long began = System.nanoTime();
		if (found == null) {
			found = new Layout(book, book.chapter(ch), config);
			synchronized (layouts) {
				if (v != version) {
					return;
				}
				layouts.put(ch, found);
			}
		}
		final Layout l = found;
		boolean told = target == null;
		final int offset = told ? 0 : target.in(l.chapter);
		while (l.step()) {
			if (v != version || (target == null && Math.abs(ch - wanted) > 1)) {
				return;
			}
			if (!told && offset != END && l.pageOf(offset) < l.ready()) {
				told = true;
				Log.i("BookEnglish", "page found in " + (System.nanoTime() - began) / 1000000 + " ms");
				post(() -> {
					if (v == version) {
						place(l, ch, offset, dir);
					}
				});
			}
		}
		Log.i("BookEnglish", "chapter " + ch + ": " + l.ready() + " pages, " + l.chapter.text.length() + " letters in " + (System.nanoTime() - began) / 1000000 + " ms");
		final boolean shown = told;
		if (target != null) {
			post(() -> {
				if (v != version || ch != wanted) {
					return;
				}
				if (!shown) {
					place(l, ch, offset, dir);
				} else if (layout == l) {
					describe(); // now the number of pages is known
					view.invalidate();
					ahead();
				}
			});
		}
	}

	private void place(Layout l, int ch, int offset, int dir) {
		if (ch != wanted) {
			return;
		}
		if (l.done() && l.chapter.blocks.isEmpty() && dir != 0 && ch + dir >= 0 && ch + dir < book.spine.size()) {
			load(ch + dir, new Target(dir > 0 ? 0 : END), dir);
			return;
		}
		if (nextStyle != null) {
			view.fonts = (Fonts) nextStyle[0];
			view.left = (Integer) nextStyle[1];
			view.top = (Integer) nextStyle[2];
			view.bars = (Boolean) nextStyle[3];
			nextStyle = null;
			view.forget();
		}
		layout = l;
		chapter = ch;
		page = l.pageOf(offset);
		at = offset == END ? l.page(page).start : offset;
		view.message = "";
		showPage();
		if (l.done()) {
			ahead();
		}
	}

	/** Prepares the neighbours, so that turning into them is quick, and drops everything else. */
	private void ahead() {
		synchronized (layouts) {
			for (Integer k : new ArrayList<>(layouts.keySet())) {
				if (Math.abs(k - chapter) > 1) {
					layouts.remove(k);
				}
			}
		}
		final int v = version;
		for (final int ch : new int[] { chapter + 1, chapter - 1 }) {
			if (ch >= 0 && ch < book.spine.size()) {
				work(() -> layOut(ch, v, null, 0));
			}
		}
	}

	private void showPage() {
		view.page = layout.page(page);
		view.chapter = chapter;
		view.highlights = record.optJSONArray("highlights");
		describe();
		store.put(record, "chapter", chapter);
		store.put(record, "offset", at);
		store.put(record, "percent", view.progress * 100.0);
		int every = (int) store.number("clean_every", 5);
		if (every > 0 && turns % every == 0) {
			Eink.clean(view);
		} else {
			view.invalidate();
		}
		turns++;
		if (turns % 5 == 0) {
			work(store::save);
		}
	}

	private void describe() {
		Layout.Page p = layout.page(page);
		float all = 0, before = 0;
		for (int i = 0; i < book.weights.size(); i++) {
			all += book.weights.get(i);
			before += i < chapter ? book.weights.get(i) : 0;
		}
		view.progress = Math.min(1, (before + book.weights.get(chapter) * Math.min(1f, p.end / (layout.chapter.text.length() + 1f))) / all);
		view.header = tocTitle();
		view.footerLeft = (page + 1) + " / " + (layout.done() ? layout.ready() : "…");
		view.footerRight = percent(view.progress);
		Intent b = main.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
		int level = b == null ? -1 : b.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) * 100 / Math.max(1, b.getIntExtra(BatteryManager.EXTRA_SCALE, 100));
		view.clock = new SimpleDateFormat("H:mm", Locale.KOREA).format(new Date()) + (level >= 0 ? "  전지 " + level + "%" : "");
		view.bookmarked = !bookmarksHere().isEmpty();
	}

	static String percent(double part) {
		return Math.round(part * 100) + "%";
	}

	private int tocIndex() {
		int best = -1;
		for (int i = 0; i < book.toc.size(); i++) {
			Epub.TocEntry t = book.toc.get(i);
			int ch = book.spineIndex(t.path);
			Integer a = ch == chapter ? layout.chapter.anchors.get(t.frag) : null;
			if (ch >= 0 && (ch < chapter || (ch == chapter && (a == null || a < layout.page(page).end)))) {
				best = i;
			}
		}
		return best;
	}

	private String tocTitle() {
		int i = tocIndex();
		return i < 0 ? record.optString("title") : book.toc.get(i).title;
	}

	private void turn(int by) {
		if (layout == null) {
			return;
		}
		view.selectionEnd = view.selectionStart = 0;
		int next = page + by;
		if (next >= 0 && next < layout.ready()) {
			page = next;
			at = layout.page(page).start;
			showPage();
		} else if (next < 0 && chapter > 0) {
			load(chapter - 1, new Target(END), -1);
		} else if (next > 0 && layout.done()) {
			if (chapter + 1 < book.spine.size()) {
				load(chapter + 1, new Target(0), 1);
			} else {
				main.say("마지막 쪽입니다.");
			}
		}
	}

	private void jump(int ch, Target t) {
		jumps.add(new int[] { chapter, at });
		hideMenu();
		turns = 0;
		load(ch, t, 1);
	}

	// --- touch and keys

	@Override
	public void tapped(float x, float y) {
		Layout.Word w = view.wordAt(x, y, false);
		if (w != null && !w.style.link.isEmpty() && follow(w.style.link)) {
			return;
		}
		if (x < getWidth() * 0.3f) {
			turn(-1);
		} else if (x > getWidth() * 0.7f) {
			turn(1);
		} else if (layout != null) {
			menu();
		}
	}

	private boolean follow(String link) {
		if (link.matches("(?i)[a-z][a-z0-9+.-]*:.*")) {
			return false; // pages of the internet
		}
		int ch = book.spineIndex(Epub.resolve(layout.chapter.path, link));
		if (ch < 0) {
			return false;
		}
		Target t = new Target(0);
		t.frag = link.contains("#") ? Epub.unescape(link.substring(link.indexOf('#') + 1)) : "";
		jump(ch, t);
		return true;
	}

	@Override
	public void swiped(boolean forward) {
		turn(forward ? 1 : -1);
	}

	/** Returns whether the key was used. */
	boolean key(int code) {
		boolean swap = store.flag("swap_keys", false);
		int by;
		switch (code) {
			case KeyEvent.KEYCODE_PAGE_DOWN:
			case KeyEvent.KEYCODE_DPAD_RIGHT:
				by = swap ? -1 : 1;
				break;
			case KeyEvent.KEYCODE_PAGE_UP:
			case KeyEvent.KEYCODE_DPAD_LEFT:
				by = swap ? 1 : -1;
				break;
			case KeyEvent.KEYCODE_MENU:
				if (overlay.getChildCount() > 0) {
					hideMenu();
				} else if (layout != null) {
					menu();
				}
				return true;
			case KeyEvent.KEYCODE_BACK:
				if (overlay.getChildCount() == 0) {
					return false;
				}
				hideMenu();
				return true;
			default:
				return false;
		}
		if (list != null) {
			list.turn(by);
		} else {
			if (overlay.getChildCount() > 0) {
				hideMenu();
			}
			turn(by);
		}
		return true;
	}

	// --- menu

	private void hideMenu() {
		list = null;
		overlay.removeAllViews();
		view.selectionEnd = view.selectionStart = 0;
		Eink.clean(view);
	}

	private LinearLayout panel(int gravity) {
		LinearLayout p = Ui.box(main, true);
		p.setBackgroundColor(Color.WHITE);
		p.setPadding(Ui.dp(14), Ui.dp(10), Ui.dp(14), Ui.dp(10));
		p.setClickable(true);
		overlay.addView(p, new LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, gravity));
		return p;
	}

	private static void space(View v, int top) {
		((LinearLayout.LayoutParams) v.getLayoutParams()).topMargin = Ui.dp(top);
	}

	/** The area between the panels closes the menu. */
	private void closer() {
		View v = new View(main);
		v.setOnClickListener(x -> hideMenu());
		overlay.addView(v);
	}

	private void menu() {
		overlay.removeAllViews();
		closer();
		LinearLayout head = panel(Gravity.TOP);
		TextView title = Ui.line(main, record.optString("title"), 18);
		title.getPaint().setFakeBoldText(true);
		head.addView(Ui.row(main, Ui.button(main, "서재", main::showShelf), 0, title, 1,
				Ui.button(main, view.bookmarked ? "책갈피 빼기" : "책갈피 꽂기", this::toggleBookmark), 0));
		head.addView(Ui.divider(main));
		space(head.getChildAt(1), 10);

		LinearLayout foot = panel(Gravity.BOTTOM);
		foot.addView(Ui.divider(main));
		TextView where = Ui.line(main, tocTitle() + "  ·  " + view.footerLeft + "쪽  ·  책의 " + view.footerRight, 15);
		where.setGravity(Gravity.CENTER);
		foot.addView(where);
		space(where, 10);
		foot.addView(new Slider());
		foot.addView(Ui.row(main, Ui.button(main, "◀ 앞 장", () -> chapterStep(-1)), 1,
				Ui.button(main, "읽던 곳으로", this::goBack), 1, Ui.button(main, "다음 장 ▶", () -> chapterStep(1)), 1));
		foot.addView(Ui.row(main, Ui.button(main, "목차", this::showToc), 1, Ui.button(main, "표시한 곳", this::showMarks), 1,
				Ui.button(main, "찾기", this::askSearch), 1, Ui.button(main, "보기 설정", () -> settings(0)), 1));
		space(foot.getChildAt(4), 10);
		((LinearLayout) foot.getChildAt(3)).getChildAt(1).setVisibility(jumps.isEmpty() ? INVISIBLE : VISIBLE);
	}

	private void chapterStep(int by) {
		int ch = chapter + by;
		if (ch >= 0 && ch < book.spine.size()) {
			jump(ch, new Target(0));
		}
	}

	private void goBack() {
		int[] p = jumps.remove(jumps.size() - 1);
		hideMenu();
		turns = 0;
		load(p[0], new Target(p[1]), 0);
	}

	/** Touching the bar goes to that part of the book. */
	private final class Slider extends View {
		private final android.graphics.Paint paint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);

		Slider() {
			super(main);
			setMinimumHeight(Ui.dp(48));
		}

		@Override
		protected void onMeasure(int w, int h) {
			setMeasuredDimension(MeasureSpec.getSize(w), Ui.dp(48));
		}

		@Override
		protected void onDraw(android.graphics.Canvas c) {
			float side = Ui.dp(12), y = getHeight() / 2f, x = side + (getWidth() - 2 * side) * view.progress;
			paint.setColor(0xFF999999);
			c.drawRect(side, y - Ui.dp(2), getWidth() - side, y + Ui.dp(2), paint);
			paint.setColor(Color.BLACK);
			c.drawRect(side, y - Ui.dp(2), x, y + Ui.dp(2), paint);
			c.drawCircle(x, y, Ui.dp(9), paint);
		}

		@Override
		public boolean onTouchEvent(android.view.MotionEvent e) {
			if (e.getActionMasked() == android.view.MotionEvent.ACTION_UP) {
				float side = Ui.dp(12);
				goToPart(Math.max(0, Math.min(0.9999f, (e.getX() - side) / (getWidth() - 2 * side))));
			}
			return true;
		}
	}

	private void goToPart(float part) {
		float all = 0;
		for (float w : book.weights) {
			all += w;
		}
		float left = part * all;
		int ch = 0;
		while (ch + 1 < book.spine.size() && left >= book.weights.get(ch)) {
			left -= book.weights.get(ch++);
		}
		Target t = new Target(0);
		t.part = Math.min(0.9999f, left / book.weights.get(ch));
		jump(ch, t);
	}

	private void showList(String title, List<Ui.Item> items, int start) {
		overlay.removeAllViews();
		list = new Ui.Pages(main, title, items, start, this::hideMenu);
		overlay.addView(list);
		Eink.clean(list);
	}

	private void showToc() {
		List<Ui.Item> items = new ArrayList<>();
		int here = tocIndex();
		for (int i = 0; i < book.toc.size(); i++) {
			final Epub.TocEntry t = book.toc.get(i);
			final int ch = book.spineIndex(t.path);
			items.add(new Ui.Item((i == here ? "▶ " : "") + t.title, "", t.level, () -> {
				if (ch >= 0) {
					Target target = new Target(0);
					target.frag = t.frag;
					jump(ch, target);
				}
			}));
		}
		showList("목차", items, Math.max(0, here));
	}

	// --- bookmarks and highlights

	private List<Integer> bookmarksHere() {
		List<Integer> out = new ArrayList<>();
		JSONArray all = record.optJSONArray("bookmarks");
		Layout.Page p = layout.page(page);
		for (int i = 0; i < all.length(); i++) {
			JSONObject o = all.optJSONObject(i);
			if (o.optInt("chapter") == chapter && o.optInt("offset") >= p.start && o.optInt("offset") < p.end) {
				out.add(i);
			}
		}
		return out;
	}

	/** JSONArray cannot remove anything on old Android. */
	private void removeFrom(String key, List<Integer> places) {
		JSONArray all = record.optJSONArray(key), kept = new JSONArray();
		for (int i = 0; i < all.length(); i++) {
			if (!places.contains(i)) {
				kept.put(all.optJSONObject(i));
			}
		}
		store.put(record, key, kept);
	}

	private void toggleBookmark() {
		List<Integer> here = bookmarksHere();
		if (here.isEmpty()) {
			Layout.Page p = layout.page(page);
			addMark("bookmarks", p.start, p.start, snippet(p.start, 60));
		} else {
			removeFrom("bookmarks", here);
		}
		store.save();
		describe();
		hideMenu();
	}

	private void addMark(String key, int start, int end, String text) {
		JSONObject o = new JSONObject();
		store.put(o, "chapter", chapter);
		store.put(o, "offset", start);
		store.put(o, "start", start);
		store.put(o, "end", end);
		store.put(o, "text", text);
		store.put(o, "where", tocTitle() + "  ·  " + view.footerRight);
		record.optJSONArray(key).put(o);
		store.put(record, key, record.optJSONArray(key));
	}

	private String snippet(int start, int length) {
		String t = layout.chapter.text;
		return t.substring(Math.min(start, t.length()), Math.min(t.length(), start + length)).replace(Chapter.OBJECT, ' ').replace('\n', ' ').trim();
	}

	private void showMarks() {
		List<Ui.Item> items = new ArrayList<>();
		for (String key : new String[] { "bookmarks", "highlights" }) {
			JSONArray all = record.optJSONArray(key);
			for (int i = 0; i < all.length(); i++) {
				final JSONObject o = all.optJSONObject(i);
				String text = o.optString("text");
				items.add(new Ui.Item((key.equals("bookmarks") ? "[책갈피] " : "[하이라이트] ") + (text.isEmpty() ? "(그림)" : text), o.optString("where"), 0,
						() -> jump(o.optInt("chapter"), new Target(o.optInt("offset")))));
			}
		}
		showList("책갈피와 하이라이트", items, 0);
	}

	@Override
	public void selected(final int start, final int end, float y) {
		overlay.removeAllViews();
		closer();
		final String text = snippet(start, end - start);
		LinearLayout p = panel(y > getHeight() * 0.6f ? Gravity.TOP : Gravity.BOTTOM);
		p.setBackground(Ui.frame(0));
		TextView t = Ui.text(main, text, 18);
		t.setMaxLines(3);
		t.getPaint().setFakeBoldText(true);
		p.addView(t);
		if (!Words.of(text).isEmpty()) {
			String meaning = Store.clean(text).contains(" ") ? "" : store.meaning(text);
			TextView m = Ui.text(main, meaning.isEmpty() ? "뜻을 찾는 중…" : meaning, 18);
			p.addView(m);
			if (meaning.isEmpty()) {
				findMeaning(text, m);
			}
		}
		final List<Integer> old = new ArrayList<>();
		JSONArray all = record.optJSONArray("highlights");
		for (int i = 0; i < all.length(); i++) {
			JSONObject o = all.optJSONObject(i);
			if (o.optInt("chapter") == chapter && o.optInt("start") < end && o.optInt("end") > start) {
				old.add(i);
			}
		}
		View row = Ui.row(main, Ui.button(main, old.isEmpty() ? "하이라이트" : "하이라이트 지우기", () -> {
			if (old.isEmpty()) {
				addMark("highlights", start, end, text);
			} else {
				removeFrom("highlights", old);
			}
			view.highlights = record.optJSONArray("highlights");
			store.save();
			hideMenu();
		}), 1, Ui.button(main, "책에서 찾기", () -> search(Store.clean(text))), 1, Ui.button(main, "닫기", this::hideMenu), 1);
		p.addView(row);
		space(row, 10);
	}

	/** Not done by the worker: turning pages must not wait for the internet. */
	private void findMeaning(final String text, final TextView label) {
		new Thread(() -> {
			String found;
			try {
				found = store.online(text);
				found = found.isEmpty() ? "사전에 뜻이 없습니다." : found + "  (Wiktionary)";
			} catch (IOException | JSONException e) {
				found = "뜻을 받지 못했습니다. 와이파이를 확인해 주세요.";
			}
			final String s = found;
			post(() -> label.setText(s));
		}).start();
	}

	// --- search

	private void askSearch() {
		hideMenu();
		main.ask("책에서 찾기", this::search);
	}

	private void search(final String what) {
		if (what.trim().isEmpty()) {
			return;
		}
		hideMenu();
		main.say("찾는 중입니다…");
		final int v = version;
		final Pattern pattern = Pattern.compile(Pattern.quote(what.trim()), Pattern.CASE_INSENSITIVE | Pattern.UNICODE_CASE);
		work(() -> {
			final List<Ui.Item> items = new ArrayList<>();
			for (int i = 0; i < book.spine.size() && items.size() < 200 && v == version; i++) {
				final int ch = i;
				Chapter c = book.chapter(ch);
				Matcher m = pattern.matcher(c.text);
				while (m.find() && items.size() < 200) {
					final int start = m.start(), end = m.end();
					int a = Math.max(0, start - 14);
					String s = (a > 0 ? "…" : "") + c.text.substring(a, Math.min(c.text.length(), end + 60)).replace('\n', ' ').replace(Chapter.OBJECT, ' ');
					items.add(new Ui.Item(s, "", 0, () -> {
						jump(ch, new Target(start));
						view.selectionStart = start;
						view.selectionEnd = end;
					}));
				}
			}
			post(() -> {
				if (v == version) {
					showList("‘" + what.trim() + "’ " + items.size() + (items.size() < 200 ? "곳" : "곳 이상"), items, 0);
				}
			});
		});
	}

	// --- settings

	private void settings(final int tab) {
		overlay.removeAllViews();
		closer();
		LinearLayout p = panel(Gravity.BOTTOM);
		p.setBackground(Ui.frame(0));
		Object[] tabs = new Object[8];
		String[] names = { "글자", "쪽", "기기", "닫기" };
		for (int i = 0; i < 4; i++) {
			final int n = i;
			TextView b = Ui.button(main, (i == tab ? "● " : "") + names[i], () -> {
				if (n < 3) {
					settings(n);
				} else {
					hideMenu();
				}
			});
			tabs[i * 2] = b;
			tabs[i * 2 + 1] = 1;
		}
		if (tab == 0) {
			choice(p, "글꼴", "font", Fonts.KEYS, Fonts.NAMES, 0);
			stepper(p, "글자 크기", "font_size", 21, 12, 44, 1, "%.0f");
			stepper(p, "글자 진하기", "weight", 1, 0, 4, 1, "%.0f");
			stepper(p, "줄 간격", "line_spacing", 1.5f, 1, 2.6f, 0.1f, "%.1f");
			stepper(p, "문단 간격", "paragraph_spacing", 0.6f, 0, 2, 0.1f, "%.1f");
		} else if (tab == 1) {
			stepper(p, "왼쪽 여백", "margin_left", 26, 0, 120, 4, "%.0f");
			stepper(p, "오른쪽 여백", "margin_right", 26, 0, 120, 4, "%.0f");
			stepper(p, "위 여백", "margin_top", 16, 0, 120, 4, "%.0f");
			stepper(p, "아래 여백", "margin_bottom", 16, 0, 120, 4, "%.0f");
			toggle(p, "양쪽 정렬", "justify", true);
			toggle(p, "첫 줄 들여쓰기", "indent", true);
			toggle(p, "머리글과 쪽 번호 보기", "status_bar", true);
		} else {
			choice(p, "화면 잔상 지우기", "clean_every", new String[] { "1", "3", "5", "10", "0" }, new String[] { "쪽마다", "3쪽마다", "5쪽마다", "10쪽마다", "안 함" }, 2);
			toggle(p, "쪽 넘김 단추 방향 바꾸기", "swap_keys", false);
		}
		View row = Ui.row(main, tabs); // at the bottom it stays in place when the tab changes
		p.addView(row);
		space(row, 10);
	}

	private void setting(LinearLayout p, String label, final Runnable less, final Runnable more, final TextView value) {
		TextView name = Ui.line(main, label, 16);
		value.setGravity(Gravity.CENTER);
		value.setMinimumWidth(Ui.dp(150));
		View row = Ui.row(main, name, 1, Ui.button(main, "－", less), 0, value, 0, Ui.button(main, "＋", more), 0);
		p.addView(row);
		space(row, 6);
	}

	private void changed(String key, Object value) {
		store.set(key, value);
		if (!key.equals("clean_every") && !key.equals("swap_keys")) {
			restyle();
		}
	}

	private void stepper(LinearLayout p, String label, final String key, final float normal, final float min, final float max, final float step, final String format) {
		final TextView value = Ui.line(main, "", 16);
		final Runnable show = () -> value.setText(String.format(Locale.ROOT, format, store.number(key, normal)));
		show.run();
		setting(p, label, () -> step(key, normal, -step, min, max, show), () -> step(key, normal, step, min, max, show), value);
	}

	private void step(String key, float normal, float by, float min, float max, Runnable show) {
		float old = store.number(key, normal), v = Math.round((old + by) * 10) / 10f;
		v = Math.max(min, Math.min(max, v));
		if (v != old) {
			changed(key, (double) v);
			show.run();
		}
	}

	private void choice(LinearLayout p, String label, final String key, final String[] keys, final String[] names, final int normal) {
		final TextView value = Ui.line(main, "", 16);
		final int[] at = { normal };
		for (int i = 0; i < keys.length; i++) {
			at[0] = store.word(key, keys[normal]).equals(keys[i]) ? i : at[0];
		}
		value.setText(names[at[0]]);
		final int n = keys.length;
		Runnable less = () -> pick(at, n - 1, key, keys, names, value), more = () -> pick(at, 1, key, keys, names, value);
		setting(p, label, less, more, value);
	}

	private void pick(int[] at, int by, String key, String[] keys, String[] names, TextView value) {
		at[0] = (at[0] + by) % keys.length;
		changed(key, keys[at[0]]);
		value.setText(names[at[0]]);
	}

	private void toggle(LinearLayout p, String label, final String key, final boolean normal) {
		final TextView b = Ui.button(main, store.flag(key, normal) ? "켜짐" : "꺼짐", () -> { });
		b.setOnClickListener(v -> {
			boolean on = !store.flag(key, normal);
			changed(key, on);
			b.setText(on ? "켜짐" : "꺼짐");
		});
		View row = Ui.row(main, Ui.line(main, label, 16), 1, b, 0);
		p.addView(row);
		space(row, 6);
	}
}
