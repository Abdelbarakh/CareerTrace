<div align="center">
  <img src="docs/logo.svg" alt="CareerTrace logo" width="100">
  <h1>CareerTrace</h1>
  <p><strong>Private application intelligence, from inbox to insight.</strong></p>
  <p>
    <a href="https://github.com/Abdelbarakh/CareerTrace/actions/workflows/ci.yml"><img alt="Engineering Quality" src="https://github.com/Abdelbarakh/CareerTrace/actions/workflows/ci.yml/badge.svg"></a>
    <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
    <img alt="SQLite local" src="https://img.shields.io/badge/SQLite-local-003B57?logo=sqlite&logoColor=white">
    <img alt="Gmail API read only" src="https://img.shields.io/badge/Gmail%20API-read--only-EA4335?logo=gmail&logoColor=white">
    <a href="https://github.com/Abdelbarakh/CareerTrace/actions/workflows/platform-builds.yml"><img alt="Platform builds" src="https://github.com/Abdelbarakh/CareerTrace/actions/workflows/platform-builds.yml/badge.svg"></a>
    <img alt="12 languages" src="https://img.shields.io/badge/Languages-12-8051DF">
    <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/License-MIT-green"></a>
  </p>
  <p><a href="https://abdelbarakh.github.io/CareerTrace/"><strong>Live browser dashboard</strong></a> · <a href="https://github.com/Abdelbarakh/CareerTrace/releases">Platform downloads</a> · <a href="docs/CASE_STUDY.md">Engineering case study</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> · <a href="docs/HOW_IT_WORKS.md">Quick start</a></p>
</div>

> **Working local-first prototype.** The browser and Android interfaces offer user-authorized Gmail access, with an empty state and optional fictional demo. A user-owned Google Cloud project and correctly registered OAuth clients are required. Earlier desktop and Android build checks were verified; real Gmail authorization and live mailbox tests have not been verified for this version.

**Languages:** [English](docs/i18n/en.md) · [العربية](docs/i18n/ar.md) · [Deutsch](docs/i18n/de.md) · [Français](docs/i18n/fr.md) · [हिन्दी](docs/i18n/hi.md) · [Español](docs/i18n/es.md) · [Português (Brasil)](docs/i18n/pt-BR.md) · [简体中文](docs/i18n/zh.md) · [日本語](docs/i18n/ja.md) · [한국어](docs/i18n/ko.md) · [Türkçe](docs/i18n/tr.md) · [Italiano](docs/i18n/it.md)

