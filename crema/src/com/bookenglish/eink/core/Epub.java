package com.bookenglish.eink.core;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/** Reads an EPUB 2/3 container: metadata, reading order, table of contents and files. */
public final class Epub {
	private static final List<String> FONT_OBFUSCATION = Arrays.asList("http://www.idpf.org/2008/embedding", "http://ns.adobe.com/pdf/enc#RC");
	private static final Charset UTF8 = Charset.forName("UTF-8");

	public static final class TocEntry {
		public final String title, path, frag;
		public final int level;

		TocEntry(String title, String path, String frag, int level) {
			this.title = title;
			this.path = path;
			this.frag = frag;
			this.level = level;
		}
	}

	/** The message is shown to the reader. */
	public static final class BadBook extends Exception {
		BadBook(String message) {
			super(message);
		}
	}

	public String title = "", author = "", language = "", description = "";
	public final List<String> spine = new ArrayList<>();
	public final List<Float> weights = new ArrayList<>(); // size of every spine file, used to estimate progress
	public final List<TocEntry> toc = new ArrayList<>();

	private final ZipFile zip;
	private final Map<String, ZipEntry> names = new HashMap<>();
	private final Map<String, Css> css = new HashMap<>();
	private final Map<String, int[]> sizes = new HashMap<>();
	private String cover = "";

	public Epub(File file) throws BadBook {
		try {
			zip = new ZipFile(file);
		} catch (IOException e) {
			throw new BadBook("EPUB 파일을 열 수 없습니다.");
		}
		try {
			read();
		} catch (BadBook e) {
			close();
			throw e;
		} catch (RuntimeException e) {
			close();
			throw new BadBook("올바른 EPUB 파일이 아닙니다.");
		}
		if (title.isEmpty()) {
			title = file.getName().replaceAll("\\.[^.]*$", "");
		}
	}

	private void read() throws BadBook {
		String opf = "", any = "";
		for (Enumeration<? extends ZipEntry> e = zip.entries(); e.hasMoreElements();) {
			ZipEntry z = e.nextElement();
			String name = z.getName().toLowerCase(Locale.ROOT);
			names.put(name, z);
			if (any.isEmpty() && name.endsWith(".opf")) {
				any = z.getName();
			}
		}
		if (has("META-INF/encryption.xml")) {
			for (Markup.Token t : Markup.tokenize(readText("META-INF/encryption.xml"))) {
				if (t.name.equals("encryptionmethod") && t.kind != Markup.CLOSE && !FONT_OBFUSCATION.contains(t.attr("algorithm"))) {
					throw new BadBook("DRM으로 보호된 책은 열 수 없습니다.");
				}
			}
		}
		for (Markup.Token t : Markup.tokenize(readText("META-INF/container.xml"))) {
			if (t.name.equals("rootfile") && opf.isEmpty()) {
				opf = t.attr("full-path");
			}
		}
		if (!has(opf)) {
			opf = any;
		}
		if (opf.isEmpty()) {
			throw new BadBook("올바른 EPUB 파일이 아닙니다.");
		}
		readPackage(opf);
		if (spine.isEmpty()) {
			throw new BadBook("책 내용을 찾을 수 없습니다.");
		}
	}

	public void close() {
		try {
			zip.close();
		} catch (IOException e) {
			// nothing was written, so nothing is lost
		}
	}

	public boolean has(String path) {
		return !path.isEmpty() && names.containsKey(path.toLowerCase(Locale.ROOT));
	}

	public byte[] readBytes(String path) {
		ZipEntry z = names.get(path.toLowerCase(Locale.ROOT));
		if (z == null) {
			return new byte[0];
		}
		try {
			InputStream in = zip.getInputStream(z);
			try {
				ByteArrayOutputStream out = new ByteArrayOutputStream((int) Math.max(1024, Math.min(z.getSize(), 8 << 20)));
				byte[] part = new byte[16384];
				for (int n; (n = in.read(part)) > 0;) {
					out.write(part, 0, n);
				}
				return out.toByteArray();
			} finally {
				in.close();
			}
		} catch (IOException | IllegalStateException e) { // a damaged entry, or the book was closed meanwhile
			return new byte[0];
		}
	}

	public String readText(String path) {
		byte[] b = readBytes(path);
		Charset set = UTF8;
		if (b.length >= 2 && ((b[0] == -1 && b[1] == -2) || (b[0] == -2 && b[1] == -1))) {
			set = Charset.forName("UTF-16");
		} else {
			String head = new String(b, 0, Math.min(120, b.length), Charset.forName("ISO-8859-1")).toLowerCase(Locale.ROOT);
			int at = head.indexOf("encoding=");
			if (at > 0 && head.contains("<?xml") && at + 10 < head.length()) {
				int end = head.indexOf(head.charAt(at + 9), at + 10);
				try {
					set = Charset.forName(head.substring(at + 10, Math.max(at + 10, end)));
				} catch (IllegalArgumentException e) {
					set = UTF8;
				}
			}
		}
		String s = new String(b, set);
		return s.startsWith("\uFEFF") ? s.substring(1) : s;
	}

