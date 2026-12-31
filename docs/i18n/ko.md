# CareerTrace — 시작하기

CareerTrace는 지원 이메일을 기록, 차트, Excel 보고서로 변환합니다. 웹은 Google OAuth 동의 후 Gmail에 직접 연결하고 Android는 네이티브 Google 승인을 사용하며 데스크톱은 로컬 기록을 사용합니다. 플랫폼마다 본인의 OAuth 클라이언트가 필요합니다. 웹 및 Android는 [Google 설정 가이드](../GOOGLE_SETUP.md)를 참조하세요. 다음 지침은 데스크톱용입니다.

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
