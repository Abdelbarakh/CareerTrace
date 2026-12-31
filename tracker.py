"""Local application mail ledger. No mail write methods."""
from contextlib import closing
import argparse, base64, email, email.policy, email.utils, hashlib, html
import mailbox, os, re, sqlite3, tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo
import xlsxwriter

HOME = Path(os.getenv("LOCALAPPDATA", Path.home())) / "CareerTraceData"
TZ = ZoneInfo("Europe/Berlin")
SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
# Classification is deliberately conservative; treat the result as a suggestion.
WORDS = "Bewerbung Bewerbungsunterlagen Praktikum Werkstudent Masterarbeit Abschlussarbeit Interview Vorstellungsgespräch Bewerbungsgespräch Notenspiegel Zusage Absage application internship thesis assessment jobangebot candidature entretien recrutement"
QUERY = "{" + WORDS + ' "job offer" "thank you for applying" "offer of employment"}'
RULES = [
    ("Absage", r"\babsage\b|nicht (?:weiter )?berücksichtigen|nicht in die engere|leider.{0,80}(?:absagen|nicht weiter)|uns für andere (?:kandidat|bewerb)|not (?:to |be able to )?(?:move forward|proceed|shortlist)|decided to (?:pursue|move forward with) other candidates|regret to inform you.{0,120}(?:unsuccessful|not selected|not proceed)|ne (?:pourrons|pouvons) pas donner suite|candidature n.a pas été retenue"),
    ("Fachliche Zusage", r"fachliche zusage|wir freuen uns.{0,80}(?:ihnen|dir).{0,80}(?:stelle|position) anzubieten|wir möchten (?:ihnen|dir).{0,80}(?:stelle|position) anbieten|(?:pleased|delighted|excited) to offer you|offer you the (?:position|role)|(?:formal )?offer of employment|heureux de vous proposer (?:le poste|un poste)"),
    ("Interview", r"einladung zum (?:vorstellungs|bewerbungs)?gespräch|(?:einladen|einladung).{0,80}(?:vorstellungs|bewerbungs)gespräch|(?:vorstellungs|bewerbungs)gespräch.{0,60}(?:termin|einlad|stattfind|bestätig)|(?:invite|invitation).{0,65}(?:interview|assessment centre)|interview invitation|schedule (?:an|your) interview|interview (?:scheduled|confirmation)|invitation.{0,60}entretien"),
    ("Unterlagen", r"fehlende unterlagen|bitte.{0,90}(?:nachreichen|notenspiegel|hochladen)|(?:senden|schicken|reichen) sie (?:uns )?.{0,60}(?:zeugnis|notenspiegel|unterlagen)|(?:please|kindly).{0,90}(?:provide|send|upload).{0,60}(?:documents|transcript|certificate)|request for additional documents|merci de.{0,60}(?:transmettre|fournir).{0,50}(?:documents|justificatifs)"),
    ("Eingang", r"eingang.{0,30}bewerbung|bewerbung erhalten|thank you for applying|application (?:has been )?received|(?:have|we.ve) received your application|vielen dank für (?:ihre|deine) bewerbung|merci pour votre candidature|avons bien reçu votre candidature"),
]

_ALERT = r"job alerts?|jobs für dich|stellenalarm|jobempfehlung|empfohlene stellen|recommended jobs|new jobs for you|jobs matching your|offres d.emploi pour vous"
_CREDENTIAL = r"verification code|security code|one.time (?:password|code)|login code|(?:password|passwort) (?:reset|zurücksetz|änder)|bestätigungscode|sicherheitscode|anmeldecode|code de vérification|code de connexion"
_QUOTE = r"(?im)^(?:\s*>|On .+ wrote:|Am .+ schrieb(?: .*)?:|From: |Von: |Le .+ a écrit\s*:|[- ]{2,}(?:Original Message|Ursprüngliche Nachricht|Forwarded message)[- ]*|Begin forwarded message:)"
_KEYWORDS = re.compile(r"(?:" + "|".join(WORDS.split()) + r"|job offer|thank you for applying|offer of employment)", re.I)
_STANDALONE_SUBJECT = r"^(?:vorstellungs|bewerbungs)gespräch(?:\s|$|:|-)"
# Store source subject evidence, never message bodies or credential material.
def classify(text):
    # Generic descriptions of a possible future process are not invitations.
    evidence = re.sub(r"(?i)(?:if (?:you are|you.re) selected|if your application (?:is|has been) successful|should you be selected|falls (?:sie|du) (?:ausgewählt|in die engere)|wenn (?:sie|du) (?:ausgewählt|in die engere))[^.!?]*", "", text)
    hits = [label for label, pat in RULES if re.search(pat, evidence, re.I)]
    if not hits or ("Absage" in hits and "Fachliche Zusage" in hits):
        return "Prüfen"
    return hits[0]

