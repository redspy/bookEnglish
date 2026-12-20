#!/bin/bash
# Usage: GODOT=path/to/godot_console tests/run.sh WORK_DIR
# Runs all test parts at the same time; every part has its own data folder.
cd "$(dirname "$0")/.." || exit 1
W=$1; mkdir -p "$W/shots"
python tests/make_fixtures.py "$W/fx"
for try in 1 2; do # Godot sometimes crashes while importing several new files at once
	timeout 60 "$GODOT" --headless --path . --import > "$W/import.log" 2>&1 && break
done
run() { # name, options...
	local n=$1; shift
	rm -rf "$W/data-$n"
	timeout ${LIMIT:-60} "$GODOT" --path . "$@" "--data=$W/data-$n" "--fixtures=$W/fx" "--shots=$W/shots" "--part=$n" > "$W/$n.log" 2>&1 &
	local pid=$!
	while kill -0 $pid 2>/dev/null; do # do not wait for the timeout when a script cannot even be loaded
		grep -q "Parse Error" "$W/$n.log" && kill $pid
		sleep 0.5
	done
	wait $pid
	echo $? > "$W/$n.code"
}
LIMIT=150 run unit --headless res://tests/unit_test.tscn -- &
run portrait --resolution 520x900 res://tests/ui_test.tscn -- &
run landscape --resolution 1280x760 res://tests/ui_test.tscn -- &
run novel --resolution 520x900 res://tests/ui_test.tscn -- &
wait # several batches: more at once would slow every part down
for e in speech speech_turns textbook exit_open exit_turned exit_closed; do run $e --resolution 520x900 res://tests/ui_test.tscn -- & done
wait
run shelf --resolution 520x900 res://tests/ui_test.tscn -- &
run fonts --resolution 900x880 res://tests/ui_test.tscn -- &
run korean --resolution 411x900 res://tests/ui_test.tscn -- &
run margins --resolution 750x832 res://tests/ui_test.tscn -- &
wait
( javac -encoding UTF-8 -d "$W/wave" tools/wave/Wave.java tests/WaveTest.java && java -cp "$W/wave" WaveTest ) > "$W/wave.log" 2>&1; echo $? > "$W/wave.code" &
run curl --resolution 520x900 res://tests/ui_test.tscn -- &
run curl2 --resolution 1280x760 res://tests/ui_test.tscn -- &
run free_books --resolution 411x900 res://tests/ui_test.tscn -- &
wait
for n in wave unit portrait landscape novel speech speech_turns textbook margins shelf fonts korean curl curl2 free_books exit_open exit_turned exit_closed; do echo "== $n exit $(cat "$W/$n.code")"; grep -vE "^ok|WARNING: (Your video|1 RID|2 ObjectDB)|^ +at: (DisplayServerW|_free_rids|cleanup)|^Godot|^OpenGL|^$" "$W/$n.log" | head -${LINES_MAX:-25}; done
