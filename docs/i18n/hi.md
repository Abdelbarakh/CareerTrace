# CareerTrace — शुरुआत करें

स्थानीय लेजर जर्मन और अंग्रेज़ी नौकरी आवेदन ईमेल को व्यवस्थित रिकॉर्ड व Excel रिपोर्ट में बदलता है। सार्वजनिक वेबसाइट में केवल काल्पनिक डेटा या खाली दृश्य है; निजी डैशबोर्ड आपके कंप्यूटर पर चलता है।

आधिकारिक निर्देशों के अनुसार अपने Google Cloud प्रोजेक्ट में Desktop app OAuth क्लाइंट बनाएं। Gmail API चालू करें, आवश्यकता होने पर अपना खाता टेस्ट उपयोगकर्ता के रूप में जोड़ें और credentials.json को स्थानीय डेटा फ़ोल्डर में रखें, रिपॉज़िटरी में नहीं।

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

सक्रिय Python वर्चुअल वातावरण से नीचे दिए गए कमांड चलाएं। ब्राउज़र में हर मेलबॉक्स की अनुमति दें। ऐप केवल gmail.readonly का उपयोग करता है, ईमेल नहीं भेजता और रिपोर्ट व टोकन स्थानीय रखता है।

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

मैनुअल सिंक की सफलता के बाद ही शेड्यूल सेट करें। नियम गलत वर्गीकरण कर सकते हैं; तारीखों और निर्णयों की पुष्टि करें। वास्तविक Gmail अनुमति का अभी परीक्षण नहीं हुआ है।

अधिक जानकारी: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
