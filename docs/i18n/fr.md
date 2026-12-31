# CareerTrace — Premiers pas

CareerTrace transforme les e-mails de candidature en dossiers, graphiques et rapports Excel. Le site peut se connecter directement à Gmail après consentement OAuth ; Android utilise l’autorisation Google native et le bureau un registre local privé. Chaque plateforme nécessite votre propre client OAuth. Voir le [guide Google](../GOOGLE_SETUP.md) pour le web et Android. Les instructions suivantes concernent le bureau.

Créez votre propre client OAuth de type application de bureau dans Google Cloud à l'aide du guide officiel. Activez Gmail API, ajoutez votre compte comme utilisateur de test si nécessaire et conservez credentials.json dans le répertoire de données local, jamais dans le dépôt.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Exécutez les commandes suivantes dans un environnement virtuel activé. Autorisez chaque boîte dans le navigateur. L'application utilise gmail.readonly, n'envoie aucun courriel et conserve les rapports et jetons localement.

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

Planifiez la synchronisation après un premier succès manuel. Les règles peuvent commettre des erreurs ; vérifiez les dates et décisions. L'autorisation Gmail réelle n'a pas encore été testée.

En savoir plus: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