	public static String resolve(String baseFile, String href) {
		int hash = href.indexOf('#');
		String p = unescape(hash < 0 ? href : href.substring(0, hash));
		if (p.isEmpty()) {
			return baseFile;
		}
		if (p.startsWith("/")) {
			return p.substring(1);
		}
		List<String> out = new ArrayList<>();
		for (String part : (baseFile.substring(0, baseFile.lastIndexOf('/') + 1) + p).split("/")) {
			if (part.equals("..")) {
				if (!out.isEmpty()) {
					out.remove(out.size() - 1);
				}
			} else if (!part.isEmpty() && !part.equals(".")) {
				out.add(part);
			}
		}
		StringBuilder s = new StringBuilder();
		for (String part : out) {
			s.append(s.length() > 0 ? "/" : "").append(part);
		}
		return s.toString();
	}

	/** "%20" to " "; unlike URLDecoder it leaves "+" alone and forgives a stray "%". */
	public static String unescape(String s) {
		if (s.indexOf('%') < 0) {
			return s;
		}
		byte[] in = s.getBytes(UTF8), out = new byte[in.length];
		int n = 0;
		for (int i = 0; i < in.length; i++) {
			int hi = i + 2 < in.length && in[i] == '%' ? Character.digit((char) in[i + 1], 16) : -1;
			int lo = hi >= 0 ? Character.digit((char) in[i + 2], 16) : -1;
			if (lo >= 0) {
				out[n++] = (byte) (hi * 16 + lo);
				i += 2;
			} else {
				out[n++] = in[i];
			}
		}
		return new String(out, 0, n, UTF8);
	}

	public int spineIndex(String path) {
		for (int i = 0; i < spine.size(); i++) {
			if (spine.get(i).equalsIgnoreCase(path)) {
				return i;
			}
		}
		return -1;
	}

	public Chapter chapter(int index) {
		return Parser.parse(this, spine.get(index));
	}

	synchronized Css css(String path) {
		Css c = css.get(path);
		if (c == null) {
			c = new Css(readText(path));
			css.put(path, c);
		}
		return c;
	}

	public String coverPath() {
		if (has(cover)) {
			return cover;
		}
		for (int i = 0; i < Math.min(3, spine.size()); i++) {
			for (Markup.Token t : Markup.tokenize(readText(spine.get(i)))) {
				if (t.name.equals("img") || t.name.equals("image")) {
					String p = resolve(spine.get(i), t.source());
					if (!t.source().isEmpty() && has(p)) {
						return p;
					}
				}
			}
		}
		return "";
	}

	/** Pixel width and height of a PNG, JPEG, GIF, BMP or WebP picture, {0, 0} for anything else. */
	public synchronized int[] imageSize(String path) {
		int[] s = sizes.get(path);
		if (s == null) {
			s = sizeOf(readBytes(path));
			sizes.put(path, s);
		}
		return s;
	}

