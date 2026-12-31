# Technical architecture

CareerTrace separates acquisition, parsing, the local data store, and presentation. Public web assets, browser-local authorization, native Android authorization and desktop data processing have separate trust boundaries. No hosted mailbox backend is used.

```mermaid
flowchart LR
    subgraph Local["Single-user computer"]
      OAuth["User-owned OAuth Desktop client"] --> Gmail["Gmail API GET / read-only"]
      Gmail --> Parse["MIME parser and rules"]
      MBOX["MBOX archive"] --> Parse
      Parse --> Dedup["Account + message ID deduplication"]
      Dedup --> DB[("SQLite events")]
      DB --> XLSX["Excel snapshot / XlsxWriter"]
      DB --> HTTP["Loopback JSON server"]
      HTTP --> UI["Local dashboard"]
      DB --> ExportJSON["Explicit private JSON snapshot"]
      ExportJSON --> Phone["Android viewer (explicit private transfer)"]
    end
    subgraph Public["GitHub Pages"]
      Fixture["Fictional fixture or empty state"] --> Static["Static dashboard assets"]
    end
    subgraph Browser["User browser"]
      Static --> WebUI["Dashboard session"]
      WebAuth["GIS web token model"] --> WebGet["Gmail API GET / read-only"]
      WebGet --> WebParse["Browser classification / in-memory data"]
      WebParse --> WebUI
    end
    subgraph Android["User Android device"]
      NativeAuth["Native GIS AuthorizationClient"] --> NativeGet["Gmail API GET / read-only"]
      NativeGet --> NativeParse["On-device classification"]
      NativeParse --> Phone
    end
```

## Processing sequence

```mermaid
sequenceDiagram
    actor User
    participant CLI as tracker.py
    participant Source as Gmail API / MBOX
    participant Store as SQLite
    participant Export as Excel
    User->>CLI: sync or mbox --since
    CLI->>Source: Read eligible messages
    loop each message
        Source-->>CLI: Message
        CLI->>CLI: Parse and classify
        CLI->>Store: Insert-or-ignore by account + message ID
    end
    CLI->>Store: Read accumulated events
    CLI->>Export: Build workbook
    Export-->>User: Local XLSX
```

## Source tree

```text
CareerTrace/
├── careertrace.py          # desktop launcher and explicit offline snapshot
├── android/                # native Android authorization and ledger viewer
├── tracker.py             # ingestion, classification, local export
├── dashboard.py           # local dashboard server
├── test_tracker.py        # legacy unit tests
├── test_dashboard.py      # local dashboard tests
├── requirements.txt
├── run.ps1                # Windows setup / CLI
├── scripts/
│   └── sync.sh            # non-interactive local sync
├── frontend/dashboard.jsx  # React KPI, chart and ledger components
├── vite.config.mjs         # Node/Vite build (static browser bundle)
├── docs/
│   ├── index.html         # dashboard
│   ├── dashboard.css
│   ├── react-ui.js         # generated, self-contained React production bundle
│   ├── dashboard.js      # state, filtering, OAuth controller + fallback
│   ├── gmail-sync.js      # browser Gmail acquisition/classification
│   ├── logo.svg
│   ├── i18n/              # quick starts (12 languages)
│   ├── ARCHITECTURE.md
│   ├── AUTOMATION.md
│   ├── CASE_STUDY.md
│   ├── SECURITY.md
│   ├── GOOGLE_SETUP.md
│   └── USE_CASES.md
├── .github/workflows/ci.yml
└── LICENSE
```

## Data and trust boundaries

The SQLite events table uses account and message ID as a compound primary key. It holds message metadata, inferred status, job ID, thread and a parsed interview appointment (when unique). The classifier uses transparent regular expressions with a review category for uncertain messages. Raw mail is parsed in memory; credentials and reports remain outside the repository. Demo CLI uses an in-memory database.

Gmail OAuth is performed in the user's browser; tokens remain local. The loopback server is not an authenticated multi-user service. Do not bind it to a public interface, reverse-proxy it or deploy local private data to GitHub Pages. The static website starts empty or shows fictional records until the user explicitly authorizes Gmail. Browser OAuth uses the Google Identity Services short-lived token model; Gmail REST requests and derived data stay in the local browser session. Native Android uses a distinct OAuth client associated with its package and signing SHA-1 and queries Gmail from the device. Public assets and fixtures contain no private records. Neither Web nor Android relies on the desktop database or a shared Gmail backend. See [Google setup](GOOGLE_SETUP.md) and [security](SECURITY.md).

## React presentation build

`npm ci` and `npm run build` compile the React components using Node.js and Vite into `docs/react-ui.js` (no CDN or runtime Node server). The bundle is checked in so GitHub Pages, the Python launcher and Android WebView consume the same offline-capable UI. OAuth and privacy boundaries are unchanged.

```mermaid
flowchart LR
  G[Gmail read-only API] --> C[Web / native / desktop acquisition]
  J[Private JSON snapshot] --> C
  C --> S[Local controller: normalize, filter, compute]
  S --> R[React KPIs, charts, ledger]
  V[Node / Vite build] --> B[Static React bundle]
  B --> R
  P[GitHub Pages: public assets only] --> B
```

The Orbit design uses a shared responsive stylesheet and React view for desktop, Android and Web. The terminal `status` subcommand aggregates the same local case snapshot without a browser or network connection; machine-readable JSON and plain-text modes are available.
