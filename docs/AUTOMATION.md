# Scheduled local synchronization

Authenticate each account interactively first, using the instructions in the [README](../README.md). Run one successful sync yourself before scheduling it. Scheduled runs read existing local tokens, fetch candidate mail, deduplicate stored events and create a new workbook; they do not send mail or update a hosted dashboard.

## Linux / macOS

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tracker.py login --slot 1
bash scripts/sync.sh 2023-01-01
```

For daily local sync edit your own crontab (`crontab -e`) and use absolute paths, replacing the example repository directory with yours:

```cron
0 8 * * * /bin/bash "/home/example/CareerTrace/scripts/sync.sh" 2023-01-01
```

Cron will not run while a sleeping/off computer is unavailable. Use the same user and data directory as the interactive setup. The helper validates its date and refuses to start without an installed virtual environment. It never schedules itself, installs packages, logs message bodies or pushes to a remote.

## Windows Task Scheduler

1. Run `.\run.ps1 demo` in PowerShell, then `.\run.ps1 login --slot 1` and `.\run.ps1 sync --since 2023-01-01`.
2. Open **Task Scheduler** → **Create Task**. Choose the same Windows account that created the tokens. Under **Triggers**, choose a daily time (e.g. 08:00). Under **Actions**, choose **Start a program**.
3. Example (replace with your absolute paths):
   - Program/script: `C:\Users\Example\CareerTrace\.venv\Scripts\python.exe`
   - Add arguments: `"C:\Users\Example\CareerTrace\tracker.py" sync --since 2023-01-01`
   - Start in: `C:\Users\Example\CareerTrace`
4. Configure **If the task is already running: Do not start a new instance**. If desired, enable “Run task as soon as possible after a scheduled start is missed.”
5. Save, run once manually and verify the exit code and fresh workbook in `%LOCALAPPDATA%\CareerTraceData`. Verify subsequent runs in Task History. No administrator access should be needed to run under your own user.

## Maintenance

- Pause/disable the schedule before changing credentials. Reauthorize interactively if Google revokes or expires refresh tokens; never copy them to CI.
- Sync scans the chosen time window on each run. After the initial import, you may shorten the window, but older missed messages will not be imported by that run.
- Each export creates another workbook. Old reports contain private data: keep only those needed, and manage them manually.
- Check failures in the local scheduler; never post CLI logs, account addresses, workbook exports, token JSON or databases publicly.
- Do not use GitHub Actions for private mailbox synchronization. CI is synthetic and separate from user-owned Gmail authorization.
