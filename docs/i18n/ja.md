# CareerTrace — クイックスタート

CareerTrace は応募メールを記録、グラフ、Excel レポートに変換します。Web は Google OAuth 同意後に Gmail に直接接続し、Android は Google ネイティブ認可、デスクトップはローカル台帳を使用します。各プラットフォームで独自の OAuth クライアントが必要です。Web と Android の設定は [Google 設定ガイド](../GOOGLE_SETUP.md) を参照してください。以下はデスクトップ用です。

公式ガイドに従い、自分の Google Cloud プロジェクトでデスクトップアプリ用 OAuth クライアントを作成してください。Gmail API を有効にし、必要に応じてテストユーザーを追加します。credentials.json はローカルデータフォルダーに保存し、リポジトリには入れないでください。

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

有効化した Python 仮想環境で以下のコマンドを実行してください。各メールボックスをブラウザーで認可します。アプリは gmail.readonly のみを使用し、メールを送信せず、レポートとトークンをローカルに保存します。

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

手動同期に成功してから定期実行を設定してください。規則による誤分類があり得るため、日程や結果を確認してください。実際の Gmail 認可は未検証です。

詳細: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
