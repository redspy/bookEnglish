package com.bookenglish.eink;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import com.bookenglish.eink.core.Epub;

import org.json.JSONObject;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** The only activity: shows the shelf or an open book. */
public final class MainActivity extends Activity {
	private static final int COLUMNS = 3, ROWS = 3;
	private static final String[] ORDERS = { "recent", "title", "author" };
	private static final String[] ORDER_NAMES = { "최근 읽은 순", "제목 순", "지은이 순" };

	interface Answer {
		void given(String text);
	}

	private Store store;
	private FrameLayout root;
	private Reader reader;
	private Ui.Pages list;
	private FreeBooks free;
	private int shelfPage, shelfPages;
	private Toast toast;
	private final ExecutorService worker = Executors.newSingleThreadExecutor();

	@Override
	protected void onCreate(Bundle state) {
		super.onCreate(state);
		Ui.density = getResources().getDisplayMetrics().density;
		store = new Store(this);
		root = new FrameLayout(this);
		root.setBackgroundColor(Color.WHITE);
		setContentView(root);
		showShelf();
		worker.execute(() -> {
			store.installBuiltins(false);
			runOnUiThread(() -> {
				if (reader == null && list == null && free == null) {
					showShelf();
				}
				openFrom(getIntent());
			});
		});
	}

	@Override
	protected void onNewIntent(Intent intent) {
		super.onNewIntent(intent);
		openFrom(intent);
	}

	@Override
	protected void onPause() {
		super.onPause();
		store.save();
		overridePendingTransition(0, 0);
	}

	@Override
	protected void onDestroy() {
		super.onDestroy();
		if (reader != null) {
			reader.close();
		}
		closeFree();
		worker.shutdown();
	}

	/** An EPUB file that was opened in another app. */
	private void openFrom(Intent intent) {
		final Uri uri = intent == null || !Intent.ACTION_VIEW.equals(intent.getAction()) ? null : intent.getData();
		if (uri == null) {
			return;
		}
		intent.setAction(Intent.ACTION_MAIN); // only once
		worker.execute(() -> {
			try {
				final String id = store.add(getContentResolver().openInputStream(uri), String.valueOf(uri.getLastPathSegment()), false);
				runOnUiThread(() -> open(id));
			} catch (IOException | Epub.BadBook | RuntimeException e) {
				failed(e);
			}
		});
	}

	private void failed(final Exception e) {
		Log.w("BookEnglish", "cannot add the book", e);
		runOnUiThread(() -> say(e instanceof Epub.BadBook ? e.getMessage() : "책을 가져올 수 없습니다."));
	}

	void say(String text) {
		if (toast != null) {
			toast.cancel();
		}
		toast = Toast.makeText(this, text, Toast.LENGTH_SHORT);
		toast.show();
	}

	// --- shelf

