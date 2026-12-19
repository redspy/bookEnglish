package com.bookenglish.eink;

import android.content.Context;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.text.TextUtils;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.bookenglish.eink.core.Catalog;
import com.bookenglish.eink.core.Epub;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Finds free books at Project Gutenberg and puts them on the shelf. */
final class FreeBooks extends FrameLayout {
	private static final String SITE = "https://www.gutenberg.org";
	private static final String[][] SHELVES = {
		{ "인기 있는 책", "/ebooks/search.opds/?query=l.en&sort_order=downloads" },
		{ "어린이 그림책", "/ebooks/bookshelf/22.opds" },
		{ "동화와 신화", "/ebooks/bookshelf/216.opds" },
		{ "어린이와 청소년 책", "/ebooks/bookshelf/636.opds" },
		{ "새로 들어온 책", "/ebooks/search.opds/?query=l.en&sort_order=release_date" },
	};

	private interface Job<T> {
		T run() throws IOException, Epub.BadBook;
	}

	private interface Result<T> {
		void ready(T value);
	}

	private final MainActivity main;
	private final Store store;
	private final ExecutorService worker = Executors.newSingleThreadExecutor();
	private final List<View> screens = new ArrayList<>(); // the last one is shown
	private int request; // only the answer to the latest one counts

	FreeBooks(MainActivity main, Store store) {
		super(main);
		this.main = main;
		this.store = store;
		setBackgroundColor(Color.WHITE);
		List<Ui.Item> items = new ArrayList<>();
		items.add(new Ui.Item("책 이름이나 지은이로 찾기", "영어로 적어 주세요. 예: peter rabbit, sherlock holmes", 0, this::ask));
		for (final String[] s : SHELVES) {
			items.add(new Ui.Item(s[0], "", 0, () -> list(s[0], s[1])));
		}
		push(new Ui.Pages(main, "무료 책 (Project Gutenberg)", items, 0, "닫기", main::showShelf));
	}

	void close() {
		request++;
		worker.shutdownNow();
	}

	private void push(View v) {
		screens.add(v);
		show();
	}

	private void show() {
		removeAllViews();
		addView(screens.get(screens.size() - 1));
		Eink.clean(this);
	}

	/** Goes one screen back. Returns false on the first one. */
	boolean back() {
		request++;
		if (screens.size() < 2) {
			return false;
		}
		screens.remove(screens.size() - 1);
		show();
		return true;
	}

	void turn(int by) {
		View v = screens.get(screens.size() - 1);
		if (v instanceof Ui.Pages) {
			((Ui.Pages) v).turn(by);
		}
	}

	private <T> void work(String message, final Job<T> job, final Result<T> result) {
		NetworkInfo net = ((ConnectivityManager) main.getSystemService(Context.CONNECTIVITY_SERVICE)).getActiveNetworkInfo();
		if (net == null || !net.isConnected()) {
			main.say("인터넷에 연결되어 있지 않습니다. 와이파이를 켜 주세요. 방금 화면을 켰다면 몇 초 뒤 다시 해 주세요.");
			return;
		}
		main.say(message);
		final int mine = ++request;
		worker.execute(() -> {
			try {
				final T value = job.run();
				main.runOnUiThread(() -> {
					if (mine == request) {
						result.ready(value);
					}
				});
			} catch (IOException | Epub.BadBook | RuntimeException e) {
				Log.w("BookEnglish", "free books", e);
				final String text = e instanceof Epub.BadBook ? e.getMessage() : e instanceof javax.net.ssl.SSLException
						? "안전하게 연결할 수 없습니다. 기기의 날짜와 시간이 맞는지 확인해 주세요." : "받아 오지 못했습니다. 잠시 뒤 다시 해 주세요.";
				main.runOnUiThread(() -> {
					if (mine == request) {
						main.say(text);
					}
				});
			}
		});
	}

	private void ask() {
		main.ask("무료 책 찾기", words -> {
			if (words.trim().isEmpty()) {
				return;
			}
			try {
				list("‘" + words.trim() + "’", "/ebooks/search.opds/?query=" + URLEncoder.encode(words.trim() + " l.en", "UTF-8"));
			} catch (UnsupportedEncodingException e) {
				throw new IllegalStateException(e);
			}
		});
	}

