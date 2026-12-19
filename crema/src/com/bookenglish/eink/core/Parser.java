package com.bookenglish.eink.core;

import com.bookenglish.eink.core.Chapter.Block;
import com.bookenglish.eink.core.Chapter.Run;
import com.bookenglish.eink.core.Chapter.Style;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** Turns an XHTML file into a flat list of styled blocks. Same rules as scripts/chapter_parser.gd. */
final class Parser {
	private static final Set<String> VOID = set("br img image hr meta link input col wbr area base source param embed track");
	private static final Set<String> SKIP = set("head script style title rt rp template audio video iframe object math");
	private static final Set<String> BLOCKS = set("p div section article aside header footer main nav figure figcaption h1 h2 h3 h4 h5 h6 blockquote ul ol li "
			+ "dl dt dd pre table thead tbody tfoot tr body html center address caption hgroup");
	private static final Set<String> BREAKS = set("always page left right recto verso");
	private static final float[] HEADING_SCALE = { 1f, 1.6f, 1.4f, 1.25f, 1.12f, 1.05f, 1f };

	/** Inherited state of an open element. */
	private static final class Frame {
		String tag = "", align = "", list = "";
		Style style = new Style();
		boolean block, pre, hidden, upper;
		float indent = -1, left, right, top, bottom;
		int heading, count;
	}

	private final Chapter ch = new Chapter();
	private final Epub book;
	private final List<Css> rules = new ArrayList<>();
	private final List<Frame> stack = new ArrayList<>();
	private final List<Css.Element> path = new ArrayList<>();
	private final StringBuilder text = new StringBuilder();
	private Block cur;
	private int curLength;
	private boolean space = true; // the current block ends in white space
	private boolean pageBreak;
	private float top;
	private String marker = "";

	private Parser(Epub book) {
		this.book = book;
	}

	static Chapter parse(Epub book, String path) {
		return new Parser(book).run(path);
	}

	private static Set<String> set(String words) {
		return new HashSet<>(Arrays.asList(words.split(" ")));
	}

	private Chapter run(String file) {
		ch.path = file;
		stack.add(new Frame());
		path.add(new Css.Element("", Collections.<String>emptyList(), ""));
		int skip = 0;
		String skipTag = "";
		boolean inStyle = false;
		for (Markup.Token t : Markup.tokenize(book.readText(file))) {
			String tag = t.name;
			if (inStyle) {
				if (t.kind == Markup.TEXT) {
					rules.add(new Css(t.text));
				}
				inStyle = false;
			}
			if (tag.equals("link") && t.kind != Markup.CLOSE && t.attr("rel").toLowerCase(Locale.ROOT).contains("stylesheet")) {
				String css = Epub.resolve(file, t.attr("href"));
				if (book.has(css)) {
					rules.add(book.css(css));
				}
			}
			if (tag.equals("style") && t.kind == Markup.OPEN) {
				inStyle = true;
			}
			if (skip > 0) {
				if (tag.equals(skipTag)) {
					skip += t.kind == Markup.OPEN ? 1 : t.kind == Markup.CLOSE ? -1 : 0;
				}
				continue;
			}
			if (t.kind == Markup.OPEN && SKIP.contains(tag)) {
				skip = 1;
				skipTag = tag;
			} else if (t.kind == Markup.TEXT) {
				text(t.text);
			} else if (t.kind == Markup.CLOSE) {
				close(tag);
			} else if (VOID.contains(tag)) {
				single(tag, t);
			} else {
				open(tag, t);
				if (t.kind == Markup.EMPTY) {
					close(tag);
				}
			}
		}
		finish();
		markFirst();
		if (text.length() > 0) {
			text.setLength(text.length() - 1); // the separator after the last block
		}
		ch.text = text.toString();
		return ch;
	}

