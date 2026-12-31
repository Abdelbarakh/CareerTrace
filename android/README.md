# CareerTrace Android
Native Gmail connection using Google Identity Services' AuthorizationClient, the real Google account consent UI and Gmail's read-only REST API. The WebView never handles OAuth tokens and cannot navigate to the Internet. JSON import remains available for an offline workflow.

## Gmail authorization setup
1. Create your own Google Cloud project, enable Gmail API and configure its Google Auth Platform consent screen. Set an appropriate audience; testing mode requires adding your Google account as a test user.
2. Create an OAuth client of type **Android**. Specify application package `io.careertrace.app` and the SHA-1 fingerprint of the actual signing certificate. To get the fingerprint of an existing APK:

```sh
apksigner verify --print-certs /path/to/app-debug.apk
```

3. Open the installed app on an Android device with Google Play services, tap Connect Gmail and authorize the read-only Gmail scope. Android clients do not require a bundled client secret or a localhost redirect URI. Public distribution of an app using restricted Gmail scopes may require Google verification; test users can use their properly configured testing project. Google setup is not done automatically by the app.

## Build
Install JDK 17, Gradle 8.7, Android SDK Platform 34 and Build Tools 34.0.0 via Android Studio or official Android command-line tools. From the project root:

```sh
cd android
gradle :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

When updating an existing installation, provide the same private signing key via environment variable `CAREERTRACE_DEBUG_KEYSTORE`. Optional debug-only variables: `CAREERTRACE_DEBUG_STORE_PASSWORD`, `CAREERTRACE_DEBUG_KEY_ALIAS`, `CAREERTRACE_DEBUG_KEY_PASSWORD`. Never commit signing keys or secrets. New independent local builds use the standard Android debug key by default. The script `bash android/build-sdk.sh` runs the Gradle build and verifies the signed APK.

## Data handling and limitations
- The native app requests only `gmail.readonly` and calls `https://gmail.googleapis.com` with HTTPS GET. The WebView is restricted to the bundled app assets; no email or token is sent to CareerTrace servers.
- Sync searches application-related subjects since 2023-01-01 and requests message headers and snippets using a strict response field mask that excludes message bodies and attachments; it processes up to 2,500 matching messages per sync, with a truncation flag. It groups by explicit job ID or thread and conservatively recognizes German/English application receipts, requests, invitations, rejections and offers. It does not infer actual attendance. It may miss messages or split cases across threads, and classifications should be reviewed.
- Application summary records and access tokens are held in memory; records disappear when cleared or the process is killed. Explicit Disconnect clears local tokens/records and requests Google access revocation. A failed revocation is reported rather than silently claiming success.
- Android system document picker imports locally exported dashboard-format JSON with a `cases` array matching desktop API schema. Files are limited to 2 MB; only summary fields are accepted.
- Native app declares Internet permission for Google's APIs; no broad storage permission, no upload endpoint and no bundled account credentials. Android Google OAuth setup must match the signing certificate.
- Device/emulator runtime test still required. Auth requires a configured Google Cloud Android OAuth client and real test account.

## References
- [Google AuthorizationClient](https://developers.google.com/android/reference/com/google/android/gms/auth/api/identity/AuthorizationClient)
- [Google Android OAuth guidance](https://developers.google.com/identity/protocols/oauth2/resources/loopback-migration)
- [Gmail messages.list](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list)
- [Gmail messages.get](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get)
