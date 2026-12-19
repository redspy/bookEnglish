package com.bookenglish.eink.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Parsed contents of one spine file. Positions everywhere in the app are offsets into `text`. */
public final class Chapter {
	public static final char OBJECT = '\uFFFC';

	public static final class Run {
		public String text;
		public final Style style;

		Run(String text, Style style) {
			this.text = text;
			this.style = style;
		}
	}

	public static final class Style {
		public boolean bold, italic, underline, strike;
		public float scale = 1f;
		public float shift; // baseline shift in em (super/subscript)
		public String link = "";

		Style copy() {
			Style s = new Style();
			s.bold = bold;
			s.italic = italic;
			s.underline = underline;
			s.strike = strike;
			s.scale = scale;
			s.shift = shift;
			s.link = link;
			return s;
		}

		int font() {
			return (bold ? 1 : 0) + (italic ? 2 : 0);
		}
	}

	public static final class Block {
		public int start; // offset of the first character in Chapter.text
		public final List<Run> runs = new ArrayList<>();
		public String image = "";
		public boolean rule, pageBreak, pre;
		public boolean first; // opens the text below a title: indented like the other paragraphs
		public int heading;
		public String align = "";
		public float indent = -1; // first line indent in em, -1 = reader's choice
		public float left, right, top; // em; a negative top continues the paragraph after <br>
		public String marker = ""; // list bullet
	}

	public String path = "";
	public String text = "";
	public final List<Block> blocks = new ArrayList<>();
	public final Map<String, Integer> anchors = new HashMap<>(); // element id -> offset
}
