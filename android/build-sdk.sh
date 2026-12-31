#!/usr/bin/env bash
# The online app uses Google Play services AAR resources/manifests, so AGP must merge dependencies.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
: "${ANDROID_HOME:=${ANDROID_SDK_ROOT:-}}"
: "${ANDROID_HOME:?Set ANDROID_HOME to the Android SDK}"
: "${JAVA_HOME:?Set JAVA_HOME to JDK 17}"
export ANDROID_HOME JAVA_HOME
export ANDROID_SDK_ROOT="$ANDROID_HOME"
# AGP's Sync task includes index.html, dashboard.css, dashboard.js, react-ui.js, gmail-sync.js, locales.js, logo.svg.
gradle --no-daemon :app:assembleDebug
APK="$ROOT/app/build/outputs/apk/debug/app-debug.apk"
"$ANDROID_HOME/build-tools/34.0.0/apksigner" verify --verbose --print-certs "$APK"
"$ANDROID_HOME/build-tools/34.0.0/aapt" dump permissions "$APK"
printf '\nAPK: %s\n' "$APK"
