import com.bookenglish.eink.core.Chapter;
import com.bookenglish.eink.core.Chapter.Block;
import com.bookenglish.eink.core.Catalog;
import com.bookenglish.eink.core.Epub;
import com.bookenglish.eink.core.Layout;
import com.bookenglish.eink.core.Words;

import java.awt.Font;
import java.awt.font.FontRenderContext;
import java.io.File;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Runs on the computer: java CoreTest PROJECT_DIR FIXTURE_DIR CREMA_BOOKS_DIR */
public class CoreTest {
	static int count, fails;

	static void check(boolean ok, String what) {
		count++;
		if (!ok) {
			fails++;
			System.out.println("FAIL " + what);
		}
	}

	static Layout.Meter meter(String dir, String... names) throws Exception {
		Font[] f = new Font[4];
		for (int i = 0; i < 4; i++) {
			f[i] = Font.createFont(Font.TRUETYPE_FONT, new File(dir + "/assets/fonts/" + names[i % names.length] + ".ttf"));
		}
		FontRenderContext c = new FontRenderContext(null, true, true);
		Map<String, Float> known = new HashMap<>();
		return new Layout.Meter() {
			public float width(String s, int font, int px) {
				return known.computeIfAbsent(font + " " + px + s, k -> (float) f[font].deriveFont((float) px).getStringBounds(s, c).getWidth());
			}

			public float ascent(int px) {
				return f[0].deriveFont((float) px).getLineMetrics("Ag", c).getAscent();
			}

			public float descent(int px) {
				return f[0].deriveFont((float) px).getLineMetrics("Ag", c).getDescent();
			}
		};
	}

	static Layout.Config config(Layout.Meter m, float w, float h, int size) {
		Layout.Config c = new Layout.Config();
		c.meter = m;
		c.width = w;
		c.height = h;
		c.size = size;
		return c;
	}

	/** No letter is lost, everything is inside the page and every offset leads to its page. */
	static void sound(Layout l, float width, float height, String what) {
		String t = l.chapter.text;
		boolean[] covered = new boolean[t.length() + 1];
		int last = -1, outside = 0, wrong = 0, missing = 0, torn = 0;
		Layout.Word old = null;
		for (int p = 0; p < l.ready(); p++) {
			for (Layout.Word w : l.page(p).words) {
				if (w.end == w.start) {
					continue;
				}
				outside += w.x < -0.5f || w.x + w.w > width + 0.5f || w.lineTop + w.lineHeight > height + 1 ? 1 : 0;
				wrong += w.start < last || l.pageOf(w.start) != p || w.end > l.page(p).end || !t.substring(w.start, w.end).equals(w.text) ? 1 : 0;
				wrong += w.wholeStart > w.start || w.wholeEnd < w.end ? 1 : 0;
				torn += old != null && old.y == w.y && old.end == w.start && t.charAt(w.start) < 0x3000 && t.charAt(w.start - 1) < 0x3000 && w.x - old.x - old.w > 0.5f ? 1 : 0;
				old = w;
				last = w.end;
				Arrays.fill(covered, w.start, w.end, true);
			}
		}
		for (int k = 0; k < t.length(); k++) {
			missing += t.charAt(k) > 32 && t.charAt(k) != Chapter.OBJECT && !covered[k] ? 1 : 0;
		}
		check(outside + wrong + missing + torn == 0 && l.done(), what + ": " + outside + " outside, " + wrong + " wrong, " + missing + " letters missing, " + torn + " words torn");
	}

	public static void main(String[] a) throws Exception {
		Layout.Meter andika = meter(a[0], "Andika-Regular", "Andika-Bold", "Andika-Italic", "Andika-BoldItalic");
		Layout.Meter batang = meter(a[0], "KoPubBatang-Regular", "KoPubBatang-Bold");
		builtins(new File(a[2]), andika);
		novel(new File(a[1], "novel.epub"), andika, batang);
		korean(new File(a[1], "korean.epub"), batang);
		for (String bad : new String[] { "drm", "nobook", "broken", "missing" }) {
			try {
				new Epub(new File(a[1], bad + ".epub"));
				check(false, bad + " refused");
			} catch (Epub.BadBook e) {
				check(e.getMessage().length() > 5 && e.getMessage().contains("DRM") == bad.equals("drm"), bad + ": " + e.getMessage());
			}
		}
		catalog();
		words();
		check(Epub.resolve("a/b/c.html", "../d%20e/f.png#x").equals("a/d e/f.png") && Epub.resolve("c.html", "#x").equals("c.html"), "paths");
		System.out.println(count + " checks, " + fails + " failed");
		System.exit(fails > 0 ? 1 : 0);
	}

