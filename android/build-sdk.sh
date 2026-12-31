#!/usr/bin/env bash
# Dependency-free debug build using installed official Android SDK tools and JDK 17.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
: "${ANDROID_HOME:?Set ANDROID_HOME to an installed Android SDK}"
: "${JAVA_HOME:?Set JAVA_HOME to JDK 17}"
export PATH="$JAVA_HOME/bin:$PATH"
B="$ANDROID_HOME/build-tools/34.0.0"
P="$ANDROID_HOME/platforms/android-34/android.jar"
W="$ROOT/app/build/sdk-debug"
mkdir -p "$W/assets" "$W/classes" "$W/dex"
cp "$ROOT"/../docs/{index.html,dashboard.css,dashboard.js,locales.js,logo.svg} "$W/assets"
sed 's/<manifest xmlns:android=/<manifest package="io.careertrace.app" xmlns:android=/' "$ROOT/app/src/main/AndroidManifest.xml" > "$W/AndroidManifest.xml"
"$B/aapt2" compile --dir "$ROOT/app/src/main/res" -o "$W/resources.zip"
"$B/aapt2" link -o "$W/unsigned.apk" -I "$P" --manifest "$W/AndroidManifest.xml" --min-sdk-version 26 --target-sdk-version 34 --version-code 2 --version-name 1.0.2 -A "$W/assets" "$W/resources.zip"
javac --release 17 -cp "$P" -d "$W/classes" "$ROOT/app/src/main/java/io/careertrace/app/MainActivity.java"
"$B/d8" --min-api 26 --lib "$P" --output "$W/dex" $(find "$W/classes" -name '*.class')
(cd "$W/dex" && zip -q "$W/unsigned.apk" classes.dex)
"$B/zipalign" -f -p 4 "$W/unsigned.apk" "$W/aligned.apk"
test -f "$W/debug.keystore" || keytool -genkeypair -keystore "$W/debug.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 365 -dname 'CN=CareerTrace Debug,O=Local Debug,C=US'
"$B/apksigner" sign --ks "$W/debug.keystore" --ks-pass pass:android --key-pass pass:android --out "$W/CareerTrace-debug.apk" "$W/aligned.apk"
"$B/apksigner" verify --verbose "$W/CareerTrace-debug.apk"
"$B/aapt" dump badging "$W/CareerTrace-debug.apk" | head -8
printf '\nAPK: %s\n' "$W/CareerTrace-debug.apk"
