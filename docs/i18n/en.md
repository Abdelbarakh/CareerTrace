# CareerTrace — Getting started

A local ledger turns German and English application emails into searchable records and Excel reports. The public website uses only fictional data or an empty view; the private dashboard runs on your computer.

Create your own Google Cloud Desktop OAuth client according to the official setup guide. Enable Gmail API, add your account as a test user if needed, and keep credentials.json in the local data directory, never in the repository.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Run the commands below from an activated virtual environment. Authorize each mailbox in your browser. The app uses gmail.readonly, never sends email, and keeps reports and tokens local.

```bash
python -m pip install -r requirements.txt
python tracker.py demo
python tracker.py login --slot 1
python tracker.py sync --since 2023-01-01
python tracker.py export
python dashboard.py
```

MBOX:

```bash
python tracker.py mbox --file "/path/to/personal.mbox" --since 2023-01-01
```

Use your operating system's scheduler only after a successful manual sync. Rules may misclassify messages; verify dates and decisions. Live Gmail authorization has not been tested.

Read more: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
