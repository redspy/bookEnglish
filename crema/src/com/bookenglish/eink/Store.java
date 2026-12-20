package com.bookenglish.eink;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.ColorMatrix;
import android.graphics.ColorMatrixColorFilter;
import android.graphics.Paint;
import android.graphics.Rect;
import android.text.TextUtils;
import android.util.Log;

import com.bookenglish.eink.core.Epub;
import com.bookenglish.eink.core.Words;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.math.BigInteger;
import java.net.URLEncoder;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Library, settings and reading records: one JSON file plus copied books. */
final class Store {
	private static final String UTF8 = "UTF-8";
	static final int COVER_WIDTH = 240;

	private final Context context;
	private final File root;
	private JSONObject settings = new JSONObject();
	private JSONObject books = new JSONObject(); // id -> record
	private JSONArray builtins = new JSONArray(); // names that were installed before, also when the reader deleted them
	private JSONObject dict;
	private final Map<String, String> online = Collections.synchronizedMap(new HashMap<>()); // text -> meaning
	private boolean dirty;

	Store(Context context) {
		this.context = context;
		root = context.getFilesDir();
		new File(root, "books").mkdirs();
		new File(root, "covers").mkdirs();
		load();
	}

	private void load() {
		File f = new File(root, "library.json");
		if (!f.exists()) {
			return;
		}
		try {
			JSONObject all = new JSONObject(new String(read(new FileInputStream(f)), UTF8));
			settings = all.getJSONObject("settings");
			builtins = all.getJSONArray("builtins");
			JSONObject found = all.getJSONObject("books");
			for (Iterator<?> i = found.keys(); i.hasNext();) {
				String id = (String) i.next();
				if (bookFile(id).exists()) {
					books.put(id, found.getJSONObject(id));
				}
			}
		} catch (IOException | JSONException e) {
			// keep the damaged file for recovery instead of silently overwriting it
			Log.w("BookEnglish", "library.json is damaged", e);
			f.renameTo(new File(root, "library.json.broken"));
		}
	}

	synchronized void save() {
		if (!dirty) {
			return;
		}
		File f = new File(root, "library.json"), tmp = new File(root, "library.json.tmp");
		try {
			byte[] b = new JSONObject().put("version", 1).put("settings", settings).put("books", books).put("builtins", builtins).toString().getBytes(UTF8);
			FileOutputStream out = new FileOutputStream(tmp);
			try {
				out.write(b);
				out.getFD().sync();
			} finally {
				out.close();
			}
			dirty = !tmp.renameTo(f);
		} catch (IOException | JSONException e) {
			Log.w("BookEnglish", "cannot save the library", e);
		}
	}

	// --- settings

	float number(String key, double fallback) {
		return (float) settings.optDouble(key, fallback);
	}

	boolean flag(String key, boolean fallback) {
		return settings.optBoolean(key, fallback);
	}

	String word(String key, String fallback) {
		return settings.optString(key, fallback);
	}

	void set(String key, Object value) {
		put(settings, key, value);
	}

	// --- books

	File bookFile(String id) {
		return new File(root, "books/" + id + ".epub");
	}

	File coverFile(String id) {
		return new File(root, "covers/" + id + ".png");
	}

	synchronized JSONObject book(String id) {
		return books.optJSONObject(id);
	}

	synchronized void put(JSONObject record, String key, Object value) {
		try {
			record.put(key, value);
			dirty = true;
		} catch (JSONException e) {
			throw new IllegalArgumentException(key, e);
		}
	}

	/** Ids in the chosen order: recent, title or author; favourites come first. */
	synchronized List<String> ids(final String order) {
		List<String> out = new ArrayList<>();
		for (Iterator<?> i = books.keys(); i.hasNext();) {
			out.add((String) i.next());
		}
		Collections.sort(out, (a, b) -> {
			JSONObject x = book(a), y = book(b);
			if (x.optBoolean("favorite") != y.optBoolean("favorite")) {
				return x.optBoolean("favorite") ? -1 : 1;
			}
			if (order.equals("recent")) {
				int c = Double.compare(y.optDouble("opened", 0), x.optDouble("opened", 0));
				return c != 0 ? c : Double.compare(x.optDouble("added", 0), y.optDouble("added", 0));
			}
			int c = x.optString(order).compareToIgnoreCase(y.optString(order));
			return c != 0 ? c : x.optString("title").compareToIgnoreCase(y.optString("title"));
		});
		return out;
	}

