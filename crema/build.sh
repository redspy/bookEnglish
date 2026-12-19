#!/bin/bash
# Usage: GODOT=path/to/godot_console crema/build.sh
# Builds build/BookEnglish-Crema.apk for e-paper readers with Android 4.2 and later. Needs JDK 17 and the
# Android SDK, but no Gradle. Signed with the keystore of the GODOT_ANDROID_KEYSTORE_RELEASE_* variables.
set -e
cd "$(dirname "$0")/.."
SDK=${ANDROID_HOME:-$LOCALAPPDATA/Android/Sdk}; SDK=${SDK//\\//}
BT=$(ls -d "$SDK"/build-tools/* | sort -V | tail -1); PLATFORM=$(ls -d "$SDK"/platforms/android-* | sort -V | tail -1)
SEP=:; [ "$OS" = Windows_NT ] && SEP=";"
B=build/crema; rm -rf "$B"; mkdir -p "$B/classes" "$B/assets/fonts" "$B/res/drawable"
"$GODOT" --headless --path . -s crema/books.gd -- "$(pwd -W 2>/dev/null || pwd)/$B/books" > /dev/null
cp -r "$B/books" "$B/assets/books"
cp assets/dict.json crema/cacert.pem "$B/assets/"
python crema/fetch.py android/crema "$B"
cp assets/fonts/*.ttf assets/fonts/OFL-*.txt "$B/assets/fonts/"
cp assets/icon_192.png "$B/res/drawable/icon.png"
javac -encoding UTF-8 -source 8 -target 8 -nowarn -Xlint:-options -cp "$PLATFORM/android.jar$SEP$B/conscrypt.jar" -d "$B/classes" $(find crema/src -name "*.java")
(cd "$B/classes" && jar cf ../classes.jar .)
java -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 17 --lib "$PLATFORM/android.jar" --classpath "$B/conscrypt.jar" --output "$B" "$B/classes.jar"
python crema/check_api.py "$PLATFORM/data/api-versions.xml" 17 "$B/classes.dex" # only our own code: Conscrypt looks for itself what the device has
java -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 17 --lib "$PLATFORM/android.jar" --output "$B" "$B/classes.jar" "$B/conscrypt.jar"
"$BT/aapt2" compile --dir "$B/res" -o "$B/res.zip"
# fonts and books stay uncompressed: the fonts can be read in place, which saves memory
"$BT/aapt2" link -o "$B/unsigned.apk" -I "$PLATFORM/android.jar" --manifest crema/AndroidManifest.xml -A "$B/assets" -0 ttf -0 epub "$B/res.zip"
python -c "import sys, zipfile
z = zipfile.ZipFile(sys.argv[1], 'a', zipfile.ZIP_DEFLATED)
z.write(sys.argv[2] + '/classes.dex', 'classes.dex')
z.write(sys.argv[2] + '/libconscrypt_jni.so', 'lib/armeabi-v7a/libconscrypt_jni.so')" "$B/unsigned.apk" "$B"
"$BT/zipalign" -f 4 "$B/unsigned.apk" "$B/aligned.apk"
java -jar "$BT/lib/apksigner.jar" sign --ks "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" --ks-key-alias "$GODOT_ANDROID_KEYSTORE_RELEASE_USER" \
	--ks-pass env:GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD --min-sdk-version 17 --out build/BookEnglish-Crema.apk "$B/aligned.apk"
rm -f build/BookEnglish-Crema.apk.idsig
ls -l build/BookEnglish-Crema.apk
