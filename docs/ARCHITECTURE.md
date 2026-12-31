# Technical architecture

CareerTrace separates acquisition, parsing, the local data store, and presentation. The hosted demo has no access to the private pipeline.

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
      ExportJSON --> Phone["Android offline viewer (user-mediated transfer)"]
    end
    subgraph Public["GitHub Pages"]
      Fixture["Fictional fixture or empty state"] --> Static["Static dashboard"]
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
├── android/                # Android offline APK source
├── tracker.py             # ingestion, classification, local export
├── dashboard.py           # local dashboard server
├── test_tracker.py        # legacy unit tests
├── test_dashboard.py      # local dashboard tests
├── requirements.txt
├── run.ps1                # Windows setup / CLI
├── scripts/
│   └── sync.sh            # non-interactive local sync
├── docs/
│   ├── index.html         # dashboard
│   ├── dashboard.css
│   ├── dashboard.js
│   ├── logo.svg
│   ├── i18n/              # quick starts (12 languages)
│   ├── ARCHITECTURE.md
│   ├── AUTOMATION.md
│   ├── CASE_STUDY.md
│   ├── SECURITY.md
│   └── USE_CASES.md
├── .github/workflows/ci.yml
└── LICENSE
```

## Data and trust boundaries

The SQLite events table uses account and message ID as a compound primary key. It holds message metadata, inferred status, job ID, thread and a parsed interview appointment (when unique). The classifier uses transparent regular expressions with a review category for uncertain messages. Raw mail is parsed in memory; credentials and reports remain outside the repository. Demo CLI uses an in-memory database.

Gmail OAuth is performed in the user's browser; tokens remain local. The loopback server is not an authenticated multi-user service. Do not bind it to a public interface, reverse-proxy it or deploy local private data to GitHub Pages. The public dashboard is static and must only contain fictional or empty records.
