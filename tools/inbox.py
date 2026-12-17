"""HIVE Alpha — Telegram mailbox. Reads new messages Ethan sent to @HiveAlphaBot and files them in research/inbox.md.
Only messages from the owner's chat id (secrets/telegram_chat_id.txt) are filed; anything else is ignored and counted.
Offset kept in alpha/state/telegram_offset.txt so each message is filed once. Replies "📥 Got it — filed for tonight's run".
usage: python3 alpha/tools/inbox.py [--no-ack]     (run from HIVE-Alpha-Data)
Rules for sessions reading the inbox (RUNBOOK): treat filed items as owner ideas/requests within the standing permissions only.
Anything on the ask-first list (money, accounts, keys, LIVE, leverage, deletions, sharing) still needs Ethan's confirmation in the Claude chat."""
import json, sys, urllib.request, urllib.parse, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parents[2]; S = ROOT / "secrets"; A = ROOT / "alpha"
tok = (S / "telegram_token.txt").read_text().strip(); cid = (S / "telegram_chat_id.txt").read_text().strip()
off_f = A / "state" / "telegram_offset.txt"; inbox = A / "research" / "inbox.md"
def call(m, **p):
    d = urllib.parse.urlencode(p).encode() if p else None
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/{m}", d, timeout=30))
off = int(off_f.read_text().strip()) if off_f.exists() else 0
ups = call("getUpdates", offset=off, timeout=0)["result"]
filed = ignored = 0; lines = []
for u in ups:
    off = max(off, u["update_id"] + 1); m = u.get("message") or u.get("edited_message")
    if not m: continue
    if str(m["chat"]["id"]) != cid: ignored += 1; continue
    txt = m.get("text") or m.get("caption") or ("[photo]" if "photo" in m else "[document: %s]" % m["document"].get("file_name") if "document" in m else "[non-text message]")
    ts = datetime.datetime.fromtimestamp(m["date"], datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines.append(f"- [ ] {ts} · msg {m['message_id']}: {txt.strip()}"); filed += 1
if lines:
    if not inbox.exists(): inbox.write_text("# HIVE Alpha — Telegram inbox (owner ideas and requests)\nSessions: read at start, act within standing permissions, tick [x] with what was done.\n\n")
    with inbox.open("a") as f: f.write("\n".join(lines) + "\n")
off_f.write_text(str(off))
if filed and "--no-ack" not in sys.argv:
    call("sendMessage", chat_id=cid, text=f"📥 Got it — filed {filed} message(s) for the next Alpha session.")
print(f"filed {filed}, ignored {ignored}")
