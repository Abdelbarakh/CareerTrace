# CareerTrace — Başlangıç

CareerTrace başvuru e-postalarını kayıtlara, grafiklere ve Excel raporlarına dönüştürür. Web, Google OAuth onayıyla Gmail’e doğrudan bağlanabilir; Android yerel Google yetkilendirmesini, masaüstü özel yerel kayıtları kullanır. Her platform kendi OAuth istemcisini gerektirir. Web ve Android için [Google kurulum rehberi](../GOOGLE_SETUP.md) sayfasına bakın. Aşağıdaki talimatlar masaüstü içindir.

Resmî kılavuza göre kendi Google Cloud projenizde Desktop app türünde OAuth istemcisi oluşturun. Gmail API'yi etkinleştirin, gerekiyorsa hesabınızı test kullanıcısı olarak ekleyin ve credentials.json dosyasını depoda değil yerel veri dizininde saklayın.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

Aşağıdaki komutları etkinleştirilmiş Python sanal ortamında çalıştırın. Her posta kutusuna tarayıcıda izin verin. Uygulama yalnızca gmail.readonly kullanır, e-posta göndermez; raporlar ve belirteçler yerelde kalır.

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

Zamanlamayı başarılı bir manuel eşitlemeden sonra ayarlayın. Kurallar yanlış sınıflandırabilir; tarihleri ve kararları doğrulayın. Gerçek Gmail yetkilendirmesi henüz denenmemiştir.

Daha fazla bilgi: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
