package com.bookenglish.eink.core;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Small forgiving tokenizer for the XML and XHTML found in EPUB files. Same rules as scripts/markup.gd. */
public final class Markup {
	public static final int TEXT = 0, OPEN = 1, CLOSE = 2, EMPTY = 3;

	public static final class Token {
		public final int kind;
		public final String name;
		public final Map<String, String> attrs;
		public final String text;

		Token(int kind, String name, Map<String, String> attrs, String text) {
			this.kind = kind;
			this.name = name;
			this.attrs = attrs;
			this.text = text;
		}

		public boolean has(String key) {
			return attrs.containsKey(key);
		}

		public String attr(String key) {
			String v = attrs.get(key);
			return v == null ? "" : v;
		}

		/** Where an img or image element finds its picture. */
		String source() {
			return has("src") ? attr("src") : has("xlink:href") ? attr("xlink:href") : attr("href");
		}
	}

	private static final String[] NAMES = {
		"amp", "&", "lt", "<", "gt", ">", "quot", "\"", "apos", "'", "nbsp", "\u00a0", "shy", "", "ndash", "–", "mdash", "—",
		"lsquo", "‘", "rsquo", "’", "sbquo", "‚", "ldquo", "“", "rdquo", "”", "bdquo", "„", "hellip", "…", "bull", "•", "middot", "·",
		"copy", "©", "reg", "®", "trade", "™", "deg", "°", "times", "×", "divide", "÷", "frac12", "½", "frac14", "¼", "frac34", "¾",
		"laquo", "«", "raquo", "»", "lsaquo", "‹", "rsaquo", "›", "sect", "§", "para", "¶", "dagger", "†", "Dagger", "‡", "euro", "€",
		"pound", "£", "yen", "¥", "cent", "¢", "ensp", " ", "emsp", " ", "thinsp", " ", "zwnj", "", "zwj", "", "larr", "←", "rarr", "→",
		"agrave", "à", "aacute", "á", "acirc", "â", "atilde", "ã", "auml", "ä", "aring", "å", "aelig", "æ", "ccedil", "ç", "egrave", "è",
		"eacute", "é", "ecirc", "ê", "euml", "ë", "igrave", "ì", "iacute", "í", "icirc", "î", "iuml", "ï", "ntilde", "ñ", "ograve", "ò",
		"oacute", "ó", "ocirc", "ô", "otilde", "õ", "ouml", "ö", "oslash", "ø", "ugrave", "ù", "uacute", "ú", "ucirc", "û", "uuml", "ü",
		"szlig", "ß", "oelig", "œ", "Agrave", "À", "Aacute", "Á", "Auml", "Ä", "AElig", "Æ", "Ccedil", "Ç", "Egrave", "È", "Eacute", "É",
		"Ntilde", "Ñ", "Oacute", "Ó", "Ouml", "Ö", "Uuml", "Ü", "OElig", "Œ"
	};
	private static final Map<String, String> ENTITIES = new HashMap<>();
	private static final Map<String, String> NONE = Collections.emptyMap();
	private static final Pattern ATTR = Pattern.compile("([^\\s=/>\"']+)\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s\"'>]+))");

	static {
		for (int i = 0; i < NAMES.length; i += 2) {
			ENTITIES.put(NAMES[i], NAMES[i + 1]);
		}
	}

	private Markup() {
	}