	static void builtins(File dir, Layout.Meter m) throws Exception {
		File[] books = dir.listFiles();
		check(books.length == 26, "twenty-six books");
		for (File f : books) {
			Epub b = new Epub(f);
			check(b.spine.size() == 2 && b.toc.size() == 6 + 5 * (f.getName().charAt(2) - '0'), f.getName() + " structure");
			check(b.coverPath().endsWith("cover.png") && b.imageSize(b.coverPath())[0] > 300, f.getName() + " cover " + b.coverPath());
			for (float[] s : new float[][] { { 690, 900 }, { 620, 860 } }) {
				Layout l = new Layout(b, b.chapter(1), config(m, s[0], s[1], 28)).run();
				check(l.ready() == b.toc.size() - 1, f.getName() + " pages, got " + l.ready());
				for (int i = 0; i < b.toc.size() - 1; i++) {
					check(l.pageOf(l.chapter.anchors.get("p" + (i + 1))) == i, f.getName() + " anchor p" + (i + 1));
				}
				sound(l, s[0], s[1], f.getName());
				Layout.Word old = null;
				float widest = 0;
				for (Layout.Word w : l.page(0).words) {
					widest = old != null && old.y == w.y ? Math.max(widest, w.x - old.x - old.w) : widest;
					old = w;
				}
				check(widest < 28 * 0.95f, f.getName() + " widest gap " + widest);
			}
			b.close();
		}
	}

	static void novel(File file, Layout.Meter andika, Layout.Meter batang) throws Exception {
		Epub b = new Epub(file);
		check(b.title.equals("Long & Winding") && b.author.equals("A. Writer, B. Writer") && b.description.equals("A test"), "metadata");
		check(b.toc.size() == 26 && b.toc.get(1).level == 1 && b.spineIndex(b.toc.get(1).path) == 2 && b.toc.get(1).frag.equals("top"), "ncx");
		check(Arrays.equals(b.imageSize("OPS/img/a b.png"), new int[] { 400, 300 }), "png size");
		Chapter ch = b.chapter(1);
		check(ch.text.startsWith("Special & café\nCentered\u00a0text\nOne bold, italic, both.1 A “quote”."), "text: " + ch.text.substring(0, 90));
		check(!ch.text.contains("HIDDEN") && !ch.text.contains("SCRIPT") && !ch.text.contains("no</p>"), "hidden parts");
		StringBuilder markers = new StringBuilder();
		int images = 0;
		for (Block x : ch.blocks) {
			markers.append(x.marker);
			images += x.image.isEmpty() ? 0 : 1;
			StringBuilder s = new StringBuilder();
			for (Chapter.Run r : x.runs) {
				s.append(r.text);
			}
			check(ch.text.startsWith(s.toString(), x.start), "offsets of " + s);
		}
		check(markers.toString().equals("••1.2.") && images == 1, "markers " + markers + ", " + images + " pictures");
		check(ch.text.startsWith("Footnote", ch.anchors.get("fn1")), "anchor");
		check(b.chapter(0).blocks.isEmpty() && new Layout(b, b.chapter(0), config(andika, 600, 800, 28)).run().ready() == 1, "empty chapter");
		for (Layout.Meter m : new Layout.Meter[] { andika, batang }) {
			for (float w : new float[] { 300, 690 }) {
				for (int c : new int[] { 1, 4, 27 }) {
					sound(new Layout(b, b.chapter(c), config(m, w, 800, 32)).run(), w, 800, "novel " + c + " at " + w);
				}
			}
		}
		StringBuilder sides = new StringBuilder();
		for (Block x : b.chapter(b.spine.size() - 3).blocks) {
			sides.append(x.left).append(' ').append(x.right).append(' ');
		}
		check(sides.toString().equals("0.0 0.0 1.0 1.0 0.0 2.0 1.4 0.0 "), "side margins " + sides);
		for (int back = 2; back > 0; back--) {
			Layout l = new Layout(b, b.chapter(b.spine.size() - back), config(andika, 690, 900, 28)).run();
			StringBuilder got = new StringBuilder();
			for (Layout.Word w : l.page(0).words) {
				got.append(w.text.length() == 1 && w.text.charAt(0) >= 'A' && w.text.charAt(0) <= 'H' && w.x > 28 && w.x < 60 ? w.text : "");
			}
			check(got.toString().equals(back == 2 ? "ABDE" : ""), "first lines indented: " + got);
		}
		b.close();
	}