	private void open(String tag, Markup.Token t) {
		Frame parent = stack.get(stack.size() - 1);
		Frame f = new Frame();
		f.tag = tag;
		f.align = parent.align;
		f.indent = parent.indent;
		f.left = parent.left;
		f.right = parent.right;
		f.pre = parent.pre;
		f.hidden = parent.hidden;
		f.upper = parent.upper;
		f.heading = parent.heading;
		f.style = parent.style.copy();
		f.block = BLOCKS.contains(tag);
		defaults(f, t);
		List<String> classes = new ArrayList<>();
		for (String c : t.attr("class").toLowerCase(Locale.ROOT).split("\\s+")) {
			if (!c.isEmpty()) {
				classes.add(c);
			}
		}
		String id = t.has("id") ? t.attr("id") : tag.equals("a") ? t.attr("name") : "";
		path.add(new Css.Element(tag, classes, id.toLowerCase(Locale.ROOT)));
		List<Css.Found> found = new ArrayList<>();
		for (Css r : rules) {
			r.collect(path, found);
		}
		Collections.sort(found, (x, y) -> x.weight - y.weight);
		for (Css.Found d : found) {
			apply(f, parent, d.declarations);
		}
		if (t.has("style")) {
			apply(f, parent, Css.declarations(t.attr("style")));
		}
		if (t.has("align") && f.block) {
			f.align = t.attr("align").toLowerCase(Locale.ROOT);
		}
		if (t.has("hidden")) {
			f.hidden = true;
		}
		if (f.block) {
			finish();
			top = Math.max(top, f.top);
		} else if ((tag.equals("td") || tag.equals("th")) && cur != null) {
			append("  ", f);
		}
		if (!id.isEmpty() && !ch.anchors.containsKey(id)) {
			ch.anchors.put(id, text.length() + curLength);
		}
		stack.add(f);
		if (tag.equals("li")) {
			marker = "•";
			for (int k = stack.size() - 2; k >= 0; k--) {
				Frame list = stack.get(k);
				if (!list.list.isEmpty()) {
					if (list.list.equals("ol")) {
						marker = ++list.count + ".";
					}
					break;
				}
			}
		}
	}

	/** What an element looks like without a style sheet. */
	private static void defaults(Frame f, Markup.Token t) {
		Style s = f.style;
		switch (f.tag) {
			case "b":
			case "strong":
			case "th":
			case "dt":
				s.bold = true;
				break;
			case "i":
			case "em":
			case "cite":
			case "dfn":
			case "var":
			case "address":
				s.italic = true;
				break;
			case "u":
			case "ins":
				s.underline = true;
				break;
			case "s":
			case "del":
			case "strike":
				s.strike = true;
				break;
			case "small":
				s.scale *= 0.85f;
				break;
			case "big":
				s.scale *= 1.2f;
				break;
			case "sup":
				s.scale *= 0.7f;
				s.shift = 0.4f;
				break;
			case "sub":
				s.scale *= 0.7f;
				s.shift = -0.15f;
				break;
			case "center":
				f.align = "center";
				break;
			case "a":
				s.link = t.attr("href");
				break;
			case "blockquote":
			case "dd":
				f.left += 1.5f;
				f.right += f.tag.equals("blockquote") ? 1.5f : 0f;
				f.top = f.bottom = 0.4f;
				break;
			case "pre":
				f.pre = true;
				f.align = "left";
				f.indent = 0;
				break;
			case "ul":
			case "ol":
				f.left += 1.4f;
				f.list = f.tag;
				f.indent = 0;
				f.count = t.has("start") ? (int) number(t.attr("start")) - 1 : 0;
				break;
			case "figcaption":
			case "caption":
				f.align = "center";
				s.scale *= 0.88f;
				break;
			case "h1":
			case "h2":
			case "h3":
			case "h4":
			case "h5":
			case "h6":
				f.heading = f.tag.charAt(1) - '0';
				s.bold = true;
				s.scale = HEADING_SCALE[f.heading];
				f.align = f.heading > 2 ? "left" : "center";
				f.top = 0.8f;
				f.bottom = 0.6f;
				break;
			default:
		}
	}

	private void close(String tag) {
		int at = stack.size() - 1;
		while (at > 0 && !stack.get(at).tag.equals(tag)) {
			at--;
		}
		if (at <= 0) {
			return;
		}
		while (stack.size() > at) {
			Frame f = stack.remove(stack.size() - 1);
			path.remove(path.size() - 1);
			if (f.block) {
				finish();
				top = Math.max(top, f.bottom);
				if (f.tag.equals("li")) {
					marker = "";
				}
			}
		}
	}

	private void single(String tag, Markup.Token t) {
		Frame f = stack.get(stack.size() - 1);
		if (f.hidden) {
			return;
		}
		switch (tag) {
			case "br": // a line break simply starts a new block without paragraph spacing or indent
				if (cur != null) {
					finish();
					top = -1;
				} else {
					top = Math.max(top, 0) + 0.8f;
				}
				break;
			case "hr":
				finish();
				begin(f).rule = true;
				finish();
				break;
			case "img":
			case "image":
				String p = Epub.resolve(ch.path, t.source());
				if (!t.source().isEmpty() && book.has(p)) {
					finish();
					begin(f).image = p;
					finish();
				}
				break;
			default:
		}
	}

