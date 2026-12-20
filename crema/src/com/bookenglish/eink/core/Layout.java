package com.bookenglish.eink.core;

import com.bookenglish.eink.core.Chapter.Block;
import com.bookenglish.eink.core.Chapter.Run;
import com.bookenglish.eink.core.Chapter.Style;

import java.util.ArrayList;
import java.util.List;

/** Breaks a chapter into lines and pages. Same rules as scripts/chapter_layout.gd. */
public final class Layout {
	/** Measures text; fonts are 0 regular, 1 bold, 2 italic, 3 bold italic. */
	public interface Meter {
		float width(String s, int font, int px);

		float ascent(int px);

		float descent(int px);
	}

	/** Everything that influences line breaking. Lengths are in pixels. */
	public static final class Config {
		public Meter meter;
		public int size = 28;
		public float lineSpacing = 1.5f;
		public float paragraphSpacing = 0.6f; // em
		public boolean indent = true, justify = true;
		public float width = 600, height = 800;

		Config tall() {
			Config c = new Config();
			c.meter = meter;
			c.size = size;
			c.lineSpacing = lineSpacing;
			c.paragraphSpacing = paragraphSpacing;
			c.width = width;
			c.height = 1e9f;
			return c;
		}
	}

	public static final class Word {
		public float x, y, w; // y is the baseline
		public String text = "";
		public int font, size, start, end;
		public int wholeStart, wholeEnd; // text range of the full word, also when this is only a part of it
		public float lineTop, lineHeight;
		public Style style;
		float gap; // white space before the word
		boolean glued; // no line break allowed before the word
		boolean stretch; // the room before the word may grow to fill a line
		float shift;
	}

	public static final class Picture {
		public float x, y, w, h;
		public String path = "";
		public boolean rule;
	}

	public static final class Page {
		public final List<Word> words = new ArrayList<>();
		public final List<Picture> pictures = new ArrayList<>();
		public int start, end;
	}

	public final Chapter chapter;
	private final List<Page> pages = new ArrayList<>();
	private final Epub book;
	private final Config cfg;
	private volatile boolean done;
	private int next;
	private float y;
	private Page page = new Page();

	public Layout(Epub book, Chapter chapter, Config cfg) {
		this.book = book;
		this.chapter = chapter;
		this.cfg = cfg;
		pages.add(page);
	}

	/** Lays out one more block. Returns false when the chapter is finished. */
	public boolean step() {
		if (next < chapter.blocks.size()) {
			block(chapter.blocks.get(next++));
			return true;
		}
		page.end = chapter.text.length() + 1;
		done = true;
		return false;
	}

	public Layout run() {
		boolean more = true;
		while (more) {
			more = step();
		}
		return this;
	}

	public boolean done() {
		return done;
	}

	/** Number of pages that are complete; other threads may look at these. */
	public int ready() {
		synchronized (pages) {
			return done ? pages.size() : pages.size() - 1;
		}
	}

	public Page page(int i) {
		synchronized (pages) {
			return pages.get(i);
		}
	}

	public int pageOf(int offset) {
		synchronized (pages) {
			int lo = 0, hi = pages.size() - 1;
			while (lo < hi) {
				int mid = (lo + hi + 1) / 2;
				if (pages.get(mid).start <= offset) {
					lo = mid;
				} else {
					hi = mid - 1;
				}
			}
			return lo;
		}
	}

	private boolean empty() {
		return page.words.isEmpty() && page.pictures.isEmpty();
	}

	private void newPage(int start) {
		y = 0;
		if (empty()) {
			return;
		}
		page.end = start;
		page = new Page();
		page.start = start;
		synchronized (pages) {
			pages.add(page);
		}
	}

	private void block(Block b) {
		if (b.pageBreak) {
			newPage(b.start);
		}
		if (!empty() && b.top >= 0) { // negative: continuation after <br>
			y += Math.max(cfg.paragraphSpacing, b.top) * cfg.size;
		}
		if (b.rule) {
			rule(b);
		} else if (!b.image.isEmpty()) {
			image(b);
		} else {
			paragraph(b);
		}
	}

