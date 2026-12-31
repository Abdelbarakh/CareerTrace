# CareerTrace — Başlangıç

Yerel kayıt defteri Almanca ve İngilizce iş başvurusu e-postalarını düzenli kayıtlara ve Excel raporlarına dönüştürür. Açık site yalnızca kurgusal veri veya boş görünüm kullanır; özel kontrol paneli bilgisayarınızda çalışır.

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