	synchronized void remove(String id) {
		books.remove(id);
		dirty = true;
		bookFile(id).delete();
		coverFile(id).delete();
		save();
	}

	/** Copies an EPUB into the library. Returns its id; the message of a failure is meant for the reader. */
	synchronized String add(InputStream in, String name, boolean builtin) throws Epub.BadBook, IOException {
		File tmp = new File(root, "books/new.tmp");
		MessageDigest md;
		try {
			md = MessageDigest.getInstance("MD5");
		} catch (NoSuchAlgorithmException e) {
			throw new IllegalStateException(e);
		}
		FileOutputStream out = new FileOutputStream(tmp);
		try {
			byte[] part = new byte[65536];
			for (int n; (n = in.read(part)) > 0;) {
				md.update(part, 0, n);
				out.write(part, 0, n);
			}
		} finally {
			in.close();
			out.close();
		}
		String id = String.format(Locale.ROOT, "%032x", new BigInteger(1, md.digest()));
		if (book(id) != null) {
			tmp.delete();
			return id;
		}
		Epub book;
		try {
			book = new Epub(tmp);
		} catch (Epub.BadBook e) {
			tmp.delete();
			throw e;
		}
		try {
			saveCover(book, id);
			JSONObject r = new JSONObject();
			put(r, "title", book.title.equals("new") ? name.replaceAll("\\.[^.]*$", "") : book.title);
			put(r, "author", book.author);
			put(r, "description", book.description);
			put(r, "builtin", builtin);
			put(r, "added", (double) System.currentTimeMillis());
			put(r, "bookmarks", new JSONArray());
			put(r, "highlights", new JSONArray());
			if (!tmp.renameTo(bookFile(id))) {
				throw new IOException("책을 저장할 수 없습니다.");
			}
			synchronized (this) {
				put(books, id, r);
			}
		} finally {
			book.close();
		}
		save();
		return id;
	}

	private void saveCover(Epub book, String id) throws IOException {
		String path = book.coverPath();
		Bitmap big = path.isEmpty() ? null : decode(book.readBytes(path), COVER_WIDTH);
		if (big == null) {
			return;
		}
		int h = Math.max(1, Math.min(COVER_WIDTH * 2, big.getHeight() * COVER_WIDTH / big.getWidth()));
		Bitmap small = Bitmap.createBitmap(COVER_WIDTH, h, Bitmap.Config.ARGB_8888);
		small.eraseColor(0xFFFFFFFF);
		Paint grey = new Paint(Paint.FILTER_BITMAP_FLAG);
		ColorMatrix m = new ColorMatrix();
		m.setSaturation(0);
		grey.setColorFilter(new ColorMatrixColorFilter(m));
		new Canvas(small).drawBitmap(big, null, new Rect(0, 0, COVER_WIDTH, h), grey);
		FileOutputStream out = new FileOutputStream(coverFile(id));
		try {
			small.compress(Bitmap.CompressFormat.PNG, 100, out);
		} finally {
			out.close();
		}
		big.recycle();
		small.recycle();
	}

	/** Decodes a picture no larger than needed for `width`; null when the format is unknown. */
	static Bitmap decode(byte[] b, int width) {
		BitmapFactory.Options o = new BitmapFactory.Options();
		o.inJustDecodeBounds = true;
		BitmapFactory.decodeByteArray(b, 0, b.length, o);
		if (o.outWidth <= 0) {
			return null;
		}
		o.inSampleSize = 1;
		while (o.outWidth / (o.inSampleSize * 2) >= width || (long) o.outWidth * o.outHeight / o.inSampleSize / o.inSampleSize > 4000000) {
			o.inSampleSize *= 2;
		}
		o.inJustDecodeBounds = false;
		try {
			return BitmapFactory.decodeByteArray(b, 0, b.length, o);
		} catch (OutOfMemoryError e) {
			return null;
		}
	}

	/** Installs the built-in books that are new in this version. With `again` also those that were deleted. */
	void installBuiltins(boolean again) {
		try {
			for (String name : context.getAssets().list("books")) {
				if (!again && builtins.toString().contains("\"" + name + "\"")) {
					continue;
				}
				String id = add(context.getAssets().open("books/" + name), name, true);
				dirty = true;
				if (!builtins.toString().contains("\"" + name + "\"")) {
					builtins.put(name);
					String before = name.startsWith("lv1-") ? name.substring(4) : name.endsWith("-ko.epub") ? name.replace("b-", "-") : name;
					if (!before.equals(name) && builtins.toString().contains("\"" + before + "\"")) {
						replaceOldBuiltin(id, again);
					}
				}
				save();
			}
		} catch (IOException | Epub.BadBook e) {
			Log.w("BookEnglish", "built-in book", e);
		}
	}

