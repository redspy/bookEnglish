#!/bin/bash
# Usage: GODOT=path/to/godot_console tests/run.sh WORK_DIR
# Runs all test parts at the same time; every part has its own data folder.
cd "$(dirname "$0")/.." || exit 1
W=$1; mkdir -p "$W/shots"
python tests/make_fixtures.py "$W/fx"
timeout 60 "$GODOT" --headless --path . --import > "$W/import.log" 2>&1
run() { # name, options...
	local n=$1; shift
	rm -f "$W/data-$n/library.json"
	timeout 60 "$GODOT" --path . "$@" "--data=$W/data-$n" "--fixtures=$W/fx" "--shots=$W/shots" "--part=$n" > "$W/$n.log" 2>&1
	echo $? > "$W/$n.code"
}
run unit --headless res://tests/unit_test.tscn -- &
run portrait --resolution 520x900 res://tests/ui_test.tscn -- &
run landscape --resolution 1280x760 res://tests/ui_test.tscn -- &
run novel --resolution 520x900 res://tests/ui_test.tscn -- &
for e in exit_open exit_turned exit_closed; do run $e --resolution 520x900 res://tests/ui_test.tscn -- & done
wait
for n in unit portrait landscape novel exit_open exit_turned exit_closed; do echo "== $n exit $(cat "$W/$n.code")"; grep -vE "^ok|WARNING: (Your video|1 RID|2 ObjectDB)|^ +at: (DisplayServerW|_free_rids|cleanup)|^Godot|^OpenGL|^$" "$W/$n.log" | head -${LINES_MAX:-25}; done
