# CareerTrace Android
Offline WebView wrapper for the bundled dashboard with no INTERNET or storage permission. Android's system document picker imports a local dashboard JSON export; the app holds those records in memory until cleared or closed. Theme and language preferences may persist locally. Android has no Gmail OAuth integration; sync and export from desktop first.

## Build
Install JDK 17, Gradle 8.7, Android SDK Platform 34 and Build Tools 34.0.0 via Android Studio or official Android command-line tools. From the repository root:

```sh
cd android
gradle :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
The generated app-debug.apk is a debug-signed APK suitable for sideloading, not a Play Store release.

## Import
Select a dashboard-format JSON export containing a `cases` array matching the desktop API schema. The app allows only summary fields and limits files to 2 MB; no Gmail credentials or raw mail are needed. Do not share personal exports publicly.

Security: strict bundled asset allow-list, HTTPS-style local origin, CSP forbidding remote resources, no external navigation, memory-only import, transient document permission, no signing keys or private data in source.

For a dependency-free debug build on Linux or macOS with the official SDK 34 and JDK 17 already installed, run `bash android/build-sdk.sh` from the repository root. Output is `android/app/build/sdk-debug/CareerTrace-debug.apk`. This compiles Java, builds resources, creates DEX, aligns and debug-signs the package with official SDK tools, then verifies its signatures.
