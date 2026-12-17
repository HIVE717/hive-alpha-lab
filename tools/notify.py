"""Send a Telegram message to Ethan. Usage: python3 tools/notify.py "text"  (or pipe text on stdin).
Reads secrets from ../secrets (never commit them). Learns the chat id from getUpdates the first time."""
import json, sys, urllib.request, urllib.parse, pathlib
S = pathlib.Path(__file__).resolve().parents[2] / "secrets"
tok = (S / "telegram_token.txt").read_text().strip()
def call(m, **p):
    d = urllib.parse.urlencode(p).encode() if p else None
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/{m}", d, timeout=20))
cid_f = S / "telegram_chat_id.txt"
if not cid_f.exists():
    ups = [u for u in call("getUpdates")["result"] if "message" in u]
    if not ups: sys.exit("No chat yet: owner must open t.me/HiveAlphaBot, press START and send a message.")
    cid_f.write_text(str(ups[-1]["message"]["chat"]["id"]) + "\n")
cid = cid_f.read_text().strip()
text = " ".join(sys.argv[1:]) or sys.stdin.read()
for i in range(0, len(text), 4000):
    call("sendMessage", chat_id=cid, text=text[i:i+4000])
print("sent")
