package com.bookenglish.eink.core;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Short Korean meanings of one or two English words, from Wiktionary. scripts/word_finder.gd does the same. */
public final class Words {
	public interface Source {
		/** The sources of those pages that exist. */
		Map<String, String> pages(String language, List<String> titles) throws IOException;

		/** The meaning in the app's own dictionary, or "". */
		String own(String word);
	}

	private static final String[] PARTS = { "Noun", "명사", "Proper noun", "고유명사", "Verb", "동사", "Adjective", "형용사", "Adverb", "부사", "Preposition", "전치사",
			"Conjunction", "접속사", "Pronoun", "대명사", "Interjection", "감탄사", "Determiner", "한정사", "Article", "관사", "Numeral", "수사",
			"Contraction", "줄임말", "Phrase", "구", "Prepositional phrase", "구" };
	private static final String EDGE = " .,!?;:\"'“”‘’()[]{}<>…-*";
	private static final Pattern PLAIN = Pattern.compile("[A-Za-zÀ-ɏ][A-Za-zÀ-ɏ'.-]*");
	private static final Pattern KOREAN = Pattern.compile("\\{\\{tt?\\+?\\|ko\\|((?:\\[\\[[^\\]]*\\]\\]|[^|\\}])+)");
	private static final Pattern FORM = Pattern.compile("(?m)^#.*?\\{\\{([a-z -]*(?:past|participle|plural|comparative|superlative|singular|infl|inflection|form|spelling)[a-z -]*) of\\|(?:en\\||[a-z0-9]+=[^|\\}]*\\|)*([^|\\}=\\[#]+)(?=[|\\}#])");
	private static final Pattern SENSE = Pattern.compile("(?m)^#+ *([^#*: ].*)$");
	private static final String EXTRA = "\\{\\{[^\\}]*\\}\\}|<[^>]*>|〔[^〕]*〕|'{2,}|㉶|\\([^)]*\\)";
	private static final Pattern ROUND = Pattern.compile("\\([^)]*\\)");
	private static final Pattern HANGUL = Pattern.compile("[가-힣]");

	private final Map<String, String> en = new HashMap<>(), ko = new HashMap<>();
	private final Source source;

	private Words(Source source) {
		this.source = source;
	}

	/** The words of a selection, empty when there are more than two or something that is not English. */
	public static List<String> of(String text) {
		List<String> out = new ArrayList<>();
		for (String w : text.split("[\\s—–]+")) {
			int a = 0, b = w.length();
			while (a < b && EDGE.indexOf(w.charAt(a)) >= 0) {
				a++;
			}
			while (b > a && EDGE.indexOf(w.charAt(b - 1)) >= 0) {
				b--;
			}
			w = w.substring(a, b).replace('’', '\'');
			if (w.endsWith("'s")) {
				w = w.substring(0, w.length() - 2);
			}
			if (w.isEmpty()) {
				continue;
			}
			if (out.size() == 2 || w.length() > 40 || !PLAIN.matcher(w).matches()) {
				return Collections.emptyList();
			}
			out.add(w);
		}
		return out;
	}

	/** "" when nothing was found. */
	public static String find(String text, Source source) throws IOException {
		List<String> words = of(text);
		return words.isEmpty() ? "" : new Words(source).find(words);
	}

	private String find(List<String> words) throws IOException {
		String all = words.size() == 2 ? words.get(0) + " " + words.get(1) : words.get(0);
		List<String> ask = new ArrayList<>(spellings(all));
		if (words.size() == 2) {
			for (String w : words) {
				if (source.own(w).isEmpty()) {
					ask.addAll(spellings(w));
				}
			}
		}
		english(ask);
		List<String> bases = new ArrayList<>(), without = new ArrayList<>();
		for (String t : ask) {
			String[] b = baseOf(page(en, t));
			if (b != null && !en.containsKey(b[0])) {
				bases.add(b[0]);
			}
		}
		english(bases);
		for (String t : ask) {
			if (meaning(t).isEmpty()) {
				without.add(t);
				String[] b = baseOf(page(en, t));
				if (b != null) {
					without.add(b[0]);
				}
			}
		}
		if (!without.isEmpty()) {
			ko.putAll(source.pages("ko", without));
		}
		String out = best(all);
		if (!out.isEmpty() || words.size() == 1) {
			return out;
		}
		StringBuilder lines = new StringBuilder();
		for (String w : words) {
			String m = source.own(w);
			if (m.isEmpty()) {
				m = best(w);
			}
			if (!m.isEmpty()) {
				lines.append(lines.length() > 0 ? "\n" : "").append(w).append("  ").append(m);
			}
		}
		return lines.toString();
	}

	private void english(List<String> titles) throws IOException {
		if (!titles.isEmpty()) {
			List<String> all = new ArrayList<>(titles);
			for (String t : titles) {
				all.add(t + "/translations");
			}
			en.putAll(source.pages("en", all));
		}
	}

	private static List<String> spellings(String t) {
		List<String> out = new ArrayList<>();
		out.add(t.toLowerCase(Locale.ROOT));
		if (!out.contains(t)) {
			out.add(t);
		}
		return out;
	}

