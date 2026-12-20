#!/bin/bash
# Usage: GODOT=path/to/godot_console tools/build_android.sh
# Exports build/BookEnglish.apk through Gradle. The stock Godot activity lets Android change the
# volume as well when a volume key turns the page, so one small method is added to it here.
# The keystore comes from the GODOT_ANDROID_KEYSTORE_RELEASE_* variables.
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
V=$("$GODOT" --version | tr -d '\r' | cut -d. -f1-4) # e.g. 4.7.2.stable
if [ "$(cat android/.build_version 2>/dev/null)" != "$V" ]; then
	rm -rf android/build
	mkdir -p android/build
	unzip -qo "$(cygpath -u "$APPDATA")/Godot/export_templates/$V/android_source.zip" -d android/build || exit 1
	touch android/build/.gdignore
	printf %s "$V" > android/.build_version
fi
# the template asks for more than 4 GB and leaves a background process behind
sed -i -E "s/-Xmx[0-9]+m/-Xmx1536m/" android/build/gradle.properties
export GRADLE_OPTS="-Dorg.gradle.daemon=false"
python tools/patch_activity.py android/build/src/main/java/com/godot/game/GodotApp.java || exit 1
# the voice that reads aloud; about 170 MB are downloaded once
mkdir -p android/build/libs/release
python tools/voice/fetch.py android/voice android/build/libs/release/voice.aar || exit 1
cp tools/voice/NeuralVoice.java tools/wave/*.java android/build/src/main/java/com/godot/game/ || exit 1
"$GODOT" --headless --path . --export-release Android "${1:-build/BookEnglish.apk}"