**Documentation:** [Connect Gmail on every platform](docs/GOOGLE_SETUP.md) · [Use cases](docs/USE_CASES.md) · [Automation](docs/AUTOMATION.md) · [Security](docs/SECURITY.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

<!-- technical-navigation:start -->
**Engineering & technical documentation:** [Architecture & data flow](docs/ARCHITECTURE.md) · [Engineering case study](docs/CASE_STUDY.md) · [Security](docs/SECURITY.md) · [CI & build status](https://github.com/Abdelbarakh/CareerTrace/actions) · [Tests & verification](#engineering-and-quality)
<!-- technical-navigation:end -->

<!-- platform-access:start -->
## Downloads & quick install

[![Windows: Download](docs/platform-badges/windows.svg)](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-windows-x86_64.zip) [![Linux: x86-64](https://img.shields.io/badge/Linux-x86--64-333333?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-linux-ubuntu22-x86_64.tar.gz) [![macOS: Apple Silicon](https://img.shields.io/badge/macOS-Apple%20Silicon-222222?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-macos-arm64.tar.gz) [![macOS: Intel](https://img.shields.io/badge/macOS-Intel-222222?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-macos-x86_64.tar.gz) [![Android: APK](https://img.shields.io/badge/Android-APK-21834F?style=for-the-badge&logo=android&logoColor=white)](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-v1.2.0-Android-debug.apk) [![Web: Open](https://img.shields.io/badge/Web-Open-165DAB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://abdelbarakh.github.io/CareerTrace/) [![CLI: Guide](https://img.shields.io/badge/CLI-Guide-555555?style=for-the-badge&logo=gnubash&logoColor=white)](#terminal-dashboard)

**Release v1.2.0:** [All release files](https://github.com/Abdelbarakh/CareerTrace/releases/tag/v1.2.0) · [SHA-256 checksums](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/SHA256SUMS.txt) · [Android signing certificate](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/Android-signing-certificate.txt).

- **Desktop:** [Windows x86-64 ZIP](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-windows-x86_64.zip) · [Linux x86-64 archive](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-linux-ubuntu22-x86_64.tar.gz) · [macOS Apple Silicon](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-macos-arm64.tar.gz) · [macOS Intel](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-macos-x86_64.tar.gz). Extract the archive and follow the [desktop guide](#desktop-and-android). These are portable bundles, not store installers.
- **Mobile:** [Android debug APK](https://github.com/Abdelbarakh/CareerTrace/releases/download/v1.2.0/CareerTrace-v1.2.0-Android-debug.apk) for direct installation (Android 8+); on iPhone/iPad use the [web dashboard](https://abdelbarakh.github.io/CareerTrace/) instead. Native iOS is not available. Debug signatures may change; back up local data before reinstalling if Android reports a signing mismatch.
- **Terminal:** [CLI quick start](#terminal-dashboard) · [Run from source](#get-started).

![Google Play: Not listed](https://img.shields.io/badge/Google%20Play-Not%20listed-666666?style=for-the-badge&logo=googleplay&logoColor=white) ![App Store: Not listed](https://img.shields.io/badge/App%20Store-Not%20listed-666666?style=for-the-badge&logo=appstore&logoColor=white)

No verified store listing is linked. Store badges indicate availability status, not download buttons.
<!-- platform-access:end -->

## Overview

Open-source, local-first application tracking. Turn German and English application emails into an organized ledger, a dashboard and Excel reports. Connect your own Gmail accounts with OAuth or import an MBOX archive. No paid AI service required.

| Mode | Data | Access |
| --- | --- | --- |
| Public website | User-authorized Gmail summaries or fictional sample | Direct browser-to-Google OAuth/API; no hosted mailbox backend |
| Local dashboard | Your own SQLite ledger | Loopback server on your computer |
| Command line | Gmail, MBOX, or synthetic sample | Local Excel export |
| Android APK | User-authorized Gmail summaries, private JSON snapshot or fictional data | Native Google authorization; on-device Gmail access |

## Get started

Install Python 3.11+ and clone this repository. On macOS/Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tracker.py demo
.venv/bin/python dashboard.py
```

On Windows PowerShell:

```powershell
.\run.ps1 demo
.\.venv\Scripts\python.exe dashboard.py
```

The Windows launcher creates a virtual environment and installs dependencies. Open the loopback address printed by the dashboard server. Demo mode exports fictional Excel records without accessing Gmail or writing those records to the private ledger. The public website starts empty and has an optional synthetic scenario; to load your own records, use the [Google setup guide](docs/GOOGLE_SETUP.md).

## Desktop and Android

| Platform | Workflow | Verification status |
|---|---|---|
| Linux x86-64 | PyInstaller desktop folder, local browser dashboard and bundled CLI | Built and smoke-tested in Linux |
| Windows | Python launcher or Windows-native PyInstaller folder | Built and smoke-tested in GitHub Actions |
| macOS | Python launcher or macOS-native PyInstaller folder (Apple Silicon and Intel build targets) | Apple Silicon previously verified; Intel runner added |
| Android 8+ | Native Gmail authorization or private desktop JSON import | Real OAuth and device testing pending; requires supported Google Play services |

On the desktop from source, launch with `python careertrace.py` (opens the loopback dashboard). To bundle for the host OS:

```bash
python -m pip install -r requirements-build.txt
python scripts/build-desktop.py
python scripts/smoke-desktop.py
```

Launch the `CareerTrace` executable inside `build/desktop/dist/CareerTrace/` (on Windows, `CareerTrace.exe`). The bundled executable also offers `tracker login`, `tracker sync`, `tracker mbox` and `tracker export` commands. Desktop builds are OS-specific; download the matching platform artifact after the [Platform builds](.github/workflows/platform-builds.yml) workflow passes. Linux binaries depend on the target system's compatible libc. macOS/Windows executables are not signed/notarized.

To transfer your ledger to Android, export explicitly:

```bash
python careertrace.py export career-snapshot.json
```

Transfer the JSON privately and select **Import ledger** in the app. Imported data stays in memory on the device; clear it or close the app to discard it. Snapshot summaries may still be personal; do not put them in the repository. For direct Gmail on Android, use the native **Connect Gmail** flow after configuring an Android OAuth client with the installed APK's actual signing SHA-1. See [Google setup](docs/GOOGLE_SETUP.md#3-native-android-apk). The APK is not a verified Play Store release; live device and consent testing are pending.

## Connect your own Gmail account

**Web:** [Open CareerTrace](https://abdelbarakh.github.io/CareerTrace/), register a Web OAuth client whose authorized origin is exactly `https://abdelbarakh.github.io`, and enter only its public Client ID in **Connect Gmail**. Google OAuth and Gmail requests occur directly in the browser, not on GitHub servers.

**Android:** Register a separate Android OAuth client for package `io.careertrace.app` and your APK's exact signing certificate SHA-1. Authorize the permitted Google account in the native consent flow.

**Desktop:** register a Desktop app OAuth client and store its JSON privately. Follow the [full platform-specific setup and troubleshooting guide](docs/GOOGLE_SETUP.md) for all modes.

1. Follow Google's [Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python) to create **your own** Google Cloud project, enable Gmail API, configure the OAuth consent screen and create a **Desktop app** OAuth client. For external apps in testing, add the Gmail addresses that may sign in as test users. Google may restrict or expire authorization for testing apps.
2. Run the CLI demo once to create the local data directory. Save the downloaded OAuth client JSON there as `credentials.json`, not in this repository. CareerTrace uses a separate directory from earlier ApplyLedger builds. Data lives at `%LOCALAPPDATA%\CareerTraceData` on Windows or `~/CareerTraceData` on Linux/macOS (unless LOCALAPPDATA is configured).
3. From an activated environment run:

```bash
python tracker.py login --slot 1
python tracker.py login --slot 2  # optional separate Gmail account
python tracker.py sync --since 2023-01-01
python tracker.py export
python dashboard.py
```

Authenticate each slot yourself in the browser. The app requests only [gmail.readonly](https://developers.google.com/workspace/gmail/api/auth/scopes), uses the account's own consent, and never sends or modifies mail. No secrets, tokens, or cloud account are supplied by the project. Real Gmail OAuth authorization and live mailbox behavior have not been verified end-to-end on any platform. For deployment beyond personal use, review Google's OAuth verification and user-data policies.

## Import without Gmail API

Export mail as an MBOX archive, then run:

```bash
python tracker.py mbox --file "/path/to/personal.mbox" --since 2023-01-01
```

Use distinct archive filenames for different accounts. Importing the same mailbox through both Gmail and MBOX can produce duplicates across sources.

## Automate your local sync

See [automation setup](docs/AUTOMATION.md) for a Linux/macOS shell script, cron examples and Windows Task Scheduler. Configure Gmail OAuth before scheduling; tasks run locally and do not upload private data to GitHub.

## What the ledger tells you

Review application correspondence, document requests, interviews, possible offers and rejections. Excel contains application groups, matched message history, parsed interview dates, possible offers and review flags. Gmail message IDs are deduplicated within each account; job IDs, threads or individual messages provide grouping clues.

Classification is rule-based, primarily German and English, with selected French patterns; it is not verified machine learning. Replies, forwards, cancellations, multiple dates, recruiter messages or missing job IDs can be misclassified. Attachments and calendar confirmations are not interpreted. Interview times reflect text in the email; verify time zones and accepted offers separately. `--since` limits import, not export of the accumulated ledger. Editing Excel does not update SQLite. Never use inferred statuses as the sole evidence of an actual acceptance or rejection.

## Engineering and quality

- Python, SQLite, XlsxWriter, Gmail API; React/Vite dashboard (shared by Web, desktop and Android).
- [Architecture and repository tree](docs/ARCHITECTURE.md) · [Case study](docs/CASE_STUDY.md) · [Roadmap](ROADMAP.md) · [Status](STATUS.md) · [Changelog](CHANGELOG.md)
- Run `python -m unittest discover -v` and `node tests/frontend_contract.js`. CI runs synthetic tests and CLI export without mailbox access.
- The [MIT license](LICENSE) covers this source code, not third-party mail or assets. OAuth, archives, local reports and database contain sensitive information; keep them out of source control.


**Maintainers:** GitHub Pages can serve the versioned `docs/` directory; enable Pages on the new repository to publish there. The legacy publishing helper was retired. Publish a clean checkout after the test suite passes. Never publish local user data.

### Frontend development

CareerTrace uses React for KPI cards, charts and the ledger; Node.js and Vite build a local production bundle. The existing JavaScript controller owns Gmail, filters and platform adapters. Use Node.js 24 and run `npm ci`, `npm run build`, then `npm test`. The generated `docs/react-ui.js` is shared by GitHub Pages, desktop and Android. The static site needs no Node server.

### Dashboard previews (fictional data)

[Orbit light](docs/assets/orbit-light.png) · [Orbit dark](docs/assets/orbit-dark.png) · [Mobile light](docs/assets/orbit-mobile-light.png) · [Mobile dark](docs/assets/orbit-mobile-dark.png) · [Mobile ledger](docs/assets/orbit-mobile-dark-ledger.png)

### Release builds

See [GitHub Releases](https://github.com/Abdelbarakh/CareerTrace/releases) for verified platform packages and SHA256SUMS. Android debug APKs include a certificate report; use its SHA-1 for your own Android OAuth client (package `io.careertrace.app`). Debug certificates can change, requiring uninstall and reinstall. See [Google Cloud setup](docs/GOOGLE_SETUP.md). Live OAuth consent is not included in automated tests.

### Terminal dashboard

Run `python careertrace.py status` for local, read-only application metrics, `python careertrace.py status --no-color` for plain text, or `python careertrace.py status --json` for automation. No mailbox connection or demo data is triggered. The packaged desktop executable supports the same arguments.
