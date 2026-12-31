# CareerTrace — Erste Schritte

CareerTrace wandelt Bewerbungs-E-Mails in Datensätze, Diagramme und Excel-Berichte um. Die Website kann nach Google-OAuth-Einwilligung direkt auf Gmail zugreifen; Android verwendet die native Google-Autorisierung, Desktop ein privates lokales Register. Alle benötigen einen eigenen OAuth-Client. Für Web und Android siehe [Google-Einrichtung](../GOOGLE_SETUP.md). Die folgenden Befehle gelten für Desktop.

Erstellen Sie gemäß der offiziellen Anleitung einen eigenen Google-Cloud-OAuth-Client des Typs Desktop-App. Aktivieren Sie die Gmail API, fügen Sie bei Bedarf Ihr Konto als Testnutzer hinzu und speichern Sie credentials.json ausschließlich im lokalen Datenverzeichnis, niemals im Repository.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Führen Sie die folgenden Befehle in einer aktivierten virtuellen Umgebung aus. Autorisieren Sie jedes Postfach im Browser. Die Anwendung verwendet gmail.readonly, sendet keine E-Mails und hält Berichte und Tokens lokal.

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

Planen Sie regelmäßige Synchronisierungen erst nach einem erfolgreichen manuellen Durchlauf. Regeln können Nachrichten falsch einordnen; überprüfen Sie Termine und Entscheidungen. Die echte Gmail-Autorisierung wurde noch nicht getestet.

Weitere Informationen: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