	/** Shortened answers of Project Gutenberg. */
	static void catalog() {
		Catalog.Listing l = Catalog.listing("<?xml version=\"1.0\"?><feed xmlns=\"a\"><title>Books</title><link rel=\"next\" href=\"/ebooks/search.opds/?query=a&amp;start_index=26\"/>"
				+ "<entry><title>The Fables\r\n</title><content type=\"text\">A &amp; B</content><link rel=\"subsection\" href=\"/ebooks/12.opds\"/><link type=\"image/png\" href=\"data:image/png;base64,ab+/=\"/></entry>"
				+ "<entry><title>No records found.</title><content type=\"text\">x</content></entry><entry><title>Tales</title><content type=\"text\">3103 downloads</content><link href=\"/ebooks/13.opds\"/></entry></feed>");
		check(l.entries.size() == 2 && l.entries.get(1).author.isEmpty() && l.entries.get(0).title.equals("The Fables") && l.entries.get(0).author.equals("A & B")
				&& l.entries.get(0).href.equals("/ebooks/12.opds") && l.next.equals("/ebooks/search.opds/?query=a&start_index=26"), "list of free books");
		String link = "<link type=\"application/epub+zip\" rel=\"http://opds-spec.org/acquisition\" length=\"%d\" href=\"https://x/1.%s\"/>";
		Catalog.Book b = Catalog.book("<feed><title>T by A</title><entry><title>T</title><content><div><p>Summary: Good. (This is an automatically generated summary.)</p>"
				+ "<p>Reading Level: Reading ease score: 72.4 (7th grade).</p><p>Author: Potter, B., 1866-1943</p><p>Language: English</p></div></content><rights>Public domain in the USA.</rights>"
				+ String.format(link, 5, "epub.noimages") + "</entry><entry><title>T</title>" + String.format(link, 2048, "epub3.images") + String.format(link, 7, "epub.images") + "</entry></feed>");
		check(b.title.equals("T") && b.author.equals("Potter, B., 1866-1943") && b.summary.equals("Good.") && b.ease == 72.4f && b.language.equals("English")
				&& b.epub.equals("https://x/1.epub3.images") && b.size == 2048 && b.pictures && b.rights.startsWith("Public domain"), "page of a free book");
		check(Catalog.book("<feed><entry><title>Sound only</title></entry></feed>") == null, "book without EPUB");
	}

	/** Shortened pages of Wiktionary. */
	static void words() throws Exception {
		final Map<String, String> en = new HashMap<>(), ko = new HashMap<>();
		en.put("candle", "==English==\n===Noun===\n# A light.\n====Translations====\n* Korean: {{t+|ko|양초}}, {{t|ko|납촉(蠟燭)}}, {{t|ko|랍촉(蠟燭)}}, {{t|ko|[[초|초]][[-를]]}}\n==Danish==\n===Verb===\n* {{t|ko|가짜}}");
		en.put("whispered", "==English==\n===Verb===\n{{head|en|verb form}}\n# {{infl of|en|whisper||ed-form}}");
		en.put("whisper", "==English==\n===Noun===\n* Korean: {{t|ko|속삭임}}\n===Verb===\n{{see translation subpage|Verb}}");
		en.put("whisper/translations", "==English==\n===Verb===\n* Korean: {{t+|ko|속삭이다}}");
		en.put("look after", "==English==\n===Verb===\n* Korean: {{t|ko|돌보다}}");
		en.put("faintly", "==English==\n===Adverb===\n# In a faint manner.");
		ko.put("faintly", "== 영어 ==\n=== 부사 ===\n# [[희미하다|희미하게]]. 〔weak〕\n#: 보기\n== 독일어 ==\n# 가짜");
		Words.Source source = new Words.Source() {
			@Override
			public Map<String, String> pages(String language, List<String> titles) {
				Map<String, String> out = new HashMap<>(language.equals("en") ? en : ko);
				out.keySet().retainAll(titles);
				return out;
			}

			@Override
			public String own(String word) {
				return "";
			}
		};
		en.put("zeal", "==English==\n===Noun===\n# {{lb|en|formal}} The [[fervour]] of a {{l|en|person}}.");
		en.put("parlour", "==English==\n===Noun===\n# {{standard spelling of|en|from=UK|whisper}}");
		String[] cases = { "parlour", "(whisper) 동사 속삭이다 / 명사 속삭임", "zeal", "The fervour of a person.", "“Candle,”", "명사 양초, 납촉, 초를", "whispered", "(whisper) 동사 속삭이다 / 명사 속삭임", "Look after", "동사 돌보다", "faintly", "희미하게", "faintly zzz", "faintly  희미하게", "zzz", "" };
		for (int i = 0; i < cases.length; i += 2) {
			String got = Words.find(cases[i], source);
			check(got.equals(cases[i + 1]), "meaning of " + cases[i] + ": " + got);
		}
		check(Words.of("one two three").isEmpty() && Words.of("한글").isEmpty() && Words.of("“Tom’s dog.”").toString().equals("[Tom, dog]"), "words of a selection");
	}

	/** Justified Korean text has no wide holes. */
	static void korean(File file, Layout.Meter m) throws Exception {
		Epub b = new Epub(file);
		for (float width : new float[] { 440, 690 }) {
			Layout l = new Layout(b, b.chapter(0), config(m, width, 900, 28)).run();
			sound(l, width, 900, "korean at " + width);
			float widest = 0;
			Layout.Word old = null;
			for (int p = 0; p < l.ready(); p++) {
				for (Layout.Word w : l.page(p).words) {
					if (old != null && old.y == w.y && w.start > old.end) {
						widest = Math.max(widest, w.x - old.x - old.w);
					}
					old = w;
				}
			}
			check(widest < 28 * (width < 500 ? 2.2 : 1.3), "widest gap " + widest / 28);
		}
		b.close();
	}
}