	private static int[] sizeOf(byte[] raw) {
		if (raw.length < 30) {
			return new int[] { 0, 0 };
		}
		int[] b = new int[30];
		for (int i = 0; i < b.length; i++) {
			b[i] = raw[i] & 255;
		}
		if (b[0] == 0x89 && b[1] == 'P') {
			return new int[] { b[17] << 16 | b[18] << 8 | b[19], b[21] << 16 | b[22] << 8 | b[23] };
		}
		if (b[0] == 'G' && b[1] == 'I' && b[2] == 'F') {
			return new int[] { b[7] << 8 | b[6], b[9] << 8 | b[8] };
		}
		if (b[0] == 'B' && b[1] == 'M') {
			return new int[] { b[19] << 8 | b[18], b[23] << 8 | b[22] };
		}
		if (b[0] == 'R' && b[1] == 'I' && b[8] == 'W') {
			if (b[15] == ' ') {
				return new int[] { (b[27] << 8 | b[26]) & 0x3FFF, (b[29] << 8 | b[28]) & 0x3FFF };
			}
			if (b[15] == 'X') {
				return new int[] { 1 + (b[26] << 16 | b[25] << 8 | b[24]), 1 + (b[29] << 16 | b[28] << 8 | b[27]) };
			}
			int bits = b[21] | b[22] << 8 | b[23] << 16 | b[24] << 24;
			return new int[] { (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1 };
		}
		if (b[0] == 0xFF && b[1] == 0xD8) {
			for (int i = 2; i + 9 < raw.length;) {
				if (raw[i] != -1) {
					i++;
					continue;
				}
				int m = raw[i + 1] & 255;
				if (m >= 0xC0 && m <= 0xCF && m != 0xC4 && m != 0xC8 && m != 0xCC) {
					return new int[] { (raw[i + 7] & 255) << 8 | raw[i + 8] & 255, (raw[i + 5] & 255) << 8 | raw[i + 6] & 255 };
				}
				i += m == 0xFF ? 1 : m == 0x01 || (m >= 0xD0 && m <= 0xD9) ? 2 : 2 + ((raw[i + 2] & 255) << 8 | raw[i + 3] & 255);
			}
		}
		return new int[] { 0, 0 };
	}

	private void readPackage(String opf) {
		Map<String, String> items = new HashMap<>();
		Map<String, List<StringBuilder>> meta = new HashMap<>();
		for (String k : new String[] { "title", "creator", "language", "description" }) {
			meta.put(k, new ArrayList<StringBuilder>());
		}
		List<String> refs = new ArrayList<>();
		String nav = "", ncx = "", coverId = "", field = "";
		boolean inMeta = false;
		for (Markup.Token t : Markup.tokenize(readText(opf))) {
			String name = t.name;
			if (t.kind == Markup.TEXT) {
				if (inMeta && !field.isEmpty()) {
					List<StringBuilder> list = meta.get(field);
					list.get(list.size() - 1).append(t.text);
				}
			} else if (t.kind == Markup.CLOSE) {
				inMeta &= !name.equals("metadata");
				field = "";
			} else if (name.equals("metadata")) {
				inMeta = true;
			} else if (inMeta && meta.containsKey(name)) {
				if (t.kind == Markup.OPEN) {
					field = name;
					meta.get(name).add(new StringBuilder());
				}
			} else if (name.equals("meta") && t.attr("name").equals("cover")) {
				coverId = t.attr("content");
			} else if (name.equals("item")) {
				String p = resolve(opf, t.attr("href"));
				items.put(t.attr("id"), p);
				List<String> props = Arrays.asList(t.attr("properties").split(" "));
				if (props.contains("nav")) {
					nav = p;
				}
				if (props.contains("cover-image")) {
					cover = p;
				}
				if (t.attr("media-type").equals("application/x-dtbncx+xml")) {
					ncx = p;
				}
			} else if (name.equals("itemref")) {
				refs.add(t.attr("idref"));
			}
		}
		title = first(meta.get("title"));
		for (StringBuilder c : meta.get("creator")) {
			if (!c.toString().trim().isEmpty()) {
				author += (author.isEmpty() ? "" : ", ") + c.toString().trim();
			}
		}
		language = first(meta.get("language"));
		StringBuilder about = new StringBuilder();
		for (Markup.Token t : Markup.tokenize(first(meta.get("description")))) { // descriptions often contain HTML
			about.append(t.text);
		}
		description = about.toString().trim();
		if (cover.isEmpty() && items.containsKey(coverId)) {
			cover = items.get(coverId);
		}
		for (String r : refs) {
			String p = items.get(r);
			if (p != null && has(p)) {
				spine.add(p);
				weights.add(Math.max(1f, names.get(p.toLowerCase(Locale.ROOT)).getSize()));
			}
		}
		if (has(nav)) {
			readNav(nav);
		}
		if (toc.isEmpty() && has(ncx)) {
			readNcx(ncx);
		}
		if (toc.isEmpty()) {
			for (int i = 0; i < spine.size(); i++) {
				toc.add(new TocEntry((i + 1) + "장", spine.get(i), "", 0));
			}
		}
	}

	private static String first(List<StringBuilder> values) {
		return values.isEmpty() ? "" : values.get(0).toString().trim();
	}

	private void addToc(String base, String label, String href, int level) {
		String text = label.trim().replaceAll("\\s+", " ");
		if (!text.isEmpty() && !href.isEmpty()) {
			int hash = href.indexOf('#');
			toc.add(new TocEntry(text, resolve(base, href), hash < 0 ? "" : unescape(href.substring(hash + 1)), Math.max(0, level)));
		}
	}

	private void readNav(String path) {
		boolean inside = false;
		int depth = 0;
		String href = "";
		StringBuilder label = new StringBuilder();
		for (Markup.Token t : Markup.tokenize(readText(path))) {
			boolean open = t.kind == Markup.OPEN;
			if (t.kind == Markup.TEXT) {
				label.append(t.text);
			} else if (t.name.equals("nav")) {
				inside = open && (!t.has("epub:type") || t.attr("epub:type").equals("toc")) && toc.isEmpty();
			} else if (inside && t.name.equals("ol")) {
				depth += open ? 1 : -1;
			} else if (inside && t.name.equals("a")) {
				if (open) {
					href = t.attr("href");
					label.setLength(0);
				} else {
					addToc(path, label.toString(), href, depth - 1);
					href = "";
				}
			}
		}
	}

	private void readNcx(String path) {
		boolean inside = false, inText = false;
		int depth = 0;
		StringBuilder label = new StringBuilder();
		for (Markup.Token t : Markup.tokenize(readText(path))) {
			boolean open = t.kind == Markup.OPEN;
			switch (t.name) {
				case "navmap":
					inside = open;
					break;
				case "navpoint":
					depth += open ? 1 : t.kind == Markup.CLOSE ? -1 : 0;
					if (open) {
						label.setLength(0);
					}
					break;
				case "text":
					inText = open;
					break;
				case "content":
					if (inside && t.kind != Markup.CLOSE) {
						addToc(path, label.toString(), t.attr("src"), depth - 1);
					}
					break;
				case "":
					if (inside && inText) {
						label.append(t.text);
					}
					break;
				default:
			}
		}
	}
}