	private void rule(Block b) {
		float h = cfg.size * 1.5f;
		if (y + h > cfg.height) {
			newPage(b.start);
		}
		Picture p = new Picture();
		p.rule = true;
		p.x = cfg.width * 0.3f;
		p.y = y + h / 2;
		p.w = cfg.width * 0.4f;
		p.h = 2;
		page.pictures.add(p);
		y += h;
	}

	private void image(Block b) {
		int[] s = book.imageSize(b.image);
		if (s[0] <= 0 || s[1] <= 0) {
			return;
		}
		// Wide pictures leave room for text, portrait ones and single pictures may fill the page.
		boolean alone = chapter.blocks.size() == 1;
		float maxH = alone || s[1] > s[0] ? cfg.height : cfg.height * 0.58f;
		if (!alone && s[0] >= s[1]) {
			// picture-book pages: shrink the picture so that its text stays on the same page
			float text = textHeightAfter(next - 1);
			if (text > 0 && text < cfg.height * 0.68f) {
				maxH = Math.min(maxH, cfg.height - text - 1);
			}
		}
		float natural = s[0] > 160 ? 100 : s[0] / 80f; // small ornaments are not blown up
		float k = Math.min(Math.min(cfg.width / s[0], maxH / s[1]), natural);
		float w = s[0] * k, h = s[1] * k;
		if (y + h > cfg.height + 0.5f) {
			newPage(b.start);
		}
		Picture p = new Picture();
		p.path = b.image;
		p.x = (cfg.width - w) / 2;
		p.y = alone ? (cfg.height - h) / 2 : y;
		p.w = w;
		p.h = h;
		page.pictures.add(p);
		y += h;
	}

	/** Height of the text between a picture and the next page break, or 0 when it is not a short page. */
	private float textHeightAfter(int index) {
		Chapter part = new Chapter();
		for (int i = index + 1; i < chapter.blocks.size(); i++) {
			Block b = chapter.blocks.get(i);
			if (b.pageBreak) {
				break;
			}
			if (!b.image.isEmpty() || part.blocks.size() >= 8) {
				return 0;
			}
			part.blocks.add(b);
		}
		if (part.blocks.isEmpty()) {
			return 0;
		}
		return new Layout(book, part, cfg.tall()).run().y + Math.max(cfg.paragraphSpacing, part.blocks.get(0).top) * cfg.size;
	}

	private void paragraph(Block b) {
		List<Word> words = split(b);
		if (words.isEmpty()) {
			return;
		}
		float left = Math.min(b.left * cfg.size, cfg.width * 0.35f);
		float width = cfg.width - left - Math.min(b.right * cfg.size, cfg.width * 0.35f);
		String align = b.align;
		if (align.isEmpty() || align.equals("justify") || (align.equals("left") && b.heading == 0)) {
			align = cfg.justify && b.heading == 0 ? "justify" : "left";
		}
		float indent = 0;
		if (b.heading == 0 && b.marker.isEmpty() && (align.equals("left") || align.equals("justify")) && cfg.indent
				&& (b.first || (b.indent != 0 && b.top >= 0))) {
			indent = cfg.size * 1.4f;
		}
		if (b.heading > 0 && y + lineHeight(words.get(0).size) + lineHeight(cfg.size) * 2 > cfg.height) {
			newPage(b.start); // keep a heading together with the text below it
		}
		Word m = null;
		if (!b.marker.isEmpty()) {
			m = new Word();
			m.text = b.marker;
			m.size = cfg.size;
			m.style = new Style();
			m.w = cfg.meter.width(m.text, 0, m.size);
			m.x = Math.max(0, left - m.w - cfg.size * 0.4f);
			m.start = m.end = b.start;
		}
		breakLines(words, left, width, indent, align, m);
	}