	/**
	 * Up to 1.2.0 the books of level 1 had no level in their names, and 1.5.0 had harder Korean books. The new copy takes over the reading record of
	 * the old one, and is dropped when the reader had deleted the old one.
	 */
	private synchronized void replaceOldBuiltin(String id, boolean keep) {
		String title = book(id).optString("title");
		for (Iterator<?> i = books.keys(); i.hasNext();) {
			String old = (String) i.next();
			JSONObject r = book(old);
			String was = r.optString("title");
			if (!old.equals(id) && r.optBoolean("builtin") && (title.equals(was) || title.equals("LV.1 " + was))) {
				put(r, "title", title);
				put(books, id, r);
				remove(old);
				return;
			}
		}
		if (!keep) {
			remove(id);
		}
	}

	// --- dictionary

	/** Korean meaning of one or two words from the internet, or "" when there is none. */
	String online(String text) throws IOException, JSONException {
		String found = online.get(text);
		if (found == null) {
			found = Words.find(text, new Words.Source() {
				@Override
				public Map<String, String> pages(String language, List<String> titles) throws IOException {
					Map<String, String> out = new HashMap<>();
					try {
						JSONArray all = new JSONObject(Net.text(context.getAssets(), "https://" + language
								+ ".wiktionary.org/w/api.php?action=query&format=json&formatversion=2&prop=revisions&rvprop=content&rvslots=main&titles="
								+ URLEncoder.encode(TextUtils.join("|", titles), "UTF-8"))).getJSONObject("query").getJSONArray("pages");
						for (int i = 0; i < all.length(); i++) {
							JSONObject p = all.getJSONObject(i);
							if (p.has("revisions")) {
								out.put(p.getString("title"), p.getJSONArray("revisions").getJSONObject(0).getJSONObject("slots").getJSONObject("main").getString("content"));
							}
						}
					} catch (JSONException e) {
						throw new IOException(e);
					}
					return out;
				}

				@Override
				public String own(String word) {
					return meaning(word);
				}
			});
			online.put(text, found);
		}
		return found;
	}

	/** Korean meaning of an English word, or "" when it is not in the small built-in dictionary. */
	synchronized String meaning(String word) {
		if (dict == null) {
			try {
				dict = new JSONObject(new String(read(context.getAssets().open("dict.json")), UTF8));
			} catch (IOException | JSONException e) {
				dict = new JSONObject();
			}
		}
		String w = clean(word).toLowerCase(Locale.ROOT).replace('\'', '’');
		List<String> forms = new ArrayList<>();
		forms.add(w);
		if (w.endsWith("’s")) {
			forms.add(cut(w, 2, ""));
		}
		if (w.endsWith("ies")) {
			forms.add(cut(w, 3, "y"));
		}
		if (w.endsWith("s")) {
			forms.add(cut(w, 1, ""));
			forms.add(cut(w, 2, ""));
		}
		if (w.endsWith("ing")) {
			forms.add(cut(w, 3, ""));
			forms.add(cut(w, 3, "e"));
			forms.add(cut(w, 4, ""));
		}
		if (w.endsWith("ed")) {
			forms.add(cut(w, 2, ""));
			forms.add(cut(w, 1, ""));
			forms.add(cut(w, 3, ""));
		}
		for (String f : forms) {
			if (dict.has(f)) {
				return dict.optString(f);
			}
		}
		return "";
	}

	private static String cut(String w, int n, String end) {
		return w.substring(0, Math.max(0, w.length() - n)) + end;
	}

	static String clean(String word) {
		String edge = " .,!?;:\"'“”‘’()[]{}<>…—–-*\n";
		int a = 0, b = word.length();
		while (a < b && edge.indexOf(word.charAt(a)) >= 0) {
			a++;
		}
		while (b > a && edge.indexOf(word.charAt(b - 1)) >= 0) {
			b--;
		}
		return word.substring(a, b);
	}

	private static byte[] read(InputStream in) throws IOException {
		try {
			ByteArrayOutputStream out = new ByteArrayOutputStream();
			byte[] part = new byte[16384];
			for (int n; (n = in.read(part)) > 0;) {
				out.write(part, 0, n);
			}
			return out.toByteArray();
		} finally {
			in.close();
		}
	}
}