	private void list(final String title, final String address) {
		work("목록을 받는 중입니다…", () -> Catalog.listing(Net.text(main.getAssets(), SITE + address)), found -> {
			List<Ui.Item> items = new ArrayList<>();
			for (final Catalog.Entry e : found.entries) {
				items.add(new Ui.Item(e.title, e.author, 0, () -> open(e)));
			}
			if (!found.next.isEmpty()) {
				items.add(new Ui.Item("더 보기 ▶", "", 0, () -> list(title, found.next)));
			}
			if (items.isEmpty()) {
				main.say("찾은 책이 없습니다. 영어 이름으로 찾아 보세요.");
			} else {
				push(new Ui.Pages(main, title, items, 0, "뒤로", this::back));
			}
		});
	}

	private void open(final Catalog.Entry e) {
		work("책 정보를 받는 중입니다…", () -> Catalog.book(Net.text(main.getAssets(), SITE + e.href)), book -> {
			if (book == null) {
				main.say("이 책은 EPUB 파일이 없습니다.");
			} else {
				push(details(book));
			}
		});
	}

	static String ease(float score) {
		String[] names = { "매우 어려움", "어려움", "조금 어려움", "보통", "조금 쉬움", "쉬움", "매우 쉬움" };
		float[] from = { 30, 50, 60, 70, 80, 90 };
		int i = 0;
		while (i < from.length && score >= from[i]) {
			i++;
		}
		return names[i];
	}

	private View details(final Catalog.Book b) {
		LinearLayout all = Ui.box(main, true);
		all.setBackgroundColor(Color.WHITE);
		all.setPadding(Ui.dp(16), Ui.dp(10), Ui.dp(16), Ui.dp(10));
		all.setClickable(true);
		all.addView(Ui.row(main, Ui.line(main, "책 정보", 20), 1, Ui.button(main, "뒤로", this::back), 0));
		TextView title = Ui.text(main, b.title, 22);
		title.getPaint().setFakeBoldText(true);
		title.setMaxLines(4);
		title.setEllipsize(TextUtils.TruncateAt.END);
		title.setPadding(0, Ui.dp(16), 0, Ui.dp(4));
		all.addView(title);
		if (!b.author.isEmpty()) {
			all.addView(Ui.text(main, b.author, 16));
		}
		String facts = "";
		if (b.ease >= 0) {
			facts += "읽기 난이도: " + ease(b.ease) + " (" + String.format(Locale.ROOT, "%.0f", b.ease) + "점, 높을수록 쉬움)\n";
		}
		facts += "언어: " + (b.language.equals("English") ? "영어" : b.language) + "  ·  그림: " + (b.pictures ? "있을 수 있음" : "없음")
				+ (b.size > 0 ? "  ·  크기: " + (b.size < 1 << 20 ? b.size / 1024 + " KB" : String.format(Locale.ROOT, "%.1f MB", b.size / 1048576f)) : "");
		TextView about = Ui.text(main, facts, 15);
		about.setPadding(0, Ui.dp(12), 0, Ui.dp(12));
		all.addView(about);
		final LinearLayout buttons = Ui.box(main, true);
		buttons.addView(Ui.button(main, "서재에 넣기", () -> download(b, buttons)));
		all.addView(buttons);
		TextView summary = Ui.text(main, b.summary, 15);
		summary.setPadding(0, Ui.dp(16), 0, Ui.dp(12));
		summary.setEllipsize(TextUtils.TruncateAt.END);
		summary.setGravity(Gravity.TOP);
		all.addView(summary, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
		all.addView(Ui.text(main, b.rights.startsWith("Public domain") ? "미국에서 저작권이 끝난 책입니다. 다른 나라에서는 다를 수 있습니다." : "저작권: " + b.rights, 13));
		return all;
	}

	private void download(final Catalog.Book b, final LinearLayout buttons) {
		work("내려받는 중입니다…", () -> {
			File tmp = new File(main.getCacheDir(), "download.epub");
			try {
				Net.file(main.getAssets(), b.epub, tmp);
				return store.add(new FileInputStream(tmp), b.title + ".epub", false);
			} finally {
				tmp.delete();
			}
		}, id -> {
			main.say("서재에 넣었습니다.");
			buttons.removeAllViews();
			buttons.addView(Ui.button(main, "지금 읽기", () -> main.open(id)));
			Eink.clean(this);
		});
	}
}
