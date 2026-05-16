import os, sys
from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv()
MODEL = "claude-sonnet-4-20250514"

def claude(prompt, system="", max_tokens=2000, tools=None, messages=None):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY (copy .env.example to .env).")
    c = Anthropic(api_key=key)
    kw = dict(model=MODEL, max_tokens=max_tokens,
              messages=messages or [{"role": "user", "content": prompt}])
    if system: kw["system"] = system
    if tools: kw["tools"] = tools
    r = c.messages.create(**kw)
    if tools: return r
    return "".join(b.text for b in r.content if b.type == "text")



import hashlib, json, os, re, smtplib, requests
from email.mime.text import MIMEText

STATE = "snapshots.json"

def _text(url):
    r = requests.get(url, timeout=20, headers={"User-Agent": "ci-agent"})
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[:8000]

def _email(subject, body):
    host = os.environ.get("SMTP_HOST")
    if not host:
        print("[email skipped: SMTP not configured]\n" + body); return
    msg = MIMEText(body)
    msg["Subject"], msg["From"] = subject, os.environ["SMTP_USER"]
    msg["To"] = os.environ["ALERT_TO"]
    with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", 587))) as s:
        s.starttls(); s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)

def monitor(urls):
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    for u in urls:
        cur = _text(u); h = hashlib.sha256(cur.encode()).hexdigest()
        if state.get(u, {}).get("hash") == h:
            print(f"[no change] {u}"); continue
        if u in state:
            diff = claude(f"Summarize what changed for {u}.\nOLD:\n"
                          f"{state[u]['text'][:3000]}\nNEW:\n{cur[:3000]}")
            _email(f"Competitor change: {u}", diff)
            print(f"[CHANGED] {u}\n{diff}")
        state[u] = {"hash": h, "text": cur}
    json.dump(state, open(STATE, "w"))

if __name__ == "__main__":
    monitor(sys.argv[1:] or ["https://example.com"])