	private void breakLines(List<Word> words, float left, float width, float indent, String align, Word marker) {
		int first = 0;
		float offset = indent;
		while (first < words.size()) {
			float used = words.get(first).w;
			int k = first + 1, candidate = first, last;
			while (k < words.size()) {
				used += words.get(k).gap + words.get(k).w;
				if (used > width - offset + 0.01f) {
					break;
				}
				k++;
				if (k >= words.size() || !words.get(k).glued) {
					candidate = k - 1;
				}
			}
			if (k >= words.size()) {
				last = words.size() - 1;
			} else if (!words.get(k).glued) {
				last = k - 1;
			} else if (candidate > first || !words.get(first + 1).glued) {
				last = candidate;
			} else {
				last = Math.max(first, k - 1); // a glued group wider than the line
			}
			if (align.equals("justify") && last < words.size() - 1) {
				last = fillLine(words, first, last, width - offset);
			}
			line(words, first, last, left + offset, width - offset, align, last == words.size() - 1, marker);
			marker = null;
			first = last + 1;
			offset = 0;
		}
	}

	/**
	 * Korean may be broken between any two syllables. Words stay whole as long as the line looks even;
	 * if its gaps would become too wide, the start of the next word is moved up. Returns the new last word.
	 */
	private int fillLine(List<Word> words, int first, int last, float width) {
		float used = words.get(first).w;
		int gaps = 0;
		for (int i = first + 1; i <= last; i++) {
			used += words.get(i).gap + words.get(i).w;
			gaps += words.get(i).stretch ? 1 : 0;
		}
		if (width - used <= cfg.size * 0.35f * Math.max(1, gaps)) {
			return last;
		}
		int best = -1, length = 0;
		for (int j = last + 1; j < words.size(); j++) {
			Word w = words.get(j);
			if (j > last + 1 && !w.glued) {
				break;
			}
			used += w.gap;
			for (int n = w.text.length() - 1; n > 0; n--) {
				if (isHangul(w.text.charAt(n - 1)) && isHangul(w.text.charAt(n)) && used + cfg.meter.width(w.text.substring(0, n), w.font, w.size) <= width) {
					best = j;
					length = n;
					break;
				}
			}
			used += w.w;
			if (used > width) {
				break;
			}
		}
		if (best < 0) {
			return last;
		}
		Word head = words.get(best), tail = new Word();
		tail.wholeStart = head.wholeStart;
		tail.wholeEnd = head.wholeEnd;
		tail.text = head.text.substring(length);
		tail.font = head.font;
		tail.size = head.size;
		tail.style = head.style;
		tail.shift = head.shift;
		tail.start = head.start + length;
		tail.end = head.end;
		tail.w = cfg.meter.width(tail.text, tail.font, tail.size);
		tail.glued = true;
		head.text = head.text.substring(0, length);
		head.end = tail.start;
		head.w = cfg.meter.width(head.text, head.font, head.size);
		words.add(best + 1, tail);
		return best;
	}

	private void line(List<Word> words, int first, int last, float left, float width, String align, boolean isFinal, Word marker) {
		int px = 0, gaps = 0;
		float total = 0;
		for (int i = first; i <= last; i++) {
			Word w = words.get(i);
			px = Math.max(px, w.style.shift == 0 ? w.size : cfg.size);
			total += w.w;
			if (i > first) {
				total += w.gap;
				gaps += w.stretch ? 1 : 0;
			}
		}
		float lh = lineHeight(px);
		if (y + lh > cfg.height + 0.5f) {
			newPage(words.get(first).start);
		}
		float extra = 0, x = left;
		if (align.equals("center")) {
			x += (width - total) / 2;
		} else if (align.equals("right")) {
			x += width - total;
		} else if (align.equals("justify") && !isFinal && total > width * 0.6f && width - total <= gaps * px * 0.8f) {
			// a line with few words before a long one stays ragged instead of getting holes
			extra = (width - total) / Math.max(1, gaps);
		}
		float asc = cfg.meter.ascent(px);
		float base = y + (lh - asc - cfg.meter.descent(px)) / 2 + asc;
		if (marker != null) {
			marker.y = base;
			marker.lineTop = y;
			marker.lineHeight = lh;
			page.words.add(marker);
		}
		for (int i = first; i <= last; i++) {
			Word w = words.get(i);
			if (i > first) {
				x += w.gap + (w.stretch ? extra : 0);
			}
			w.x = x;
			w.y = base - w.shift;
			w.lineTop = y;
			w.lineHeight = lh;
			x += w.w;
			page.words.add(w);
		}
		y += lh;
	}