	void showShelf() {
		if (reader != null) {
			reader.close();
			reader = null;
			shelfPage = 0;
		}
		closeFree();
		list = null;
		getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
		final String order = store.word("order", "recent");
		List<String> ids = store.ids(order);
		shelfPages = Math.max(1, (ids.size() + COLUMNS * ROWS - 1) / (COLUMNS * ROWS));
		shelfPage = Math.min(shelfPage, shelfPages - 1);

		LinearLayout all = Ui.box(this, true);
		all.setPadding(Ui.dp(16), Ui.dp(10), Ui.dp(16), Ui.dp(10));
		TextView title = Ui.line(this, "서재", 24);
		title.getPaint().setFakeBoldText(true);
		all.addView(Ui.row(this, title, 1, Ui.button(this, "무료 책", this::showFree), 0, Ui.button(this, "책 가져오기", this::scan), 0, Ui.button(this, "메뉴", this::shelfMenu), 0));
		if (ids.isEmpty()) {
			TextView wait = Ui.text(this, "기본 책을 준비하고 있습니다…", 17);
			wait.setGravity(Gravity.CENTER);
			all.addView(wait, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, ROWS));
		}
		for (int r = 0; r < ROWS && !ids.isEmpty(); r++) {
			LinearLayout row = Ui.box(this, false);
			row.setGravity(Gravity.TOP);
			for (int c = 0; c < COLUMNS; c++) {
				int i = (shelfPage * ROWS + r) * COLUMNS + c;
				LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 1);
				p.leftMargin = c > 0 ? Ui.dp(14) : 0;
				row.addView(i < ids.size() ? card(ids.get(i)) : new View(this), p);
			}
			LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1);
			p.topMargin = Ui.dp(12);
			all.addView(row, p);
		}
		if (shelfPages > 1) {
			TextView where = Ui.line(this, (shelfPage + 1) + " / " + shelfPages, 15);
			where.setGravity(Gravity.CENTER);
			all.addView(Ui.row(this, Ui.button(this, "◀ 이전", () -> turnShelf(-1)), 0, where, 1, Ui.button(this, "다음 ▶", () -> turnShelf(1)), 0));
		}
		show(all);
	}

	private void closeFree() {
		if (free != null) {
			free.close();
			free = null;
		}
	}

	private void showFree() {
		closeFree();
		free = new FreeBooks(this, store);
		show(free);
	}

	private void show(View v) {
		root.removeAllViews();
		root.addView(v);
		Eink.clean(root);
	}

	private View card(final String id) {
		JSONObject b = store.book(id);
		LinearLayout card = Ui.box(this, true);
		card.setGravity(Gravity.CENTER_HORIZONTAL);
		File file = store.coverFile(id);
		View cover;
		if (file.exists()) {
			ImageView v = new ImageView(this);
			v.setImageBitmap(BitmapFactory.decodeFile(file.getPath()));
			v.setAdjustViewBounds(true);
			v.setScaleType(ImageView.ScaleType.FIT_CENTER);
			cover = v;
		} else {
			TextView v = Ui.text(this, b.optString("title"), 17);
			v.setGravity(Gravity.CENTER);
			v.setMinWidth(Ui.dp(120));
			cover = v;
		}
		cover.setBackground(Ui.frame(0));
		int edge = Ui.dp(1);
		cover.setPadding(edge, edge, edge, edge);
		card.addView(cover, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, 0, 1));
		TextView name = Ui.line(this, (b.optBoolean("favorite") ? "★ " : "") + b.optString("title"), 15);
		card.addView(name);
		card.addView(Ui.line(this, b.has("opened") ? Reader.percent(b.optDouble("percent", 0) / 100) + " 읽음" : "새 책", 13));
		card.setOnClickListener(v -> open(id));
		card.setOnLongClickListener(v -> {
			bookMenu(id);
			return true;
		});
		return card;
	}

	private void turnShelf(int by) {
		if (shelfPage + by >= 0 && shelfPage + by < shelfPages) {
			shelfPage += by;
			showShelf();
		}
	}

	void open(String id) {
		try {
			Reader next = new Reader(this, store, id);
			if (reader != null) {
				reader.close();
			}
			closeFree();
			list = null;
			reader = next;
			getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
			show(reader);
		} catch (Epub.BadBook e) {
			say(e.getMessage());
		}
	}

	private void menu(String title, String[] names, final Runnable... actions) {
		dialog(new AlertDialog.Builder(this, AlertDialog.THEME_HOLO_LIGHT).setTitle(title).setItems(names, (d, i) -> actions[i].run()).create());
	}

	private void dialog(AlertDialog d) {
		d.getWindow().setWindowAnimations(0);
		d.show();
	}

	private void shelfMenu() {
		final String order = store.word("order", "recent");
		final int now = Math.max(0, Arrays.asList(ORDERS).indexOf(order)), next = (now + 1) % ORDERS.length;
		menu("서재", new String[] { "정렬: " + ORDER_NAMES[now] + " → " + ORDER_NAMES[next], "지운 기본 책 되살리기", "앱 닫기" }, () -> {
			store.set("order", ORDERS[next]);
			showShelf();
		}, () -> worker.execute(() -> {
			store.installBuiltins(true);
			runOnUiThread(this::showShelf);
		}), this::finish);
	}

	private void bookMenu(final String id) {
		final JSONObject b = store.book(id);
		final boolean favorite = b.optBoolean("favorite");
		menu(b.optString("title"), new String[] { "읽기", "처음부터 읽기", favorite ? "즐겨찾기에서 빼기" : "즐겨찾기에 넣기", "책 정보", "서재에서 지우기" }, () -> open(id), () -> {
			store.put(b, "chapter", 0);
			store.put(b, "offset", 0);
			open(id);
		}, () -> {
			store.put(b, "favorite", !favorite);
			showShelf();
		}, () -> {
			String author = b.optString("author"), about = b.optString("description");
			long size = store.bookFile(id).length() / 1024;
			dialog(new AlertDialog.Builder(this, AlertDialog.THEME_HOLO_LIGHT).setTitle(b.optString("title"))
					.setMessage((author.isEmpty() ? "" : "지은이: " + author + "\n") + "크기: " + size + " KB" + (about.isEmpty() ? "" : "\n\n" + about)).setPositiveButton("닫기", null).create());
		}, () -> dialog(new AlertDialog.Builder(this, AlertDialog.THEME_HOLO_LIGHT).setTitle("서재에서 지울까요?")
				.setMessage(b.optString("title") + "\n\n책갈피와 하이라이트도 함께 지워집니다. 가져온 원래 파일은 그대로 남습니다.").setNegativeButton("취소", null).setPositiveButton("지우기", (d, i) -> {
					store.remove(id);
					showShelf();
				}).create()));
	}

	void ask(String title, final Answer answer) {
		final EditText field = new EditText(this);
		field.setSingleLine();
		field.setTextColor(Color.BLACK);
		AlertDialog d = new AlertDialog.Builder(this, AlertDialog.THEME_HOLO_LIGHT).setTitle(title).setView(field).setNegativeButton("취소", null)
				.setPositiveButton("찾기", (x, i) -> answer.given(field.getText().toString())).create();
		d.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE);
		d.setOnDismissListener(x -> ((InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(root.getWindowToken(), 0));
		dialog(d);
	}

	// --- import

	/** Looks for EPUB files in the storage of the device. */
	private void scan() {
		say("EPUB 파일을 찾는 중입니다…");
		worker.execute(() -> {
			final List<File> found = new ArrayList<>();
			find(Environment.getExternalStorageDirectory(), 0, found);
			File[] others = new File("/storage").listFiles(); // memory cards
			for (File f : others == null ? new File[0] : others) {
				if (!f.equals(Environment.getExternalStorageDirectory()) && !f.getName().startsWith("sdcard0") && !f.getName().equals("emulated")) {
					find(f, 0, found);
				}
			}
			Collections.sort(found, (a, b) -> a.getName().compareToIgnoreCase(b.getName()));
			runOnUiThread(() -> showFound(found));
		});
	}

	private static void find(File dir, int depth, List<File> into) {
		File[] files = dir.listFiles();
		for (File f : files == null ? new File[0] : files) {
			if (f.isDirectory()) {
				if (depth < 6 && !f.getName().startsWith(".") && !f.getName().equals("Android")) {
					find(f, depth + 1, into);
				}
			} else if (f.getName().toLowerCase(Locale.ROOT).endsWith(".epub")) {
				into.add(f);
			}
		}
	}

	private void showFound(final List<File> found) {
		if (reader != null || free != null) {
			return;
		}
		if (found.isEmpty()) {
			dialog(new AlertDialog.Builder(this, AlertDialog.THEME_HOLO_LIGHT).setTitle("EPUB 파일이 없습니다")
					.setMessage("크레마를 컴퓨터에 USB로 연결하고 EPUB 파일을 아무 폴더에나 복사한 뒤 다시 눌러 주세요.").setPositiveButton("닫기", null).create());
			return;
		}
		List<Ui.Item> items = new ArrayList<>();
		if (found.size() > 1) {
			items.add(new Ui.Item("모두 가져오기 (" + found.size() + "권)", "", 0, () -> bring(found)));
		}
		String top = Environment.getExternalStorageDirectory().getPath();
		for (final File f : found) {
			items.add(new Ui.Item(f.getName(), String.valueOf(f.getParent()).replace(top, "내장 메모리") + "  ·  " + f.length() / 1024 + " KB", 0, () -> bring(Collections.singletonList(f))));
		}
		list = new Ui.Pages(this, "가져올 책", items, 0, this::showShelf);
		show(list);
	}

	private void bring(final List<File> files) {
		say("가져오는 중입니다…");
		worker.execute(() -> {
			int before = store.ids("title").size(), bad = 0;
			String problem = "";
			for (File f : files) {
				try {
					InputStream in = new FileInputStream(f);
					store.add(in, f.getName(), false);
				} catch (IOException | Epub.BadBook | RuntimeException e) {
					Log.w("BookEnglish", f.getName(), e);
					bad++;
					problem = e instanceof Epub.BadBook ? e.getMessage() : "책을 가져올 수 없습니다.";
				}
			}
			int added = store.ids("title").size() - before;
			final String result = (added > 0 ? added + "권을 가져왔습니다. " : bad == 0 ? "이미 서재에 있는 책입니다." : "") + (bad > 0 ? (files.size() > 1 ? bad + "권 실패: " : "") + problem : "");
			runOnUiThread(() -> {
				say(result);
				if (reader == null && free == null) {
					showShelf();
				}
			});
		});
	}

	// --- keys

	@Override
	public boolean onKeyDown(int code, KeyEvent e) {
		if (reader != null) {
			return reader.key(code) || (code != KeyEvent.KEYCODE_BACK && super.onKeyDown(code, e)) || back();
		}
		if (code == KeyEvent.KEYCODE_PAGE_DOWN || code == KeyEvent.KEYCODE_PAGE_UP) {
			int by = (code == KeyEvent.KEYCODE_PAGE_DOWN) == store.flag("swap_keys", false) ? -1 : 1;
			if (free != null) {
				free.turn(by);
			} else if (list != null) {
				list.turn(by);
			} else {
				turnShelf(by);
			}
			return true;
		}
		if (code == KeyEvent.KEYCODE_BACK && free != null && free.back()) {
			return true;
		}
		return code == KeyEvent.KEYCODE_BACK && (list != null || free != null) ? back() : super.onKeyDown(code, e);
	}

	@Override
	public boolean onKeyUp(int code, KeyEvent e) {
		return (code == KeyEvent.KEYCODE_PAGE_DOWN || code == KeyEvent.KEYCODE_PAGE_UP || code == KeyEvent.KEYCODE_MENU) || super.onKeyUp(code, e);
	}

	private boolean back() {
		showShelf();
		return true;
	}
}