def parse(msg, account, mid, stamp, thread=""):
    subject = str(msg.get("Subject", ""))
    if re.search(_ALERT + "|" + _CREDENTIAL + r"|\b(?:OTP|2FA|MFA)\b", subject, re.I):
        return
    part = msg.get_body(preferencelist=("plain", "html"))
    body = ""
    if part:
        try:
            body = part.get_content()
        except (UnicodeError, LookupError):
            body = (part.get_payload(decode=True) or b"").decode(errors="replace")
        if part.get_content_type() == "text/html":
            # Remove quoted HTML before stripping tags, and preserve block lines.
            body = re.split(r"(?i)<blockquote\b|<div[^>]*class=[\"'][^\"']*gmail_quote", body)[0]
            body = re.sub(r"(?is)<(?:script|style)\b[^>]*>.*?</(?:script|style)>", "", body)
            body = re.sub(r"(?i)<(?:br\s*/?|/p|/div|/li)>", "\n", body)
            body = html.unescape(re.sub("<[^>]+>", " ", body))
    fresh = re.split(_QUOTE, body)[0]
    fresh = re.split(r"(?m)^\s*--\s*$", fresh)[0]
    text = " ".join((subject + " " + fresh).split())
    if not _KEYWORDS.search(text) or re.search(_CREDENTIAL, fresh, re.I):
        return
    name, addr = email.utils.parseaddr(str(msg.get("From", "")))
    sender = name or addr.partition("@")[2] or "?"
    status = classify(text)
    # A standalone subject with a concrete appointment remains useful evidence.
    if status == "Prüfen" and re.match(_STANDALONE_SUBJECT, subject, re.I) and re.search(r"\d{1,2}\.\d{1,2}\.\d{4}", subject):
        status = "Interview"
    reply = re.match(r"^(?:(?:Re|AW|Fwd|FW|WG|TR)\s*:)", subject, re.I)
    if addr.lower() == account.lower() or reply:
        # A reply subject may describe an earlier lifecycle stage. Review instead.
        status = "Prüfen"
    match = re.search(r"\b(?:JR_?\d{5,}|MER[0-9A-Z]{7}|REF\d{4,}[A-Z]?|A00\d{6,}|Job[- ]?ID[: #]+[\w-]+)\b", text, re.I)
    job = match[0].upper() if match else ""
    times = set()
    if status == "Interview":
        for date, hour, minute in re.findall(r"(\d{1,2}\.\d{1,2}\.\d{4})[^\d]{0,30}(\d{1,2}):(\d{2})", text):
            try:
                times.add(datetime.strptime(f"{date} {hour}:{minute}", "%d.%m.%Y %H:%M"))
            except ValueError:
                pass
    when = next(iter(times)).isoformat() if len(times) == 1 else ""
    return (account, mid, stamp, sender, subject, job, status, when, thread)

