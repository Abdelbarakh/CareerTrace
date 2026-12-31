# CareerTrace — Per iniziare

CareerTrace converte le e-mail di candidatura in registri, grafici e report Excel. Il sito può collegarsi direttamente a Gmail dopo il consenso OAuth; Android usa l’autorizzazione Google nativa e il desktop un registro locale privato. Ogni piattaforma richiede un client OAuth personale. Per web e Android consulta la [guida Google](../GOOGLE_SETUP.md). Le istruzioni seguenti sono per desktop.

Crea un tuo client OAuth di tipo applicazione desktop in Google Cloud seguendo la guida ufficiale. Abilita Gmail API, aggiungi il tuo account come utente di test se necessario e conserva credentials.json nella cartella dati locale, mai nel repository.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Esegui i seguenti comandi in un ambiente virtuale Python attivato. Autorizza ogni casella via browser. L'app usa soltanto gmail.readonly, non invia email e conserva report e token localmente.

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

Pianifica la sincronizzazione dopo un'esecuzione manuale riuscita. Le regole possono classificare male i messaggi; verifica date e decisioni. L'autorizzazione Gmail reale non è ancora stata testata.

Ulteriori informazioni: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
