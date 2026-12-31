# CareerTrace — البدء

<div dir="rtl">

يحوّل السجل المحلي رسائل طلبات التوظيف بالألمانية والإنجليزية إلى سجلات وتقارير Excel. يحتوي الموقع العام على بيانات خيالية فقط أو عرض فارغ، بينما تعمل لوحة المعلومات الخاصة على جهازك.

أنشئ عميل OAuth لتطبيق سطح المكتب في مشروع Google Cloud الخاص بك وفق الدليل الرسمي. فعّل Gmail API وأضف حسابك كمستخدم اختبار عند الحاجة، واحفظ credentials.json في مجلد البيانات المحلي فقط، وليس في المستودع.

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

نفّذ الأوامر التالية داخل بيئة Python الافتراضية المفعلة. فوّض كل صندوق بريد عبر المتصفح. يستخدم التطبيق gmail.readonly ولا يرسل أي رسائل، وتبقى التقارير والرموز المميزة محليًا.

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

جدول المزامنة بعد نجاح التشغيل اليدوي. قد تخطئ قواعد التصنيف؛ تحقق من المواعيد والقرارات. لم يُختبر تفويض Gmail الحقيقي بعد.

المزيد: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)

</div>
