package com.bookenglish.eink.core;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Understands the OPDS catalogue that Project Gutenberg offers to e-book readers. */
public final class Catalog {
	private static final Pattern SCORE = Pattern.compile("score:\\s*([0-9.]+)");

	/** One book of a list; `href` leads to its page. */
	public static final class Entry {
		public String title = "", author = "", href = "";
	}

	public static final class Listing {
		public final List<Entry> entries = new ArrayList<>();
		public String next = ""; // address of the following part, "" at the end
	}

	public static final class Book {
		public String title = "", author = "", summary = "", language = "", rights = "";
		public float ease = -1; // Flesch reading ease: 100 is very easy, 0 very hard
		public String epub = "";
		public long size;
		public boolean pictures;
	}

	private Catalog() {
	}

	private static String plain(String s) {
		return s.trim().replaceAll("\\s+", " ");
	}

	public static Listing listing(String xml) {
		Listing out = new Listing();
		Entry cur = null;
		String field = "";
		for (Markup.Token t : Markup.tokenize(xml)) {
			if (t.kind == Markup.CLOSE) {
				if (t.name.equals("entry") && cur != null) {
					if (cur.author.matches("\\d+ downloads?")) { // shown when there is no author
						cur.author = "";
					}
					if (!cur.href.isEmpty()) {
						out.entries.add(cur);
					}
					cur = null;
				}
				field = "";
			} else if (t.kind == Markup.TEXT) {
				if (cur != null && field.equals("title")) {
					cur.title = plain(cur.title + t.text);
				} else if (cur != null && field.equals("content")) {
					cur.author = plain(cur.author + t.text);
				}
			} else if (t.name.equals("entry")) {
				cur = new Entry();
			} else if (t.name.equals("link")) {
				if (cur == null && t.attr("rel").equals("next")) {
					out.next = t.attr("href");
				} else if (cur != null && t.attr("href").matches(".*/ebooks/\\d+\\.opds")) {
					cur.href = t.attr("href");
				}
			} else {
				field = t.name;
			}
		}
		return out;
	}

	/** Null when there is no EPUB. The same book is offered in several files; the one with pictures is preferred. */
	public static Book book(String xml) {
		Book b = new Book();
		int best = 0;
		StringBuilder text = new StringBuilder();
		String field = "";
		boolean entry = false;
		for (Markup.Token t : Markup.tokenize(xml)) {
			if (t.kind == Markup.TEXT) {
				text.append(t.text);
				continue;
			}
			String s = plain(text.toString());
			text.setLength(0);
			if (t.kind == Markup.CLOSE) {
				if (entry && t.name.equals("title") && b.title.isEmpty()) {
					b.title = s;
				} else if (entry && t.name.equals("rights")) {
					b.rights = s;
				} else if (t.name.equals("p") && s.startsWith("Author:") && b.author.isEmpty()) {
					b.author = plain(s.substring(7));
				} else if (t.name.equals("p") && s.startsWith("Summary:")) {
					b.summary = plain(s.substring(8).replace("(This is an automatically generated summary.)", ""));
				} else if (t.name.equals("p") && s.startsWith("Language:")) {
					b.language = plain(s.substring(9));
				} else if (t.name.equals("p") && s.startsWith("Reading Level:")) {
					Matcher m = SCORE.matcher(s);
					b.ease = m.find() ? number(m.group(1)) : -1;
				}
			} else if (t.name.equals("entry")) {
				entry = true;
			} else if (t.name.equals("link") && t.attr("type").equals("application/epub+zip") && t.attr("rel").endsWith("/acquisition")) {
				String href = t.attr("href");
				int rank = href.endsWith(".epub3.images") ? 3 : href.endsWith(".epub.images") ? 2 : 1;
				if (rank > best) {
					best = rank;
					b.epub = href;
					b.size = (long) Math.max(0, number(t.attr("length")));
					b.pictures = rank > 1;
				}
			}
		}
		return b.epub.isEmpty() ? null : b;
	}

	private static float number(String s) {
		try {
			return Float.parseFloat(s.replaceAll("\\.$", ""));
		} catch (NumberFormatException e) {
			return -1;
		}
	}
}