	private float lineHeight(int px) {
		return (cfg.meter.ascent(px) + cfg.meter.descent(px)) * cfg.lineSpacing * 0.8f;
	}

	private List<Word> split(Block b) {
		List<Word> out = new ArrayList<>();
		int at = b.start;
		float gap = 0;
		for (Run r : b.runs) {
			int px = Math.max(6, Math.round(cfg.size * r.style.scale));
			int font = r.style.font();
			float space = cfg.meter.width(" ", font, px);
			String s = r.text;
			for (int i = 0; i < s.length();) {
				if (s.charAt(i) == ' ') {
					gap = space;
					i++;
					continue;
				}
				int e = s.indexOf(' ', i);
				if (e < 0) {
					e = s.length();
				}
				for (String piece : pieces(s.substring(i, e), font, px)) {
					Word w = new Word();
					w.text = piece;
					w.font = font;
					w.size = px;
					w.style = r.style;
					w.shift = r.style.shift * cfg.size;
					w.start = w.wholeStart = at + i;
					w.end = w.wholeEnd = w.start + piece.length();
					w.w = cfg.meter.width(piece, font, px);
					w.gap = gap;
					w.stretch = gap > 0;
					if (gap == 0 && !out.isEmpty()) {
						String before = out.get(out.size() - 1).text;
						char a = before.charAt(before.length() - 1), z = piece.charAt(0);
						w.glued = !canBreak(a, z, before.length() > 1);
						w.stretch = !w.glued && (isCjk(a) || isCjk(z)); // but never after a hyphen
					}
					gap = 0;
					i += piece.length();
					out.add(w);
				}
			}
			at += s.length();
		}
		return out;
	}

	/** Splits a word where a line break is allowed inside it, or where it is too long for a line. */
	private List<String> pieces(String t, int font, int px) {
		List<String> out = new ArrayList<>(1);
		float limit = cfg.width * 0.6f;
		int from = 0;
		for (int i = 1; i <= t.length(); i++) {
			if (i < t.length() && !canBreak(t.charAt(i - 1), t.charAt(i), i - from > 1)) {
				continue;
			}
			String p = t.substring(from, i);
			from = i;
			float w = cfg.meter.width(p, font, px);
			while (p.length() > 1 && w > limit) {
				int n = Math.max(1, (int) (p.length() * limit / w));
				if (n < p.length() && Character.isHighSurrogate(p.charAt(n - 1))) {
					n++;
				}
				out.add(p.substring(0, n));
				p = p.substring(n);
				w = cfg.meter.width(p, font, px);
			}
			if (!p.isEmpty()) {
				out.add(p);
			}
		}
		return out;
	}

	/** `longer`: more letters stand before `a`, so that a hyphen is not a minus sign. */
	private static boolean canBreak(char a, char b, boolean longer) {
		if (a < 0x80 && b < 0x80 && a != '-') {
			return false;
		}
		if (a == '\u2014' || ((a == '-' || a == '\u2013') && longer)) {
			return isLetter(b);
		}
		if (isCjk(a) || isCjk(b)) {
			// no line may start with closing punctuation or end with an opening bracket
			return "、。，．！？：；）」』】〉》”’),.!?:;…ー々".indexOf(b) < 0 && "（「『【〈《“‘(".indexOf(a) < 0 && !Character.isLowSurrogate(b);
		}
		return false;
	}

	private static boolean isLetter(char c) {
		return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= 0xC0 && c < 0x2000);
	}

	private static boolean isHangul(char c) {
		return c >= 0xAC00 && c <= 0xD7A3;
	}

	private static boolean isCjk(char c) {
		return (c >= 0x3001 && c <= 0x30FF) || (c >= 0x3400 && c <= 0x9FFF) || (c >= 0xFF00 && c <= 0xFFEF) || (c >= 0xD840 && c < 0xD880);
	}
}
