import unittest, tempfile, zipfile
from tracker import *

def event(s,mid="1"):
    return parse(email.message_from_string("From: HR <hr@example.org>\nSubject: "+s+"\n\n",policy=email.policy.default),"demo",mid,1234567890)

class Tests(unittest.TestCase):
    def test_conflict(self):
        self.assertEqual(event("Bewerbung Absage und fachliche Zusage")[6],"Prüfen")
    def test_datetime(self):
        self.assertEqual(event("Vorstellungsgespräch 14.01.2027 um 11:00")[7],"2027-01-14T11:00:00")
    def test_unrelated(self):
        self.assertIsNone(event("Your order arrived"))
    def test_archive(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"sample.mbox"
            p.write_bytes(b"From test@example.org Mon Jan 01 00:00:00 2024\nDate: Mon, 01 Jan 2024 00:00:00 +0000\nSubject: Application received\n\nThank you for applying\n")
            raw=p.read_bytes()
            db=connect(":memory:")
            offline(p,1800000000,db)
            self.assertEqual(db.execute("select count(*) from events").fetchone()[0],0)
            for _ in range(2):
                offline(p,0,db)
            self.assertEqual(db.execute("select count(*) from events").fetchone()[0],1)
            self.assertEqual(raw,p.read_bytes())
    def test_export(self):
        with tempfile.TemporaryDirectory() as t:
            db=connect(":memory:")
            ingest(db,event("=1+1 Bewerbung"))
            a=report(db,t)
            before=a.read_bytes()
            self.assertNotEqual(a,report(db,t))
            self.assertEqual(before,a.read_bytes())
            with zipfile.ZipFile(a) as z:
                self.assertNotIn(b"<f>",z.read("xl/worksheets/sheet1.xml"))
    def test_offer(self):
        self.assertEqual(event("Fachliche Zusage JR123456")[5:7],("JR123456","Fachliche Zusage"))
    def test_ambiguous_time(self):
        self.assertFalse(event("Vorstellungsgespräch 14.01.2027 11:00 oder 15.01.2027 12:00")[7])

def message(subject, body="", sender="HR <hr@example.org>", html_body=False):
    msg = email.message.EmailMessage()
    msg["From"] = sender
    msg["Subject"] = subject
    msg.set_content(body, subtype="html" if html_body else "plain")
    return parse(msg, "candidate@example.org", "synthetic-1", 1234567890, "thread-demo")

class ClassificationSafetyTests(unittest.TestCase):
    def test_explicit_multilingual_statuses(self):
        for subject, body, expected in [
            ("Bewerbung JR123456", "Wir haben Ihre Bewerbung erhalten.", "Eingang"),
            ("Internship application", "Thank you for applying.", "Eingang"),
            ("Application update", "We have decided to move forward with other candidates.", "Absage"),
            ("Bewerbung", "Leider können wir Sie nicht weiter berücksichtigen.", "Absage"),
            ("Application update", "We are delighted to offer you the role.", "Fachliche Zusage"),
            ("Application", "Could you please upload your transcript?", "Unterlagen"),
            ("Bewerbung", "Bitte reichen Sie Ihren Notenspiegel nach.", "Unterlagen"),
            ("Application", "We invite you to an interview.", "Interview"),
            ("Votre candidature", "Merci pour votre candidature.", "Eingang"),
            ("Votre candidature", "Nous ne pouvons pas donner suite.", "Absage"),
        ]:
            with self.subTest(subject=subject, body=body):
                self.assertEqual(message(subject, body)[6], expected)

    def test_job_alerts_excluded(self):
        for subject in ("Job alert: Internship", "Recommended jobs: Internship", "Jobempfehlungen: Werkstudent"):
            self.assertIsNone(message(subject, "Submit your application now."))

    def test_conditional_and_generic_not_interview(self):
        self.assertEqual(message("Application received", "If you are selected, we invite you to an interview.")[6], "Eingang")
        self.assertEqual(message("Bewerbung", "Weitere Informationen zum Vorstellungsgespräch folgen.")[6], "Prüfen")
        self.assertEqual(message("Application", "Interview preparation information is available.")[6], "Prüfen")

    def test_conflicting_decision_requires_review(self):
        self.assertEqual(message("Application", "We are pleased to offer you the role. We have decided to move forward with other candidates.")[6], "Prüfen")

    def test_quoted_and_forwarded_evidence(self):
        self.assertEqual(message("Application", "Thank you for applying.\n\nOn Monday someone wrote:\nWe are pleased to offer you the role.")[6], "Eingang")
        self.assertEqual(message("AW: Einladung zum Vorstellungsgespräch", "Danke!")[6], "Prüfen")
        self.assertEqual(message("Application", "<p>Thank you for applying.</p><blockquote>We are pleased to offer you the role.</blockquote>", html_body=True)[6], "Eingang")
        self.assertEqual(message("Application", "<div>Thank you for applying.</div><div class='gmail_quote'>We are pleased to offer you the role.</div>", html_body=True)[6], "Eingang")

    def test_credential_messages_and_body_not_persisted(self):
        self.assertIsNone(message("Application verification code 123456", "Use this code to continue."))
        self.assertIsNone(message("Bewerbung", "Your one-time password is 123456."))
        self.assertIsNone(message("Bewerbung OTP 123456", "Please continue."))
        db = connect(":memory:")
        ingest(db, message("Application received", "Thank you for applying. This_private_body_is_not_stored."))
        self.assertNotIn("This_private_body_is_not_stored", repr(list(db.execute("SELECT * FROM events"))))
        self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone()[0], 1)

    def test_deduplication_by_account_and_message(self):
        db = connect(":memory:")
        e = message("Application received", "Thank you for applying.")
        ingest(db, e)
        ingest(db, e)
        ingest(db, ("another@example.org",) + e[1:])
        self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone()[0], 2)

    def test_invalid_and_multiple_appointment_dates(self):
        self.assertEqual(message("Einladung zum Vorstellungsgespräch", "Termin: 31.02.2027 um 10:00")[7], "")
        self.assertEqual(message("Interview invitation", "Possible dates: 01.03.2027 10:00 or 02.03.2027 11:00")[7], "")
        self.assertEqual(message("Application received", "Date 01.03.2027 10:00")[7], "")

    def test_outgoing_application_is_reviewed_not_confirmed(self):
        self.assertEqual(message("Bewerbung als Werkstudent", "Anbei meine Bewerbungsunterlagen.", sender="Candidate <candidate@example.org>")[6], "Prüfen")