def connect(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS events(account,mid,stamp INTEGER,sender,subject,job,status,appointment,thread,PRIMARY KEY(account,mid))""")
    return db

def ingest(db, event):
    if event:
        db.execute("INSERT OR IGNORE INTO events VALUES(?,?,?,?,?,?,?,?,?)", event)

def gmail(slot, since, db, login=False):
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import AuthorizedSession, Request
    token = HOME / f"account-{slot}.json"
    if login:
        if token.exists():
            raise SystemExit("Slot in use. Choose another number.")
        flow = InstalledAppFlow.from_client_secrets_file(str(HOME / "credentials.json"), [SCOPE])
        creds = flow.run_local_server(host="127.0.0.1", port=0, prompt="select_account consent")
    else:
        creds = Credentials.from_authorized_user_file(str(token))
        if set(creds.scopes or []) != {SCOPE}:
            raise SystemExit("Expected gmail.readonly only")
        if not creds.valid:
            creds.refresh(Request())
    if set(creds.scopes or []) != {SCOPE} or (creds.granted_scopes is not None and set(creds.granted_scopes) != {SCOPE}):
        raise SystemExit("Expected gmail.readonly only")
    api = AuthorizedSession(creds)

    def get(path, **params):
        res = api.get("https://gmail.googleapis.com/gmail/v1/users/me/" + path,
                      params=params, timeout=60)
        res.raise_for_status()
        return res.json()

    account = get("profile")["emailAddress"]
    if login:
        # Explicit permissions even when called outside CLI.
        fd = os.open(token, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf8") as f:
            f.write(creds.to_json())
        print("Connected", account)
        return
    page = None
    while True:
        batch = get("messages", q=f"after:{since-1} -in:drafts " + QUERY,
                    maxResults=500, pageToken=page)
        for ref in batch.get("messages", []):
            mid = ref["id"]
            if db.execute("SELECT 1 FROM events WHERE account=? AND mid=?", (account, mid)).fetchone():
                continue
            obj = get("messages/" + mid, format="raw")
            msg = email.message_from_bytes(base64.urlsafe_b64decode(obj["raw"] + "=" * (-len(obj["raw"]) % 4)), policy=email.policy.default)
            ingest(db, parse(msg, account, mid, int(obj["internalDate"])//1000, obj["threadId"]))
            db.commit()
        page = batch.get("nextPageToken")
        if not page:
            break

def offline(path, since, db):
    account = "MBOX:" + path.stem
    with closing(mailbox.mbox(str(path), create=False, factory=lambda f: f.read())) as source:
        for raw in source:
            msg = email.message_from_bytes(raw, policy=email.policy.default)
            try:
                date = email.utils.parsedate_to_datetime(str(msg["Date"]))
                stamp = int((date if date.tzinfo else date.replace(tzinfo=timezone.utc)).timestamp())
            except (TypeError, ValueError, OverflowError):
                stamp = 0
            if not stamp or stamp >= since:
                key = hashlib.sha256(raw).hexdigest()
                ingest(db, parse(msg, account, key, stamp))
    db.commit()

def report(db, folder):
    records = list(db.execute("SELECT * FROM events ORDER BY stamp,mid"))
    with tempfile.NamedTemporaryFile(dir=folder, prefix=datetime.now().strftime("Tracker-%Y%m%d-%H%M%S-"),suffix=".xlsx",delete=False) as tmp:
        path = Path(tmp.name)
    with xlsxwriter.Workbook(str(path), {"strings_to_formulas":False,"strings_to_urls":False}) as book:
        head = book.add_format({"bg_color":"#133752","font_color":"white","bold":True})
        datefmt = book.add_format({"num_format":"dd.mm.yyyy hh:mm"})
        body = book.add_format({"text_wrap":True,"valign":"vcenter"})
        groups = {}
        for r in records:
            groups.setdefault((r[0],r[5] or r[8] or r[1]),[]).append(r)
        current, review = [], []
        for history in groups.values():
            known = [r for r in history if r[6] != "Prüfen"]
            latest = (known or history)[-1]
            current.append(latest)
            if not latest[5] or len({r[6] for r in history} & {"Absage","Fachliche Zusage"})>1:
                review.extend(history)
            else:
                review.extend(r for r in history if r[6]=="Prüfen" or not r[2] or (r[6]=="Interview" and not r[7]))
        interviews = sorted((r for r in records if r[6]=="Interview"),key=lambda r:r[7] or "z")
        for title, items in [("Bewerbungen",sorted(current,key=lambda r:r[2])),("Interview-Termine",interviews),
                             ("Zusagen",[r for r in records if r[6]=="Fachliche Zusage"]),
                             ("Prüfen",sorted(review,key=lambda r:r[2])),("Verlauf",records)]:
            sheet = book.add_worksheet(title)
            sheet.freeze_panes(1,1)
            sheet.write_row(0,0,["Mail · Berlin","Interview · Vorschlag","Status · Vorschlag","Absender","Betreff","Job-ID","Konto","Quelle"],head)
            for col,width in enumerate([21,23,23,31,60,22,33,18]):
                sheet.set_column(col,col,width)
            for i,(acct,mid,stamp,sender,subject,job,status,when,thread) in enumerate(items,1):
                sheet.set_row(i,44)
                if stamp:
                    sheet.write_datetime(i,0,datetime.fromtimestamp(stamp,TZ).replace(tzinfo=None),datefmt)
                if when:
                    sheet.write_datetime(i,1,datetime.fromisoformat(when),datefmt)
                sheet.write_row(i,2,[status,sender,subject,job,acct],body)
                if thread:
                    sheet.write_url(i,7,"https://mail.google.com/mail/u/?authuser="+quote(acct)+"#all/"+mid,string="Gmail")
                else:
                    sheet.write_string(i,7,mid[:14])
            sheet.autofilter(0,0,max(1,len(items)),7)
    return path

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command",choices=["demo","login","sync","mbox","export"])
    parser.add_argument("--slot",type=int,default=1)
    parser.add_argument("--file",type=Path)
    parser.add_argument("--since",default="2023-01-01")
    a=parser.parse_args(argv)
    os.umask(0o077)
    HOME.mkdir(mode=0o700,parents=True,exist_ok=True)
    since=int(datetime.strptime(a.since,"%Y-%m-%d").replace(tzinfo=TZ).timestamp())
    db=connect(":memory:" if a.command=="demo" else HOME/"events.sqlite")
    if a.command=="login":
        return gmail(a.slot,since,db,True)
    if a.command=="demo":
        for i,text in enumerate(["Bewerbung erhalten JR123456","Einladung zum Vorstellungsgespräch JR123456 15.01.2027 um 11:00","Fachliche Zusage JR123456","Bewerbung prüfen"]):
            msg=email.message_from_string("From: Example <hr@example.org>\nSubject: "+text+"\n\n",policy=email.policy.default)
            ingest(db,parse(msg,"demo",str(i),since+i*86400))
    if a.command=="sync":
        tokens=list(HOME.glob("account-*.json"))
        if not tokens:
            parser.error("Run login first")
        for token in tokens:
            gmail(int(token.stem.split("-",1)[1]),since,db)
    if a.command=="mbox":
        if not a.file or not a.file.is_file():
            parser.error("Supply --file with an existing MBOX")
        offline(a.file,since,db)
    print(report(db,HOME))

if __name__=="__main__":
    main()