	public static List<Token> tokenize(String src) {
		List<Token> out = new ArrayList<>();
		int i = 0, n = src.length();
		while (i < n) {
			int lt = src.indexOf('<', i);
			if (lt < 0) {
				lt = n;
			}
			if (lt > i) {
				out.add(new Token(TEXT, "", NONE, decode(src.substring(i, lt))));
			}
			if (lt >= n) {
				break;
			}
			if (src.startsWith("<!--", lt)) {
				int e = src.indexOf("-->", lt + 4);
				i = e < 0 ? n : e + 3;
				continue;
			}
			if (src.startsWith("<![CDATA[", lt)) {
				int e = src.indexOf("]]>", lt);
				if (e < 0) {
					e = n;
				}
				out.add(new Token(TEXT, "", NONE, src.substring(lt + 9, e)));
				i = e + 3;
				continue;
			}
			char next = lt + 1 < n ? src.charAt(lt + 1) : ' ';
			if (next == '!' || next == '?') {
				int e = src.indexOf('>', lt);
				if (next == '!' && e >= 0) { // a DOCTYPE may hold an internal subset
					int sub = src.indexOf('[', lt);
					if (sub >= 0 && sub < e) {
						int close = src.indexOf(']', sub);
						e = close >= 0 ? src.indexOf('>', close) : -1;
					}
				}
				i = e < 0 ? n : e + 1;
				continue;
			}
			int gt = tagEnd(src, lt + 1);
			if (gt < 0) {
				break;
			}
			String body = src.substring(lt + 1, gt);
			i = gt + 1;
			if (body.startsWith("/")) {
				out.add(new Token(CLOSE, local(body.substring(1).trim()), NONE, ""));
				continue;
			}
			boolean empty = body.endsWith("/");
			if (empty) {
				body = body.substring(0, body.length() - 1);
			}
			int cut = 0;
			while (cut < body.length() && body.charAt(cut) > 32) {
				cut++;
			}
			if (cut == 0) { // a stray "<" in the text
				out.add(new Token(TEXT, "", NONE, "<" + decode(body) + ">"));
				continue;
			}
			Map<String, String> attrs = NONE;
			if (cut < body.length()) {
				attrs = new HashMap<>();
				Matcher m = ATTR.matcher(body);
				m.region(cut, body.length());
				while (m.find()) {
					String v = m.group(2) != null ? m.group(2) : m.group(3) != null ? m.group(3) : m.group(4);
					attrs.put(m.group(1).toLowerCase(Locale.ROOT), decode(v));
				}
			}
			out.add(new Token(empty ? EMPTY : OPEN, local(body.substring(0, cut)), attrs, ""));
		}
		return out;
	}

	static String decode(String s) {
		int amp = s.indexOf('&');
		if (amp < 0) {
			return s;
		}
		StringBuilder out = new StringBuilder(s.length());
		int i = 0;
		while (amp >= 0) {
			out.append(s, i, amp);
			int semi = s.indexOf(';', amp);
			String found = semi > amp + 1 && semi - amp <= 10 ? entity(s.substring(amp + 1, semi)) : null;
			if (found != null) {
				out.append(found);
				i = semi + 1;
			} else {
				out.append('&');
				i = amp + 1;
			}
			amp = s.indexOf('&', i);
		}
		return out.append(s, i, s.length()).toString();
	}

	private static String entity(String name) {
		if (!name.startsWith("#")) {
			return ENTITIES.get(name);
		}
		try {
			boolean hex = name.startsWith("#x") || name.startsWith("#X");
			int code = hex ? Integer.parseInt(name.substring(2), 16) : Integer.parseInt(name.substring(1));
			if (code > 0 && code <= 0x10FFFF && !(code >= 0xD800 && code < 0xE000)) {
				return new String(Character.toChars(code));
			}
		} catch (NumberFormatException e) {
			return null;
		}
		return null;
	}

	private static String local(String name) {
		return name.substring(name.lastIndexOf(':') + 1).toLowerCase(Locale.ROOT);
	}

	/** ">" is legal inside quoted attribute values. */
	private static int tagEnd(String src, int from) {
		int first = src.indexOf('>', from);
		int quotes = 0, at = from;
		for (int gt = first; gt >= 0; gt = src.indexOf('>', gt + 1)) {
			for (; at < gt; at++) {
				if (src.charAt(at) == '"') {
					quotes++;
				}
			}
			if (quotes % 2 == 0 || gt - from > 4000) {
				return gt;
			}
		}
		return first;
	}
}
