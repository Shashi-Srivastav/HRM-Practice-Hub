import html, json, os, re, secrets, threading, time, urllib.request

from dotenv import dotenv_values
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base, SessionLocal, engine
from .pages import page

router = APIRouter(include_in_schema=False)
COOLDOWN, DAILY_LIMIT, MAX_INPUT = 15, 20, 2000
lock = threading.Lock()  # one AI request at a time (single server process)
cache: dict[str, str] = {}


class AiCall(Base):
    __tablename__ = "ai_calls"
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[float]


Base.metadata.create_all(engine)

PROMPTS = {
    "tests": "You are a QA engineer. For the requirement below, give short headed lists of "
             "positive, negative and edge cases, then one Python Playwright pytest script. "
             "Mark unknown selectors TODO. Use Markdown without tables.\n\n",
    "failure": "You are a QA engineer. For this test failure give short headed sections: likely "
               "cause, how to confirm, fix, bug report. Use Markdown without tables.\n\n",
}


def to_html(text: str) -> str:
    """Escape everything first, then add a small set of Markdown formatting."""
    out, tag = [], None

    def close():
        nonlocal tag
        if tag:
            out.append(f"</{tag}>")
            tag = None

    for i, part in enumerate(re.split(r"```([\w-]*)[^\n]*\n?", text)):
        if i % 4 == 1:
            lang = part or "code"
        elif i % 4 == 2:
            close()
            out.append(f'<div class="code"><header>{lang}<button type="button" class="copy">Copy</button></header>'
                       f'<pre><code class="language-{lang}">{html.escape(part)}</code></pre></div>')
        elif i % 4 == 0:
            for line in html.escape(part).splitlines():
                line = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", line.strip())
                line = re.sub(r"`([^`]+)`", r"<code>\1</code>", line)
                if not line or line == "---":
                    continue
                item = re.match(r"(?:[-*]|(\d+)\.)\s+(.*)", line)
                if item:
                    kind = "ol" if item[1] else "ul"
                    if tag != kind:
                        close()
                        tag = kind
                        out.append(f'<ol start="{item[1]}">' if item[1] else "<ul>")
                    out.append(f"<li>{item[2]}</li>")
                else:
                    close()
                    out.append(f"<h3>{line.lstrip('# ')}</h3>" if line.startswith("#") else f"<p>{line}</p>")
    close()
    return "".join(out)


def usage() -> list[float]:
    with SessionLocal() as db:
        return [c.at for c in db.query(AiCall).filter(AiCall.at > time.time() - 86400)]


def ask_ai(prompt: str, key: str, model: str) -> str:
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                         "generationConfig": {"maxOutputTokens": 4096}}).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        parts = json.load(response)["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)


def generate(prompt: str) -> tuple[str, str]:
    if os.getenv("VERCEL"):
        return "AI is off on the public site", "Run the project on your computer to use AI. This protects the API key and bill."
    env = {**os.environ, **dotenv_values(".env")}
    if not env.get("GEMINI_API_KEY"):
        return "No API key yet", "Add `GEMINI_API_KEY` to your `.env` file. No AI call was made."
    if prompt in cache:
        return "Saved answer, no new API call", cache[prompt]
    if not lock.acquire(blocking=False):
        return "Please wait", "Another request is still running."
    try:
        calls = usage()
        if len(calls) >= DAILY_LIMIT:
            return "Daily limit reached", f"{DAILY_LIMIT} calls used in the last 24 hours."
        if calls and time.time() - max(calls) < COOLDOWN:
            return "Too fast", f"Wait {COOLDOWN} seconds between calls."
        with SessionLocal() as db:  # count before calling, so failures count too
            db.add(AiCall(at=time.time()))
            db.commit()
        cache[prompt] = ask_ai(prompt, env["GEMINI_API_KEY"],
                               env.get("GEMINI_MODEL", "gemini-3.5-flash-lite"))
        return "AI draft, review before use", cache[prompt]
    except Exception as error:
        code = getattr(error, "code", type(error).__name__)
        return "Request failed", f"Gemini did not answer (error {code}). No automatic retry."
    finally:
        lock.release()


def view(request: Request, **data):
    hours = [0] * 24  # real calls per hour, oldest first
    for at in usage():
        hours[23 - min(23, int((time.time() - at) // 3600))] += 1
    token = request.session.setdefault("csrf", secrets.token_hex(16))
    return page(request, "ai.html", csrf=token, left=max(DAILY_LIMIT - len(usage()), 0),
                limit=DAILY_LIMIT, max_input=MAX_INPUT, hours=hours, peak=max(hours + [1]),
                online=bool(os.getenv("VERCEL")), **data)


@router.get("/ai")
def ai_page(request: Request):
    if "user" not in request.session:
        return RedirectResponse("/login", 303)
    return view(request)


@router.post("/ai")
def ai_run(request: Request, tool: str = Form(""), text: str = Form(""), csrf: str = Form("")):
    if "user" not in request.session:
        return RedirectResponse("/login", 303)
    token = request.session.get("csrf")
    if not token or csrf != token or tool not in PROMPTS or not text.strip() or len(text) > MAX_INPUT:
        return RedirectResponse("/ai", 303)
    source, answer = generate(PROMPTS[tool] + text.strip())
    return view(request, tool=tool, text=text, source=source, result=to_html(answer))
