# CareerTrace — Primeiros passos

CareerTrace transforma e-mails de candidaturas em registros, gráficos e relatórios Excel. O site pode conectar diretamente ao Gmail após consentimento OAuth; Android usa autorização nativa do Google e o desktop um registro local privado. Cada plataforma requer seu próprio cliente OAuth. Consulte o [guia Google](../GOOGLE_SETUP.md) para web e Android. As instruções a seguir são para desktop.

Crie seu próprio cliente OAuth para aplicativo de desktop no Google Cloud conforme o guia oficial. Ative Gmail API, adicione sua conta como usuário de teste se necessário e mantenha credentials.json no diretório local de dados, nunca no repositório.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Execute os comandos abaixo em um ambiente virtual ativado. Autorize cada caixa de e-mail no navegador. O aplicativo usa gmail.readonly, não envia e-mails e mantém relatórios e tokens localmente.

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

Agende a sincronização após uma execução manual bem-sucedida. As regras podem classificar mensagens incorretamente; verifique datas e decisões. A autorização real do Gmail ainda não foi testada.

Saiba mais: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
