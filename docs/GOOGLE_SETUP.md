# Connect Gmail on web, Android and desktop

CareerTrace requests one Gmail permission: `https://www.googleapis.com/auth/gmail.readonly`. You own the Google Cloud project and authorize your mailbox yourself. An API key alone cannot read private Gmail; use OAuth. The web and Android builds do not need a developer-owned mailbox backend.

## 1. Configure a Google Cloud project

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create or select a project.
2. In [APIs & Services Library](https://console.cloud.google.com/apis/library/gmail.googleapis.com), enable **Gmail API**.
3. Open **Google Auth Platform**. Start the consent configuration if necessary. Under **Branding**, enter an application name and support/developer email(s) you control.
4. Under **Audience**, choose **External** for personal Gmail accounts and leave publishing status **Testing**. Add the Gmail account(s) that will use CareerTrace as **test users**.
5. Under **Data Access**, add the scope `https://www.googleapis.com/auth/gmail.readonly`. Do not add Gmail write, send or modify permissions.
6. Under **Clients**, create the platform-specific OAuth clients described below. Keep all clients in your own project; do not reuse the Desktop client on Android or web.

Official documentation: [consent configuration](https://developers.google.com/workspace/guides/configure-oauth-consent), [OAuth client creation](https://developers.google.com/workspace/guides/create-credentials), [Gmail scopes](https://developers.google.com/workspace/gmail/api/auth/scopes).

## 2. Web (GitHub Pages, including Android Chrome)

1. Create a **Web application** OAuth client.
2. Under **Authorized JavaScript origins**, add exactly:

   ```text
   https://abdelbarakh.github.io
   ```

   An origin is the scheme and hostname, not a path: do not append `/CareerTrace/` or a trailing slash. If you self-host, register your own actual HTTPS origin instead.
3. The Google Identity Services browser token model does not require an OAuth redirect URI or a server-side token exchange. Copy only the public OAuth Client ID (ends in `.apps.googleusercontent.com`). Never paste/upload the web client secret or downloaded JSON.
4. Open [CareerTrace](https://abdelbarakh.github.io/CareerTrace/), select **Connect Gmail**, supply your Web OAuth Client ID, authorize the requested read-only access in Google's account chooser/consent interface, and begin syncing.
5. Inspect the inferred records and compare against selected source emails. Disconnect or reload to clear the private in-memory browser session. Reconnect after the short-lived token expires; there is no unattended hosted sync.

The hosted assets are public; live Gmail calls go from the user's browser directly to Google over HTTPS using an ephemeral access token. No Gmail contents or refresh tokens are uploaded to GitHub. Google Identity Services handles the consent prompt. See the [web setup guide](https://developers.google.com/identity/oauth2/web/guides/get-google-api-clientid) and [token model](https://developers.google.com/identity/oauth2/web/guides/use-token-model).

## 3. Native Android APK

The Android app uses native Google Identity Services `AuthorizationClient` to request user-authorized Gmail access, rather than asking you to type a Google password in a WebView. A device with supported Google Play services and an eligible Google account is required.

1. Download the corresponding APK from the [release page](https://github.com/Abdelbarakh/CareerTrace/releases), or build it yourself.
2. In Google Auth Platform **Clients**, create an **Android** OAuth client. Set package name to `io.careertrace.app`.
3. Supply the SHA-1 fingerprint of the **signing certificate of the exact APK you install**. Different debug keys, CI builds, local builds or Play Store signing keys will have different fingerprints. Run the SDK build-tools command:

   ```bash
   apksigner verify --print-certs /path/to/CareerTrace.apk
   ```

   Use the SHA-1 digest in colon-separated uppercase form. For reference, the archived signed v1.0.2 release APK had SHA-1 `D2:54:78:AA:90:DF:E3:93:2F:0A:C3:42:91:F7:E4:DB:EA:C4:3B:DC`. **Do not assume the newer build has that certificate.** Confirm the exact APK's signature before registering it. This fingerprint is public certificate metadata; never share private signing keys.
4. Install the matching APK, open CareerTrace, tap **Connect Gmail**, select the authorized test-user account when prompted and grant read-only access. The native OAuth client association derives from the package and signing certificate; do not enter a Web/Desktop client secret in Android.
5. Review the results, test disconnect/clear, and reconnect if the session expires. Alternatively use the web flow above in a supported browser or manually import a private desktop JSON snapshot.

If Google Play services or client registration is unavailable, the native authorization will not work. The native flow still requires a real device/account test. Google may also impose Android app verification or package registration requirements for broader distribution; see [Android authorization docs](https://developer.android.com/identity/authorization) and [AuthorizationClient API](https://developers.google.com/android/reference/com/google/android/gms/auth/api/identity/AuthorizationClient).

## 4. Desktop / Python CLI

1. Create a **Desktop app** OAuth client in the same project.
2. Download its client configuration JSON. Store it privately as `credentials.json` in the local CareerTrace data directory: Windows `%LOCALAPPDATA%\\CareerTraceData`, Linux/macOS `~/CareerTraceData`.
3. Run the demo once to create the directory; then authorize each slot and sync from an activated environment:

   ```bash
   python tracker.py demo
   python tracker.py login --slot 1
   python tracker.py login --slot 2  # optional separate Gmail account
   python tracker.py sync --since 2023-01-01
   python dashboard.py
   ```

   For unattended **local** desktop sync after consent, see [automation setup](AUTOMATION.md). For desktop credentials see the [Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python).

## 5. Testing versus production

The Gmail read-only scope is classified by Google as **restricted**. An external Testing project is for listed test users, not general public OAuth availability. Token expiration, test-user limits, organization policies and warnings may apply. Google may require brand/domain and restricted-scope OAuth verification and, where applicable, a security assessment before broad production use. Public source code and a publicly downloadable APK are not evidence of such approval.

Review Google's [Gmail scopes](https://developers.google.com/workspace/gmail/api/auth/scopes), [OAuth policies](https://developers.google.com/identity/protocols/oauth2/policies), and [Workspace user-data policy](https://developers.google.com/workspace/workspace-api-user-data-developer-policy). Do not publish a developer-owned shared client or bypass consent requirements.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Access blocked / user not authorized | Check Audience → Testing and whether the selected account is a listed test user. Confirm organization policy allows the scope. |
| Origin mismatch on web | Verify the Web client and exact HTTPS origin; no path or trailing slash. |
| Android developer error / authorization fails | Check package name, installed APK certificate SHA-1, Google Play services, and matching OAuth client project. Debug builds may differ. |
| Permission denied / token expired | Reconnect and verify the consented scope; do not add broader permissions to bypass an error. |
| Wrong or missing application events | Verify sync date range, mailbox, and original messages. Classification is heuristic. |

**Verification:** this guide describes setup for the implemented interfaces. A real Google authorization and live mailbox-data end-to-end test has not yet been verified. Use only a consented test account to validate it.

### Installing a differently signed APK

Android cannot update an installed package using a different signing certificate. If the certificate differs from your installed version, export or retain any private snapshot separately, uninstall CareerTrace and install the new APK; local app storage is removed on uninstall. Register the new certificate SHA-1 in your Google Cloud Android OAuth client. The release certificate report is generated from the APK itself; do not reuse an old fingerprint.
