"""Send a Telegram message or photo to Ethan.
usage: python3 tools/notify.py "text"            (or pipe text on stdin)
       python3 tools/notify.py --photo chart.png [--caption "text"]   (Telegram sendPhoto; caption max 1024 chars)
Reads secrets from ../secrets (never commit or print them). Learns the chat id from getUpdates the first time."""
import json, sys, uuid, urllib.request, urllib.parse, pathlib, datetime
OUTBOX = pathlib.Path(__file__).resolve().parents[1] / "research" / "outbox.md"
def log_out(kind, text):
    """Append every SENT message / photo caption to research/outbox.md (owner request 2026-12-18). Text only; never secrets."""
    try:
        from zoneinfo import ZoneInfo; now = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M PT")
    except Exception:
        now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    new = not OUTBOX.exists()
    with open(OUTBOX, "a", encoding="utf-8") as f:
        if new: f.write("# Telegram outbox — every message HIVE Alpha sent to Ethan (written by tools/notify.py)\n\n")
        f.write(f"## {now} — {kind}\n\n{text.strip()}\n\n")
S = pathlib.Path(__file__).resolve().parents[2] / "secrets"
tok = (S / "telegram_token.txt").read_text().strip()
def call(m, **p):
    d = urllib.parse.urlencode(p).encode() if p else None
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/{m}", d, timeout=20))
def send_photo(cid, path, caption=""):
    b = uuid.uuid4().hex; p = pathlib.Path(path); parts = []
    for k, v in [("chat_id", cid), ("caption", caption[:1024])]:
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="{p.name}"\r\nContent-Type: image/png\r\n\r\n'.encode()
                 + p.read_bytes() + f'\r\n--{b}--\r\n'.encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendPhoto", data=b"".join(parts),
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    return json.load(urllib.request.urlopen(req, timeout=60))
cid_f = S / "telegram_chat_id.txt"
if not cid_f.exists():
    ups = [u for u in call("getUpdates")["result"] if "message" in u]
    if not ups: sys.exit("No chat yet: owner must open t.me/HiveAlphaBot, press START and send a message.")
    cid_f.write_text(str(ups[-1]["message"]["chat"]["id"]) + "\n")
cid = cid_f.read_text().strip()
a = sys.argv[1:]
if a and a[0] == "--photo":
    cap = a[a.index("--caption")+1] if "--caption" in a else ""
    r = send_photo(cid, a[1], cap); print("sent photo" if r.get("ok") else "failed: " + str(r.get("description")))
    if r.get("ok"): log_out(f"photo {pathlib.Path(a[1]).name}", cap or "(no caption)")
    sys.exit(0)
text = " ".join(a) or sys.stdin.read()
for i in range(0, len(text), 4000):
    call("sendMessage", chat_id=cid, text=text[i:i+4000])
log_out("message", text)
print("sent")
