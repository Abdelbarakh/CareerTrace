# Security and privacy

- The Gmail integration uses only `gmail.readonly` and HTTP GET; no send or label mutation. The end user owns the OAuth client and authorizes each permitted mailbox interactively.
- OAuth credentials/tokens, MBOX archives, SQLite databases, real exports and logs must never enter source control, screenshots or the public site. Review staged changes before every commit. The ledger contains sender names, subjects and account identifiers and is not encrypted. Restrict its filesystem access and retain only necessary data.
- The local dashboard is intended for loopback only. No public remote hosting, reverse proxies, shared credentials or real mail telemetry. Public GitHub Pages uses empty or synthetic data; all screenshots must use synthetic records.
- To disconnect, revoke the app in your Google account and remove local token files when safe. Removing a token does not erase the existing ledger or reports; manually remove them if desired.
- Verify inferred interview dates and application status manually. Synthetic tests only; actual OAuth and Windows scheduler behavior need validation. Do not use an organizational account without authorization.
- Report security issues privately through GitHub if available; do not attach mailbox material.