	private static String page(Map<String, String> pages, String title) {
		String s = pages.get(title);
		return s == null ? "" : s;
	}

	private String best(String t) {
		for (String s : spellings(t)) {
			String m = meaning(s);
			if (!m.isEmpty()) {
				return m;
			}
		}
		for (String s : spellings(t)) { // better than nothing
			String[] b = baseOf(page(en, s));
			String m = englishSense(page(en, b == null ? s : b[0]));
			if (!m.isEmpty()) {
				return m;
			}
		}
		return "";
	}

	private String meaning(String t) {
		String own = glosses(page(en, t + "/translations") + "\n" + page(en, t), "");
		if (own.isEmpty()) {
			own = koreanSenses(page(ko, t));
		}
		String[] b = baseOf(page(en, t));
		if (b == null || b[0].equals(t)) {
			return own;
		}
		String other = source.own(b[0]);
		if (other.isEmpty()) {
			other = glosses(page(en, b[0] + "/translations") + "\n" + page(en, b[0]), b[1]);
		}
		if (other.isEmpty()) {
			other = koreanSenses(page(ko, b[0]));
		}
		if (other.isEmpty()) {
			return own;
		}
		other = "(" + b[0] + ") " + other;
		return own.isEmpty() ? other : other + "\n" + own;
	}

	/** Only what belongs to one language of a page. */
	private static String section(String source, String name) {
		StringBuilder out = new StringBuilder();
		boolean inside = false;
		for (String line : source.split("\n")) {
			if (line.startsWith("==") && !line.startsWith("===")) {
				inside = line.replace("=", "").trim().equals(name);
			} else if (inside) {
				out.append(line).append('\n');
			}
		}
		return out.toString();
	}

	/** The word that this one is a form of and the part of speech to show first, or null. */
	private static String[] baseOf(String source) {
		Matcher m = FORM.matcher(section(source, "English"));
		if (!m.find()) {
			return null;
		}
		String kind = m.group(1);
		return new String[] { m.group(2).trim(), kind.contains("plural") ? "명사" : kind.contains("ative") && !kind.contains("alt") ? "형용사" : "동사" };
	}

	private static String plain(String s) {
		return s.replaceAll("\\[\\[(?:[^\\]|]*\\|)?([^\\]]*)\\]\\]", "$1");
	}

	private static String glosses(String source, String first) {
		Map<String, List<String>> found = new LinkedHashMap<>();
		Set<String> seen = new HashSet<>();
		String part = "";
		for (String line : section(source, "English").split("\n")) {
			if (line.startsWith("===")) {
				String name = line.replace("=", "").trim();
				for (int i = 0; i < PARTS.length; i += 2) {
					part = PARTS[i].equals(name) ? PARTS[i + 1] : part;
				}
				continue;
			}
			Matcher m = KOREAN.matcher(line);
			while (m.find()) {
				String s = plain(m.group(1));
				Matcher hanja = ROUND.matcher(s);
				String key = hanja.find() ? hanja.group() : "";
				s = ROUND.matcher(s).replaceAll("").replaceAll("(?<=\\S)-(?=[가-힣])", "").replace("...", "~").replace("^", "").trim();
				// the North Korean spelling of the same Chinese characters follows the usual one
				if (!HANGUL.matcher(s).find() || !seen.add(part + (key.isEmpty() ? s : key))) {
					continue;
				}
				List<String> list = found.get(part);
				if (list == null) {
					found.put(part, list = new ArrayList<>());
				}
				if (list.size() < 3 && !list.contains(s)) {
					list.add(s);
				}
			}
		}
		List<String> order = new ArrayList<>(found.keySet());
		if (order.remove(first)) {
			order.add(0, first);
		}
		StringBuilder out = new StringBuilder();
		for (String p : order.subList(0, Math.min(2, order.size()))) {
			out.append(out.length() > 0 ? " / " : "").append(p).append(p.isEmpty() ? "" : " ");
			for (int i = 0; i < found.get(p).size(); i++) {
				out.append(i > 0 ? ", " : "").append(found.get(p).get(i));
			}
		}
		return out.toString();
	}

	private static String englishSense(String source) {
		Matcher m = SENSE.matcher(section(source, "English"));
		while (m.find()) {
			String s = plain(m.group(1)).replaceAll("\\{\\{(?:l|m|link|mention|gloss|gl|ngd|non-gloss|w)\\|(?:en\\|)?([^|\\}]+)[^\\}]*\\}\\}", "$1").replaceAll(EXTRA, "").replace(" .", ".").trim();
			if (s.length() > 3) {
				return s.length() < 120 ? s : s.substring(0, s.lastIndexOf(' ', 120)) + "…";
			}
		}
		return "";
	}

	private static String koreanSenses(String source) {
		StringBuilder out = new StringBuilder();
		Matcher m = SENSE.matcher(section(source, "영어"));
		for (int n = 0; n < 2 && m.find();) {
			String s = plain(m.group(1)).replaceAll(EXTRA, "").trim().replaceAll("\\.$", "");
			if (HANGUL.matcher(s).find() && s.length() < 60) {
				out.append(n++ > 0 ? " / " : "").append(s);
			}
		}
		return out.toString();
	}
}
