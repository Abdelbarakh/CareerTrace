# CareerTrace — 快速开始

本地台账将德语和英语求职邮件整理为结构化记录及 Excel 报表。公开网站只使用虚构数据或空白视图；私人仪表板在您的电脑上运行。

按照官方指南，在自己的 Google Cloud 项目中创建桌面应用 OAuth 客户端。启用 Gmail API，必要时添加测试用户，并将 credentials.json 保存在本地数据目录，不要上传到代码仓库。

[Google OAuth / Gmail API](https://developers.google.com/workspace/gmail/api/quickstart/python)

在已激活的 Python 虚拟环境中运行下列命令。在浏览器中授权各邮箱。应用只使用 gmail.readonly，不发送邮件，报表和令牌均保存在本地。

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

手动同步成功后再配置定时任务。规则可能误判，请核实日期及录用结果。真实 Gmail 授权尚未测试。

更多信息: [README](../../README.md) · [Automation](../AUTOMATION.md) · [Architecture](../ARCHITECTURE.md) · [Security](../SECURITY.md)