	private void text(String s) {
		Frame f = stack.get(stack.size() - 1);
		if (f.hidden || s.isEmpty()) {
			return;
		}
		if (f.pre) {
			String[] lines = s.replace("\r", "").replace("\t", "    ").split("\n", -1);
			for (int i = 0; i < lines.length; i++) {
				boolean blank = lines[i].trim().isEmpty();
				if (i > 0) {
					finish();
					top = blank ? Math.max(top, 0) + 0.8f : -1;
				}
				if (!blank) {
					append(lines[i].replace(' ', '\u00a0'), f);
				}
			}
			return;
		}
		// collapse white space, but keep non-breaking spaces
		StringBuilder out = new StringBuilder(s.length());
		boolean gap = false;
		for (int i = 0; i < s.length(); i++) {
			char c = s.charAt(i);
			if (c == ' ' || c == '\n' || c == '\t' || c == '\r') {
				gap = true;
				continue;
			}
			if (gap && (out.length() > 0 || (cur != null && !space))) {
				out.append(' ');
			}
			gap = false;
			out.append(c);
		}
		if (out.length() == 0) {
			if (cur != null && !space) {
				append(" ", f);
				space = true;
			}
			return;
		}
		if (gap) {
			out.append(' ');
		}
		append(f.upper ? out.toString().toUpperCase(Locale.ROOT) : out.toString(), f);
		space = gap;
	}

	/**
	 * Many books leave the first paragraph below a title without an indent. In a chapter whose other
	 * paragraphs are indented the reader expects one there as well.
	 */
	private void markFirst() {
		boolean indented = false;
		for (Block b : ch.blocks) {
			indented |= b.indent != 0 && b.top >= 0 && isProse(b);
		}
		for (int i = 1; indented && i < ch.blocks.size(); i++) {
			ch.blocks.get(i).first = isProse(ch.blocks.get(i)) && isTitle(ch.blocks.get(i - 1));
		}
	}

	private static boolean isProse(Block b) {
		return b.image.isEmpty() && !b.rule && !b.pre && b.marker.isEmpty() && !b.align.equals("center") && !b.align.equals("right") && !isTitle(b);
	}

	/** A heading, or a short line that is set entirely in bold or large letters. */
	private static boolean isTitle(Block b) {
		if (b.heading > 0) {
			return true;
		}
		if (!b.image.isEmpty() || b.rule || b.pre || !b.marker.isEmpty()) {
			return false;
		}
		int length = 0;
		for (Run r : b.runs) {
			length += r.text.length();
			if (!r.text.trim().isEmpty() && !r.style.bold && r.style.scale < 1.15f) {
				return false;
			}
		}
		return length > 0 && length <= 80;
	}

	private void append(String s, Frame f) {
		if (cur == null) {
			begin(f);
		}
		cur.runs.add(new Run(s, f.style));
		curLength += s.length();
		space = false;
	}

	private Block begin(Frame f) {
		cur = new Block();
		cur.start = text.length();
		cur.align = f.align;
		cur.indent = f.indent;
		cur.pre = f.pre;
		cur.left = f.left;
		cur.right = f.right;
		cur.heading = f.heading;
		cur.top = top;
		cur.pageBreak = pageBreak;
		cur.marker = marker;
		marker = "";
		top = 0;
		pageBreak = false;
		curLength = 0;
		space = true;
		return cur;
	}

	private void finish() {
		if (cur == null) {
			return;
		}
		Block b = cur;
		cur = null;
		space = true;
		curLength = 0;
		if (b.image.isEmpty() && !b.rule) {
			Run last = b.runs.get(b.runs.size() - 1); // drop its trailing space
			int n = last.text.length();
			while (n > 0 && last.text.charAt(n - 1) == ' ') {
				n--;
			}
			last.text = last.text.substring(0, n);
			if (n == 0) {
				b.runs.remove(b.runs.size() - 1);
			}
			if (b.runs.isEmpty()) {
				top = Math.max(top, b.top);
				pageBreak |= b.pageBreak;
				return;
			}
			for (Run r : b.runs) {
				text.append(r.text);
			}
		} else {
			text.append(Chapter.OBJECT);
		}
		text.append('\n');
		ch.blocks.add(b);
	}

