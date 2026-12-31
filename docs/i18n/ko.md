# CareerTrace — 시작하기

로컬 장부가 독일어 및 영어 지원 이메일을 구조화된 기록과 Excel 보고서로 정리합니다. 공개 사이트는 가상 데이터 또는 빈 화면만 제공하며 비공개 대시보드는 사용자의 컴퓨터에서 작동합니다.

공식 안내에 따라 자신의 Google Cloud 프로젝트에서 데스크톱 앱용 OAuth 클라이언트를 생성하세요. Gmail API를 사용 설정하고 필요한 경우 테스트 사용자로 계정을 추가하세요. credentials.json은 저장소가 아닌 로컬 데이터 폴더에 보관하세요.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

활성화된 Python 가상 환경에서 다음 명령을 실행하세요. 브라우저에서 각 사서함에 권한을 부여하세요. 앱은 gmail.readonly만 사용하고 이메일을 발송하지 않으며 보고서와 토큰을 로컬에 저장합니다.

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

수동 동기화에 성공한 후 예약을 설정하세요. 분류 오류가 발생할 수 있으므로 일정과 결과를 확인하세요. 실제 Gmail 인증은 아직 테스트하지 않았습니다.

자세히 보기: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
