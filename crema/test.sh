#!/bin/bash
# Usage: GODOT=path/to/godot_console crema/test.sh WORK_DIR
# Tests the part of the Crema app that does not need Android: reading EPUB files and breaking pages.
cd "$(dirname "$0")/.." || exit 1
W=$1; mkdir -p "$W/classes"
[ -d build/crema/books ] || "$GODOT" --headless --path . -s crema/books.gd -- "$(pwd -W 2>/dev/null || pwd)/build/crema/books" || exit 1
python tests/make_fixtures.py "$W/fx" &&
javac -encoding UTF-8 -source 8 -target 8 -nowarn -Xlint:-options -d "$W/classes" crema/src/com/bookenglish/eink/core/*.java crema/test/CoreTest.java &&
java -Dfile.encoding=UTF-8 -Djava.awt.headless=true -cp "$W/classes" CoreTest . "$W/fx" build/crema/books
