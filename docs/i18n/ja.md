# CareerTrace — クイックスタート

ローカル台帳はドイツ語と英語の応募メールを構造化された記録と Excel レポートに整理します。公開サイトは架空データまたは空の画面のみを使用し、プライベートダッシュボードは利用者の PC 上で動作します。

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
