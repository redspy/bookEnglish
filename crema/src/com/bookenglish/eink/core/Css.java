package com.bookenglish.eink.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** The subset of CSS a reflowing reader needs: element, class, id and descendant selectors. */
final class Css {
	private static final Set<String> KEEP = new HashSet<>(Arrays.asList("text-align", "text-indent", "font-weight", "font-style", "font-size",
			"text-decoration", "margin", "margin-left", "margin-right", "margin-top", "margin-bottom", "page-break-before", "break-before",
			"display", "vertical-align", "white-space", "text-transform"));

	/** An open element. */
	static final class Element {
		final String tag, id;
		final List<String> classes;

		Element(String tag, List<String> classes, String id) {
			this.tag = tag;
			this.classes = classes;
			this.id = id;
		}
	}

	/** Declarations that fit an element, with the weight that decides their order. */
	static final class Found {
		final int weight;
		final Map<String, String> declarations;

		Found(int weight, Map<String, String> declarations) {
			this.weight = weight;
			this.declarations = declarations;
		}
	}

	private static final class Part {
		String tag = "", id = "";
		final List<String> classes = new ArrayList<>();
	}

	private static final class Rule {
		final List<Part> parts = new ArrayList<>();
		Map<String, String> declarations;
		int order;
	}

	private final Map<String, List<Rule>> byKey = new HashMap<>(); // last simple selector -> rules

	Css(String src) {
		src = withoutComments(src);
		int i = 0, order = 0;
		while (true) {
			int open = src.indexOf('{', i);
			int close = open < 0 ? -1 : src.indexOf('}', open);
			if (close < 0) {
				break;
			}
			String sel = src.substring(i, open).trim();
			while (sel.startsWith("}")) { // the end of an @media block
				sel = sel.substring(1).trim();
			}
			if (sel.contains(";")) { // @import / @charset before the first rule
				sel = sel.substring(sel.lastIndexOf(';') + 1).trim();
			}
			if (sel.startsWith("@")) {
				if (sel.startsWith("@media") && !sel.contains("print")) {
					i = open + 1; // look inside
				} else if (sel.startsWith("@media") || sel.startsWith("@supports")) {
					i = blockEnd(src, open);
				} else {
					i = close + 1;
				}
				continue;
			}
			i = close + 1;
			Map<String, String> decl = declarations(src.substring(open + 1, close));
			if (decl.isEmpty()) {
				continue;
			}
			for (String one : sel.split(",")) {
				add(one.replace('>', ' ').trim().toLowerCase(Locale.ROOT), decl, order++);
			}
		}
	}

	static Map<String, String> declarations(String src) {
		Map<String, String> out = new LinkedHashMap<>();
		for (String d : src.split(";")) {
			int c = d.indexOf(':');
			if (c > 0) {
				String key = d.substring(0, c).trim().toLowerCase(Locale.ROOT);
				if (KEEP.contains(key)) {
					out.put(key, d.substring(c + 1).toLowerCase(Locale.ROOT).replace("!important", "").trim());
				}
			}
		}
		return out;
	}

	/** `path` is the chain of open elements; the last one is being styled. */
	void collect(List<Element> path, List<Found> into) {
		if (byKey.isEmpty()) {
			return;
		}
		Element last = path.get(path.size() - 1);
		match(last.tag, path, into, 0);
		for (String c : last.classes) {
			match("." + c, path, into, 1);
		}
		if (!last.id.isEmpty()) {
			match("#" + last.id, path, into, 2);
		}
	}

	private void match(String key, List<Element> path, List<Found> into, int weight) {
		List<Rule> rules = byKey.get(key);
		if (rules == null) {
			return;
		}
		for (Rule r : rules) {
			if (matches(r.parts, path)) {
				into.add(new Found(weight * 100000 + r.parts.size() * 10000 + r.order, r.declarations));
			}
		}
	}

	private static boolean matches(List<Part> parts, List<Element> path) {
		int c = parts.size() - 1, p = path.size() - 1;
		if (!fits(parts.get(c--), path.get(p--))) {
			return false;
		}
		for (; c >= 0; c--, p--) {
			while (p >= 0 && !fits(parts.get(c), path.get(p))) {
				p--;
			}
			if (p < 0) {
				return false;
			}
		}
		return true;
	}

	private static boolean fits(Part part, Element e) {
		return (part.tag.isEmpty() || part.tag.equals(e.tag)) && (part.id.isEmpty() || part.id.equals(e.id)) && e.classes.containsAll(part.classes);
	}

	private void add(String sel, Map<String, String> decl, int order) {
		if (sel.isEmpty() || sel.contains(":") || sel.contains("[") || sel.contains("+") || sel.contains("~")) {
			return;
		}
		Rule r = new Rule();
		r.declarations = decl;
		r.order = order;
		for (String one : sel.split("\\s+")) {
			Part part = new Part();
			int from = 0;
			char kind = ' ';
			for (int i = 0; i <= one.length(); i++) {
				char ch = i < one.length() ? one.charAt(i) : '.';
				if (ch != '.' && ch != '#') {
					continue;
				}
				String word = one.substring(from, i);
				if (!word.isEmpty() && !word.equals("*")) {
					if (kind == '.') {
						part.classes.add(word);
					} else if (kind == '#') {
						part.id = word;
					} else {
						part.tag = word;
					}
				}
				from = i + 1;
				kind = ch;
			}
			r.parts.add(part);
		}
		Part last = r.parts.get(r.parts.size() - 1);
		String key = !last.id.isEmpty() ? "#" + last.id : !last.classes.isEmpty() ? "." + last.classes.get(0) : last.tag;
		if (key.isEmpty()) {
			return;
		}
		List<Rule> list = byKey.get(key);
		if (list == null) {
			list = new ArrayList<>();
			byKey.put(key, list);
		}
		list.add(r);
	}

	private static String withoutComments(String src) {
		StringBuilder out = new StringBuilder(src.length());
		int i = 0;
		while (true) {
			int a = src.indexOf("/*", i);
			if (a < 0) {
				return out.append(src, i, src.length()).toString();
			}
			out.append(src, i, a);
			int b = src.indexOf("*/", a + 2);
			if (b < 0) {
				return out.toString();
			}
			i = b + 2;
		}
	}

	private static int blockEnd(String src, int open) {
		int depth = 0;
		for (int i = open; i < src.length(); i++) {
			if (src.charAt(i) == '{') {
				depth++;
			} else if (src.charAt(i) == '}' && --depth == 0) {
				return i + 1;
			}
		}
		return src.length();
	}
}
