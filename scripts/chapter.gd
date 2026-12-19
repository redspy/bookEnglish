class_name Chapter
extends RefCounted
## Parsed contents of one spine file. Positions everywhere in the app are offsets into `text`.

const OBJECT := "\uFFFC"


class Block:
	var start := 0 ## offset of the first character in Chapter.text
	var runs: Array = [] ## [text, style] pairs; style is a TextStyle
	var image := "" ## path of an image block
	var rule := false ## horizontal rule
	var page_break := false
	var heading := 0
	var align := "" ## "", left, right, center, justify
	var indent := -1.0 ## first line indent in em, -1 = reader's choice
	var first := false ## opens the text below a title: indented like the other paragraphs
	var pre := false
	var left := 0.0 ## left margin in em
	var right := 0.0 ## right margin in em
	var top := 0.0
	var bottom := 0.0
	var marker := "" ## list bullet


class TextStyle:
	var bold := false
	var italic := false
	var underline := false
	var strike := false
	var scale := 1.0
	var shift := 0.0 ## baseline shift in em (super/subscript)
	var link := ""

	func font_index() -> int:
		return (1 if bold else 0) + (2 if italic else 0)


var path := ""
var text := ""
var blocks: Array[Block] = []
var anchors := {} ## element id -> offset
