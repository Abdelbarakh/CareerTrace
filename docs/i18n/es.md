# CareerTrace — Primeros pasos

CareerTrace convierte los correos de candidaturas en registros, gráficos y archivos Excel. La web puede conectarse a Gmail tras el consentimiento OAuth; Android utiliza la autorización nativa de Google y el escritorio un registro local privado. Cada plataforma requiere su propio cliente OAuth. Consulta la [guía de Google](../GOOGLE_SETUP.md) para web y Android. Las instrucciones siguientes son para escritorio.

Crea tu propio cliente OAuth de escritorio en Google Cloud siguiendo la guía oficial. Habilita Gmail API, añade tu cuenta como usuario de prueba si es necesario y guarda credentials.json en el directorio de datos local, nunca en el repositorio.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Ejecuta los comandos en un entorno virtual activado. Autoriza cada buzón en el navegador. La aplicación usa gmail.readonly, no envía correos y mantiene los reportes y tokens localmente.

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

Programa la sincronización tras una ejecución manual correcta. Las reglas pueden clasificar mal los correos; verifica las fechas y decisiones. La autorización real de Gmail aún no se ha probado.

Más información: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