	private void apply(Frame f, Frame parent, Map<String, String> d) {
		for (Map.Entry<String, String> e : d.entrySet()) {
			String v = e.getValue();
			switch (e.getKey()) {
				case "text-align":
					if (v.equals("left") || v.equals("right") || v.equals("center") || v.equals("justify")) {
						f.align = v;
					} else if (v.equals("start")) {
						f.align = "left";
					}
					break;
				case "text-indent":
					f.indent = Math.max(0, em(v));
					break;
				case "font-weight":
					f.style.bold = v.startsWith("bold") || (v.matches("\\d+") && number(v) >= 600);
					break;
				case "font-style":
					f.style.italic = v.equals("italic") || v.equals("oblique");
					break;
				case "font-size":
					f.style.scale = clamp(fontScale(v, parent.style.scale), 0.6f, 2.4f);
					break;
				case "text-decoration":
					f.style.underline = v.contains("underline");
					f.style.strike = v.contains("line-through");
					break;
				case "text-transform":
					f.upper = v.equals("uppercase");
					break;
				case "vertical-align":
					if (v.equals("super")) {
						f.style.shift = 0.4f;
					} else if (v.equals("sub")) {
						f.style.shift = -0.15f;
					}
					break;
				case "white-space":
					f.pre = v.startsWith("pre") && !v.equals("pre-line");
					break;
				case "display":
					if (v.equals("none")) {
						f.hidden = true;
					} else if (v.equals("block")) {
						f.block = true;
					}
					break;
				case "page-break-before":
				case "break-before":
					if (BREAKS.contains(v)) {
						finish();
						pageBreak = true;
					}
					break;
				case "margin":
					String[] m = v.split("\\s+");
					if (!v.isEmpty() && f.block) {
						f.top = clamp(em(m[0]), 0, 3);
						f.bottom = clamp(em(m[m.length > 2 ? 2 : 0]), 0, 3);
						String side = m[m.length > 1 ? 1 : 0];
						sides(f, parent, m.length > 3 ? m[3] : side, side);
					}
					break;
				case "margin-top":
					f.top = clamp(em(v), 0, 3);
					break;
				case "margin-bottom":
					f.bottom = clamp(em(v), 0, 3);
					break;
				case "margin-left":
					sides(f, parent, v, "");
					break;
				case "margin-right":
					sides(f, parent, "", v);
					break;
				default:
			}
		}
	}

	/** Side margins of the whole page are left to the reader's own margin setting. */
	private static void sides(Frame f, Frame parent, String left, String right) {
		if (f.tag.equals("html") || f.tag.equals("body")) {
			return;
		}
		if (!left.isEmpty()) {
			// list bullets need their room even when the style sheet removes the margin
			f.left = parent.left + (f.list.isEmpty() ? 0 : 1.4f) + clamp(em(left), 0, 4);
		}
		if (!right.isEmpty()) {
			f.right = parent.right + clamp(em(right), 0, 4);
		}
	}

	private static float em(String v) {
		return v.endsWith("em") ? number(v) : v.endsWith("px") ? number(v) / 16 : v.endsWith("pt") ? number(v) / 12 : v.endsWith("%") ? number(v) * 0.22f : 0;
	}

	private static float fontScale(String v, float inherited) {
		switch (v) {
			case "xx-small":
				return 0.6f;
			case "x-small":
				return 0.7f;
			case "small":
				return 0.85f;
			case "medium":
				return 1f;
			case "large":
				return 1.2f;
			case "x-large":
				return 1.5f;
			case "xx-large":
				return 1.9f;
			case "smaller":
				return inherited * 0.85f;
			case "larger":
				return inherited * 1.2f;
			default:
		}
		return v.endsWith("rem") ? number(v) : v.endsWith("em") ? inherited * number(v) : v.endsWith("%") ? inherited * number(v) / 100
				: v.endsWith("px") ? number(v) / 16 : v.endsWith("pt") ? number(v) / 12 : inherited;
	}

	private static float number(String v) {
		int n = 0;
		while (n < v.length() && "+-.0123456789".indexOf(v.charAt(n)) >= 0) {
			n++;
		}
		try {
			return Float.parseFloat(v.substring(0, n));
		} catch (NumberFormatException e) {
			return 0;
		}
	}

	private static float clamp(float v, float lo, float hi) {
		return Math.max(lo, Math.min(hi, v));
	}
}
