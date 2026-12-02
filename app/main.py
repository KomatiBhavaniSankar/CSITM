import hashlib, json, logging, os, re, secrets, smtplib, socket, ssl, threading, time, urllib.request, uuid
from email.message import EmailMessage
from datetime import date, datetime, timedelta
from urllib.parse import quote_plus
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from . import content as C
from . import storage as S
from .content import BASE, DATA, NAV, PAGE_KEYS, classify, load, save, today
from .richtext import remove_image, rewrite_srcs, sanitize, to_text
from markupsafe import Markup

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("csitm.admin")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
ADMIN_JSON = DATA / "admins.json"          # secondary admins added from the admin panel: ["a@x.com", "b@y.com"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ADMINS_LOCK = threading.Lock()
SMTP_HOST = os.getenv("ALERT_SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("ALERT_SMTP_PORT", "587"))
SMTP_USER = os.getenv("ALERT_SMTP_USER", "")
SMTP_PASSWORD = os.getenv("ALERT_SMTP_PASSWORD", "").replace(" ", "")
MAIL_FROM = os.getenv("ALERT_MAIL_FROM", "") or SMTP_USER   # verified sender (needed for Brevo etc.)
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")              # optional: send over HTTPS (port 443) instead of SMTP
OTP_TTL = int(os.getenv("OTP_TTL_MINUTES", "10")) * 60
OTP_MAX_TRIES = 5
RESEND_GAP = 60  # seconds between login emails for one address
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "8"))

if SECRET_KEY == "dev-secret-change-me":
    log.warning("SECRET_KEY is not set: using an insecure development key")

STORE = S.from_env(DATA)

app = FastAPI(title="CSITM IIMB", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="strict",
                   https_only=os.getenv("HTTPS_ONLY", "0") == "1", max_age=8 * 3600)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
if STORE.kind == "local":
    app.mount("/uploads", StaticFiles(directory=STORE.root), name="uploads")

templates = Jinja2Templates(directory=BASE / "templates")
templates.env.filters.update({
    "pretty": lambda s: datetime.strptime(s, "%Y-%m-%d").strftime("%d %b %Y") if s else "",
    "drange": C.date_range,
    "dparts": C.date_parts,
    "dblock": C.date_block,
    "dlabel": C.date_label,
    "rdate": C.research_date,
    "slug": C.slugify,
    "initials": lambda n: "".join(w[0] for w in (n or "").split()[:2]).upper(),
    "media": lambda ref: S.url_for_ref(STORE, ref),
    "blocks": C.body_blocks,
    "focus_cols": C.focus_columns,
    "tel": C.tel_href,
    "safe_url": C.safe_url,
    "event_link": C.event_link,
    "research_link": C.research_link,
    # sanitised rich text with /uploads/ image sources pointed at local disk or S3
    "rich": lambda h: Markup(rewrite_srcs(sanitize(h or ""), lambda ref: S.url_for_ref(STORE, ref))),
    "plain": to_text,
})


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if request.url.path.startswith("/uploads/"):
        # uploaded files (SVG included) can never run script on this origin
        resp.headers["Content-Security-Policy"] = "default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'; sandbox"
    elif request.url.path.startswith("/iimbcsitmpanel"):
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Cache-Control", "no-store")
    return resp


def media_files() -> list:
    try:
        return STORE.list()
    except Exception:
        log.exception("Could not list images in %s", STORE.describe())
        return []


def render(request: Request, name: str, status_code: int = 200, **kw):
    db = load()
    if name.startswith("admin/"):                       # badge on "Events" in the admin sidebar
        ev = classify(db["events"])
        kw.setdefault("adm_upcoming", len(ev["present"]) + len(ev["upcoming"]))
    ctx = {"site": db["site"], "nav": NAV, "year": today().year, "path": request.url.path,
           "saved": request.query_params.get("saved"), "storage": STORE,
           "is_main": is_main_admin(request.session.get("email", "")) if "session" in request.scope else False, **kw}
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)


@app.exception_handler(StarletteHTTPException)
async def not_found(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404 and not request.url.path.startswith(("/iimbcsitmpanel", "/api", "/static", "/uploads")):
        return render(request, "404.html", status_code=404)
    return await http_exception_handler(request, exc)


# ---------- public site ----------
@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"ok": True, "storage": STORE.kind}


@app.get("/")
def home(request: Request):
    db = load()
    return render(request, "home.html", page=db["pages"]["home"], ev=C.home_events(db))


def public_page(request: Request, key: str):
    return render(request, "page.html", page=load()["pages"][key], label=PAGE_KEYS[key])


@app.get("/about")
def about(request: Request): return public_page(request, "about")


@app.get("/research")
def research(request: Request, category: str = ""):
    db = load()
    items = C.research_sorted(db["research"])
    order = {c: i for i, c in enumerate(C.RESEARCH_CATEGORIES)}
    cats = sorted(dict.fromkeys(r.get("category") or "Project" for r in items), key=lambda c: order.get(c, 99))
    shown = [r for r in items if not category or (r.get("category") or "Project") == category]
    return render(request, "research.html", page=db["pages"]["research"], label=PAGE_KEYS["research"],
                  items=shown, categories=cats, category=category if category in cats else "", total=len(items))


@app.get("/research/{slug}")
def research_detail(request: Request, slug: str):
    items = load()["research"]
    r = next((x for x in items if x.get("slug") == slug), None)
    if not r:
        raise HTTPException(404)
    others = [x for x in C.research_sorted(items) if x["id"] != r["id"]]
    related = ([x for x in others if x.get("category") == r.get("category")] + [x for x in others if x.get("category") != r.get("category")])[:3]
    return render(request, "research_detail.html", r=r, related=related)


@app.get("/faculty-support")
def support(request: Request): return public_page(request, "support")


@app.get("/events")
def events(request: Request, type: str = ""):
    db = load()
    ev = classify(db["events"])
    types = [t for t in C.EVENT_TYPES if any(e.get("type") == t for e in ev["past"])]
    types += sorted({e["type"] for e in ev["past"] if e.get("type") and e["type"] not in types})
    kind = type if type in types else ""
    past = [e for e in ev["past"] if not kind or e.get("type") == kind]
    years = []                                          # past events grouped by year, newest first
    for e in past:
        y = e["date"][:4]
        if not years or years[-1][0] != y:
            years.append((y, []))
        years[-1][1].append(e)
    return render(request, "events.html", ev=ev, page=db["pages"]["events"], label=PAGE_KEYS["events"],
                  past_years=years, past_count=len(past), types=types, kind=kind)


def _find_event(slug: str):
    ev = classify(load()["events"])
    for e in ev["present"] + ev["upcoming"] + ev["past"]:
        if e.get("slug") == slug:
            return e, ev
    raise HTTPException(404)


def _ics_text(s: str) -> str:
    """Escape text for an iCalendar property value (RFC 5545)."""
    return (s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


@app.get("/events/{slug}.ics")
def event_ics(request: Request, slug: str):
    e, _ = _find_event(slug)
    start, end = date.fromisoformat(e["date"]), date.fromisoformat(e["end_date"] or e["date"])
    if e.get("time") and start == end:
        h, m = (e["time"].split(":") + ["0"])[:2]
        dt = datetime(start.year, start.month, start.day, int(h), int(m))
        when = [f"DTSTART;TZID=Asia/Kolkata:{dt:%Y%m%dT%H%M%S}", f"DTEND;TZID=Asia/Kolkata:{dt + timedelta(hours=2):%Y%m%dT%H%M%S}"]
    else:
        when = [f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{end + timedelta(days=1):%Y%m%d}"]
    base = os.getenv("APP_BASE_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CSITM IIMB//Events//EN", "CALSCALE:GREGORIAN",
             "BEGIN:VEVENT", f"UID:{e['id']}@csitm.iimb", f"DTSTAMP:{datetime.utcnow():%Y%m%dT%H%M%SZ}", *when,
             f"SUMMARY:{_ics_text(e['title'])}", f"LOCATION:{_ics_text(e.get('venue', ''))}",
             f"DESCRIPTION:{_ics_text(e.get('description') or to_text(e.get('body', ''))[:900])}",
             f"URL:{base}{C.event_link(e)}", "END:VEVENT", "END:VCALENDAR"]
    return Response("\r\n".join(lines) + "\r\n", media_type="text/calendar",
                    headers={"Content-Disposition": f'attachment; filename="{e["slug"][:60]}.ics"'})


@app.get("/events/{slug}")
def event_detail(request: Request, slug: str):
    e, ev = _find_event(slug)
    pool = [x for x in ev["present"] + ev["upcoming"] if x["id"] != e["id"]]
    if len(pool) < 3:
        pool += [x for x in ev["past"] if x["id"] != e["id"]][:3 - len(pool)]
    return render(request, "event_detail.html", e=e, more=pool[:3])


@app.get("/search")
def search_page(request: Request, q: str = ""):
    q = q.strip()[:100]
    return render(request, "search.html", q=q, results=C.search(load(), q) if q else [])


# Links in the original static design pointed at .html files; keep them working.
LEGACY = {"home.html": "/", "index.html": "/", "about.html": "/about", "research.html": "/research",
          "events.html": "/events", "faculty-support.html": "/faculty-support", "search.html": "/search"}


@app.get("/{legacy}.html", include_in_schema=False)
def legacy_html(request: Request, legacy: str):
    target = LEGACY.get(f"{legacy}.html")
    if not target:
        raise HTTPException(404)
    qs = request.url.query
    return RedirectResponse(target + (f"?{qs}" if qs else ""), status_code=301)


if STORE.kind != "local":
    @app.get("/uploads/{name}", include_in_schema=False)
    def upload_redirect(name: str):
        """Old /uploads/<name> links keep working when images live in S3."""
        return RedirectResponse(STORE.url(Path(name).name), status_code=302)


# ---------- read-only JSON API (same field names as the original front-end script) ----------
@app.get("/api/site")
def api_site():
    return load()["site"]


@app.get("/api/pages/{key}")
def api_page(key: str):
    db = load()
    if key not in db["pages"]:
        raise HTTPException(404)
    return db["pages"][key]


@app.get("/api/events")
def api_events():
    ev = classify(load()["events"])
    return {"today": today().isoformat(),
            "events": [C.api_event(e) for e in ev["present"] + ev["upcoming"] + ev["past"]]}


@app.get("/api/research")
def api_research():
    return {"items": [C.api_research(r) for r in C.research_sorted(load()["research"])]}


@app.get("/api/home")
def api_home():
    db = load()
    h = C.home_events(db)
    return {"page": db["pages"]["home"], "hasUpcoming": h["has_upcoming"],
            "featured": C.api_event(h["featured"]) if h["featured"] else None,
            "upcoming": [C.api_event(e) for e in h["upcoming"]], "recent": h["recent"]}


# ---------- admin ----------
def require_admin(request: Request):
    email = request.session.get("email", "")
    # re-checked on every request, so a removed secondary admin loses access immediately
    if not request.session.get("admin") or email not in allowed_emails():
        request.session.clear()
        raise HTTPException(status_code=303, headers={"Location": "/iimbcsitmpanel"})


def require_main_admin(request: Request):
    require_admin(request)
    if not is_main_admin(request.session.get("email", "")):
        raise HTTPException(status_code=403, detail="Only the main admin can manage admins.")


def back(url: str):
    return RedirectResponse(url, status_code=303)


# --- email + OTP login (no password) ---
PENDING: dict = {}      # sha256(token) -> {email, otp_hash, expires, tries}
LAST_SENT: dict = {}    # email -> timestamp
PENDING_LOCK = threading.Lock()


def _h(value: str) -> str:
    return hashlib.sha256(f"{SECRET_KEY}:{value}".encode()).hexdigest()


def _env_emails() -> list:
    return [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()]


def main_admin_email() -> str:
    """The one main admin: MAIN_ADMIN_EMAIL, or the first address in ADMIN_EMAILS."""
    main = os.getenv("MAIN_ADMIN_EMAIL", "").strip().lower()
    if main:
        return main
    env = _env_emails()
    return env[0] if env else ""


def is_main_admin(email: str) -> bool:
    return bool(email) and email.strip().lower() == main_admin_email()


def secondary_admins() -> list:
    """Secondary admins added from the admin panel (stored in admins.json)."""
    if not ADMIN_JSON.exists():
        return []
    try:
        raw = json.loads(ADMIN_JSON.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        log.warning("admins.json could not be read")
        return []
    out = []
    for e in raw if isinstance(raw, list) else []:
        e = str(e).strip().lower()
        if e and e != main_admin_email() and e not in out:
            out.append(e)
    return out


def _save_secondary(emails: list) -> None:
    tmp = ADMIN_JSON.with_suffix(".tmp")
    tmp.write_text(json.dumps(emails, indent=2), encoding="utf-8")
    tmp.replace(ADMIN_JSON)


def allowed_emails() -> set:
    emails = set(_env_emails()) | set(secondary_admins())
    if main_admin_email():
        emails.add(main_admin_email())
    return emails


def send_login_email(to: str, link: str, otp: str) -> None:
    mins = OTP_TTL // 60
    if os.getenv("DEV_PRINT_OTP") == "1":
        print(f"[DEV] login for {to}: link={link} otp={otp}", flush=True)
    if not BREVO_API_KEY and not (SMTP_USER and SMTP_PASSWORD):
        log.error("Email not configured (set BREVO_API_KEY, or ALERT_SMTP_USER / ALERT_SMTP_PASSWORD); login email not sent")
        return
    msg = EmailMessage()
    msg["Subject"] = "CSITM admin sign-in"
    msg["From"] = f"CSITM Admin <{MAIL_FROM}>"
    msg["To"] = to
    msg.set_content(f"Your CSITM admin one-time code is {otp}\n\nOpen this link and enter the code to sign in:\n{link}\n\n"
                    f"The code and link expire in {mins} minutes. If you did not ask for this, ignore this email.")
    msg.add_alternative(f"""<div style="font-family:Arial,sans-serif;max-width:480px">
<h2 style="color:#0b0b0c">CSITM admin sign-in</h2>
<p>Your one-time code:</p>
<p style="font-size:32px;letter-spacing:6px;font-weight:bold;color:#b12322">{otp}</p>
<p><a href="{link}" style="background:#b12322;color:#fff;padding:10px 18px;border-radius:4px;text-decoration:none">Continue to sign in</a></p>
<p style="color:#555;font-size:13px">The code and link expire in {mins} minutes.
If you did not ask for this, ignore this email.</p></div>""", subtype="html")
    try:
        if BREVO_API_KEY:
            _send_via_brevo_api(msg)
        else:
            _send_via_smtp(msg)
        log.info("Login email sent to %s", to)
    except Exception:
        log.exception("Could not send login email")


class _SMTPv4(smtplib.SMTP):
    """SMTP over IPv4 only: some hosts (e.g. Render) have no IPv6 route -> 'Network is unreachable'."""
    def _get_socket(self, host, port, timeout):
        infos = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
        return socket.create_connection(infos[0][4], timeout, self.source_address)


def _send_via_smtp(msg: EmailMessage) -> None:
    if SMTP_PORT == 465:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20, context=ctx) as srv:
            srv.login(SMTP_USER, SMTP_PASSWORD)
            srv.send_message(msg)
    else:
        with _SMTPv4(SMTP_HOST, SMTP_PORT, timeout=20) as srv:
            srv.starttls(context=ssl.create_default_context())
            srv.login(SMTP_USER, SMTP_PASSWORD)
            srv.send_message(msg)


def _send_via_brevo_api(msg: EmailMessage) -> None:
    body = msg.get_body(preferencelist=("html",))
    text = msg.get_body(preferencelist=("plain",))
    payload = {
        "sender": {"name": "CSITM Admin", "email": MAIL_FROM},
        "to": [{"email": msg["To"]}],
        "subject": msg["Subject"],
        "htmlContent": body.get_content() if body else "",
        "textContent": text.get_content() if text else "",
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode(),
        headers={"api-key": BREVO_API_KEY, "accept": "application/json", "content-type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        r.read()


def _purge() -> None:
    now = time.time()
    for k in [k for k, v in PENDING.items() if v["expires"] < now]:
        del PENDING[k]


@app.get("/iimbcsitmpanel")
def panel_home(request: Request):
    """Signed in -> dashboard; otherwise the email sign-in form (same URL, no /login)."""
    email = request.session.get("email", "")
    if request.session.get("admin") and email in allowed_emails():
        db = load()
        ev = classify(db["events"])
        page_info = {}
        for k in C.SECTION_PAGES:
            n = len(db["pages"][k]["sections"])
            page_info[k] = f"{n} section{'s' if n != 1 else ''}" + (" · banner photo" if db["pages"][k].get("hero_image") else "")
        n = len(db["pages"]["support"].get("people", []))
        page_info["support"] += f" · {n} faculty member{'s' if n != 1 else ''}"
        return render(request, "admin/dashboard.html", counts={k: len(v) for k, v in ev.items()},
                      page_keys=PAGE_KEYS, media_count=len(media_files()), page_info=page_info,
                      next_events=(ev["present"] + ev["upcoming"])[:5],
                      highlights=sum(1 for e in ev["past"] if e.get("highlight")),
                      research_count=len(db["research"]))
    return render(request, "admin/login.html")


@app.post("/iimbcsitmpanel")
def login(request: Request, background: BackgroundTasks, email: str = Form(...)):
    email = email.strip().lower()
    sent = render(request, "admin/login.html", sent=True)   # same reply whether or not the email is allowed
    if email not in allowed_emails():
        return sent
    now = time.time()
    with PENDING_LOCK:
        _purge()
        if now - LAST_SENT.get(email, 0) < RESEND_GAP:
            return sent
        LAST_SENT[email] = now
        for k in [k for k, v in PENDING.items() if v["email"] == email]:
            del PENDING[k]                                  # only the newest link works
        token, otp = secrets.token_urlsafe(32), f"{secrets.randbelow(10**6):06d}"
        PENDING[_h(token)] = {"email": email, "otp_hash": _h(otp), "expires": now + OTP_TTL, "tries": 0}
    base = os.getenv("APP_BASE_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    background.add_task(send_login_email, email, f"{base}/iimbcsitmpanel/verify/{token}", otp)
    return sent


@app.get("/iimbcsitmpanel/verify/{token}")
def verify_form(request: Request, token: str):
    with PENDING_LOCK:
        _purge()
        ok = _h(token) in PENDING
    if not ok:
        return render(request, "admin/login.html", status_code=410,
                      error="This sign-in link has expired or was already used. Request a new one.")
    return render(request, "admin/verify.html", token=token)


@app.post("/iimbcsitmpanel/verify/{token}")
def verify(request: Request, token: str, otp: str = Form(...)):
    key = _h(token)
    with PENDING_LOCK:
        _purge()
        rec = PENDING.get(key)
        if not rec:
            return render(request, "admin/login.html", status_code=410,
                          error="This sign-in link has expired or was already used. Request a new one.")
        rec["tries"] += 1
        if secrets.compare_digest(_h(otp.strip()), rec["otp_hash"]):
            del PENDING[key]
            email = rec["email"]
        else:
            if rec["tries"] >= OTP_MAX_TRIES:
                del PENDING[key]
                return render(request, "admin/login.html", status_code=429,
                              error="Too many wrong attempts. Request a new sign-in email.")
            return render(request, "admin/verify.html", token=token, status_code=401,
                          error="The code is not correct.")
    request.session.clear()
    request.session.update({"admin": True, "email": email})
    return back("/iimbcsitmpanel")


@app.get("/iimbcsitmpanel/logout")
def logout(request: Request):
    request.session.clear()
    return back("/iimbcsitmpanel")


@app.get("/iimbcsitmpanel/admins", dependencies=[Depends(require_main_admin)])
def admins_page(request: Request, error: str = ""):
    env_extra = [e for e in _env_emails() if e != main_admin_email()]
    return render(request, "admin/admins.html", main=main_admin_email(), env_extra=env_extra,
                  secondary=[e for e in secondary_admins() if e not in env_extra], error=error)


@app.post("/iimbcsitmpanel/admins/add", dependencies=[Depends(require_main_admin)])
def admins_add(email: str = Form(...)):
    email = email.strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 254:
        return back("/iimbcsitmpanel/admins?error=Enter+a+valid+email+address.")
    if email in allowed_emails():
        return back("/iimbcsitmpanel/admins?error=That+email+already+has+admin+access.")
    with ADMINS_LOCK:
        _save_secondary(secondary_admins() + [email])
    return back("/iimbcsitmpanel/admins?saved=1")


@app.post("/iimbcsitmpanel/admins/remove", dependencies=[Depends(require_main_admin)])
def admins_remove(email: str = Form(...)):
    email = email.strip().lower()
    with ADMINS_LOCK:
        _save_secondary([e for e in secondary_admins() if e != email])
    with PENDING_LOCK:                                      # cancel any sign-in link already sent to them
        for k in [k for k, v in PENDING.items() if v["email"] == email]:
            del PENDING[k]
    return back("/iimbcsitmpanel/admins?saved=1")


def _ref(value: str) -> str:
    """Only accept image references the media library produced (or nothing)."""
    value = (value or "").strip()
    if value.startswith("/static/assets/") and ".." not in value:
        return value                                   # images that ship with the site
    return value if S.name_from_ref(value) else ""


def _refs(values) -> list:
    out = []
    for v in values:
        r = _ref(str(v))
        if r and r not in out:
            out.append(r)
    return out[:60]


def _rows(form, *names) -> list:
    """Zip repeated form fields (name[]) into a list of dicts."""
    cols = [form.getlist(n) for n in names]
    return [dict(zip(names, (str(v).strip() for v in vals))) for vals in zip(*cols)]


def _links(form) -> list:
    out = []
    for r in _rows(form, "link_label", "link_url"):
        url = C.safe_url(r["link_url"])
        if url:
            out.append({"label": r["link_label"][:80] or "More details", "url": url})
    return out[:20]


def _rich(value) -> str:
    """Sanitise editor HTML and store image sources as /uploads/<name> references."""
    return sanitize(str(value or ""), lambda src: S.ref_from_url(STORE, src))[:200_000]


def _date(value: str, required: bool = True) -> str:
    value = (value or "").strip()
    if not value and not required:
        return ""
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise HTTPException(400, "Invalid date")


def _precision(value: str) -> str:
    return value if value in dict(C.DATE_PRECISIONS) else "day"


@app.get("/iimbcsitmpanel/page/{key}", dependencies=[Depends(require_admin)])
def page_form(request: Request, key: str):
    if key not in PAGE_KEYS:
        raise HTTPException(404)
    tpl = "admin/home_edit.html" if key == "home" else "admin/page_edit.html"
    return render(request, tpl, key=key, label=PAGE_KEYS[key], page=load()["pages"][key])


@app.post("/iimbcsitmpanel/page/{key}", dependencies=[Depends(require_admin)])
async def page_save(request: Request, key: str):
    if key not in PAGE_KEYS:
        raise HTTPException(404)
    f = await request.form()
    g = lambda n: str(f.get(n, "")).strip()
    db = load()
    if key == "home":
        steps = [{"title": r["step_title"], "body": r["step_body"]}
                 for r in _rows(f, "step_title", "step_body") if r["step_title"] or r["step_body"]]
        recent = [{"kind": r["recent_kind"], "title": r["recent_title"], "meta": r["recent_meta"],
                   "url": C.safe_url(r["recent_url"])}
                  for r in _rows(f, "recent_kind", "recent_title", "recent_meta", "recent_url") if r["recent_title"]]
        db["pages"]["home"] = {
            "hero_label": g("hero_label"), "title": g("title"), "subtitle": g("subtitle"),
            "cta_label": g("cta_label") or "Explore CSITM", "hero_video": f.get("hero_video") == "1",
            "intro": f.get("intro") == "1",
            "hero_image": _ref(g("hero_image")),
            "overview": {"label": g("overview_label"), "title": g("overview_title"), "lead": g("overview_lead"),
                         "text": g("overview_text"), "steps": steps},
            "focus": {"label": g("focus_label"), "title": g("focus_title"),
                      "items": str(f.get("focus_items", "")).replace("\r", "").strip()},
            "events_title": g("events_title") or "Events", "recent_title": g("recent_title") or "Recent events",
            "recent": recent,
        }
    else:
        secs = [{"heading": r["heading"], "body": _rich(r["body"]), "image": _ref(r["image"])}
                for r in _rows(f, "heading", "body", "image") if r["heading"] or to_text(r["body"]) or r["image"]]
        page = {"title": g("title"), "subtitle": g("subtitle"), "hero_image": _ref(g("hero_image")),
                "hero_full": f.get("hero_full") == "1", "sections": secs}
        if key == "support":
            page["people"] = [
                {"name": r["p_name"][:120], "role": r["p_role"][:160], "area": r["p_area"][:120],
                 "bio": r["p_bio"][:800], "profile": C.safe_url(r["p_profile"]), "photo": _ref(r["p_photo"]),
                 "email": r["p_email"][:120] if "@" in r["p_email"] else ""}
                for r in _rows(f, "p_name", "p_role", "p_area", "p_bio", "p_profile", "p_photo", "p_email")
                if r["p_name"]][:60]
        db["pages"][key] = page
    save(db)
    if f.get("next") == "view":
        return back(C.PAGE_URLS[key])
    return back(f"/iimbcsitmpanel/page/{key}?saved=1")


# --- events ---
@app.get("/iimbcsitmpanel/events", dependencies=[Depends(require_admin)])
def events_admin(request: Request, edit: str = ""):
    if edit:                                            # old links: ?edit=<id>
        return back(f"/iimbcsitmpanel/events/{edit}/edit")
    ev = classify(load()["events"])
    return render(request, "admin/events.html", ev=ev, all_events=ev["present"] + ev["upcoming"] + ev["past"])


@app.get("/iimbcsitmpanel/events/new", dependencies=[Depends(require_admin)])
def event_new(request: Request):
    return render(request, "admin/event_edit.html", e=dict(C.EVENT_DEFAULTS, id="", title="", date="", end_date=""),
                  types=C.EVENT_TYPES, precisions=C.DATE_PRECISIONS)


@app.get("/iimbcsitmpanel/events/{eid}/edit", dependencies=[Depends(require_admin)])
def event_edit(request: Request, eid: str):
    e = next((x for x in load()["events"] if x["id"] == eid), None)
    if not e:
        raise HTTPException(404)
    return render(request, "admin/event_edit.html", e=e, types=C.EVENT_TYPES, precisions=C.DATE_PRECISIONS)


@app.post("/iimbcsitmpanel/events/save", dependencies=[Depends(require_admin)])
async def event_save(request: Request):
    f = await request.form()
    g = lambda n: str(f.get(n, "")).strip()
    if not g("title"):
        raise HTTPException(400, "Title is required")
    start = _date(g("date"))
    end = _date(g("end_date"), required=False) or start
    if end < start:
        end = start
    db = load()
    eid = g("id")
    idx = next((i for i, e in enumerate(db["events"]) if e["id"] == eid), None) if eid else None
    eid = eid if idx is not None else uuid.uuid4().hex[:8]
    item = {"id": eid, "title": g("title")[:200], "type": g("type")[:60],
            "slug": C.unique_slug(g("slug") or g("title"), db["events"], eid),
            "date": start, "end_date": end, "date_precision": _precision(g("date_precision")),
            "time": g("time")[:5], "venue": g("venue")[:300],
            "description": g("description")[:600], "body": _rich(f.get("body")),
            "image": _ref(g("image")), "images": _refs(f.getlist("images")), "links": _links(f),
            "highlight": f.get("highlight") == "1"}
    if idx is None:
        db["events"].append(item)
    else:
        db["events"][idx] = item
    save(db)
    if f.get("next") == "view":
        return back(C.event_link(item))
    return back(f"/iimbcsitmpanel/events/{eid}/edit?saved=1")


@app.post("/iimbcsitmpanel/events/{eid}/delete", dependencies=[Depends(require_admin)])
def event_delete(eid: str):
    db = load()
    db["events"] = [e for e in db["events"] if e["id"] != eid]
    save(db)
    return back("/iimbcsitmpanel/events?saved=1")


# --- research items ---
@app.get("/iimbcsitmpanel/research", dependencies=[Depends(require_admin)])
def research_admin(request: Request):
    return render(request, "admin/research.html", items=C.research_sorted(load()["research"]))


@app.get("/iimbcsitmpanel/research/new", dependencies=[Depends(require_admin)])
def research_new(request: Request):
    return render(request, "admin/research_edit.html", r=dict(C.RESEARCH_DEFAULTS, id=""),
                  categories=C.RESEARCH_CATEGORIES, precisions=C.DATE_PRECISIONS)


@app.get("/iimbcsitmpanel/research/{rid}/edit", dependencies=[Depends(require_admin)])
def research_edit(request: Request, rid: str):
    r = next((x for x in load()["research"] if x["id"] == rid), None)
    if not r:
        raise HTTPException(404)
    return render(request, "admin/research_edit.html", r=r, categories=C.RESEARCH_CATEGORIES,
                  precisions=C.DATE_PRECISIONS)


@app.post("/iimbcsitmpanel/research/save", dependencies=[Depends(require_admin)])
async def research_save(request: Request):
    f = await request.form()
    g = lambda n: str(f.get(n, "")).strip()
    if not g("title"):
        raise HTTPException(400, "Title is required")
    db = load()
    rid = g("id")
    idx = next((i for i, r in enumerate(db["research"]) if r["id"] == rid), None) if rid else None
    rid = rid if idx is not None else uuid.uuid4().hex[:8]
    item = {"id": rid, "title": g("title")[:250], "slug": C.unique_slug(g("slug") or g("title"), db["research"], rid),
            "category": g("category")[:60] or "Project", "date": _date(g("date"), required=False),
            "date_precision": _precision(g("date_precision")),
            "authors": g("authors")[:300], "summary": g("summary")[:600], "body": _rich(f.get("body")),
            "image": _ref(g("image")), "images": _refs(f.getlist("images")), "links": _links(f),
            "featured": f.get("featured") == "1"}
    if idx is None:
        db["research"].append(item)
    else:
        db["research"][idx] = item
    save(db)
    if f.get("next") == "view":
        return back(C.research_link(item))
    return back(f"/iimbcsitmpanel/research/{rid}/edit?saved=1")


@app.post("/iimbcsitmpanel/research/{rid}/delete", dependencies=[Depends(require_admin)])
def research_delete(rid: str):
    db = load()
    db["research"] = [r for r in db["research"] if r["id"] != rid]
    save(db)
    return back("/iimbcsitmpanel/research?saved=1")


# --- media: library page + JSON endpoints used by the upload buttons in every editor ---
def _store_upload(filename: str, data: bytes) -> str:
    """Validate and store one image; returns its file name. Raises ValueError with a readable message."""
    ext = Path(filename or "").suffix.lower()
    if ext not in S.IMG_EXT:
        raise ValueError("Only png, jpg, webp, gif or svg images are allowed.")
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"Each image must be under {MAX_UPLOAD_MB} MB.")
    if not S.looks_like_image(ext, data):
        raise ValueError("That file is not a valid image.")
    stem = re.sub(r"[^a-zA-Z0-9_-]", "-", Path(filename).stem)[:40] or "image"
    name = f"{uuid.uuid4().hex[:6]}-{stem}{ext}"
    try:
        STORE.save(name, data, S.CONTENT_TYPES[ext])
    except Exception:
        log.exception("Upload to %s failed", STORE.describe())
        raise ValueError("Upload failed. Check the storage settings in the server log.")
    return name


def _media_item(name: str) -> dict:
    ref = f"{S.UPLOAD_PREFIX}{name}"
    return {"name": name, "ref": ref, "url": STORE.url(name)}


@app.get("/iimbcsitmpanel/media", dependencies=[Depends(require_admin)])
def media_page(request: Request, error: str = ""):
    return render(request, "admin/media.html", media=media_files(), error=error)


@app.get("/iimbcsitmpanel/media.json", dependencies=[Depends(require_admin)])
def media_json():
    return {"items": [_media_item(n) for n in media_files()]}


@app.post("/iimbcsitmpanel/media/upload.json", dependencies=[Depends(require_admin)])
async def media_upload_json(files: list[UploadFile] = File(...)):
    items = []
    for f in files[:20]:
        data = await f.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
        try:
            items.append(_media_item(_store_upload(f.filename, data)))
        except ValueError as e:
            return JSONResponse({"error": f"{f.filename}: {e}", "items": items}, status_code=400)
    return {"items": items}


@app.post("/iimbcsitmpanel/media/upload", dependencies=[Depends(require_admin)])
async def media_upload(files: list[UploadFile] = File(...)):
    for f in files:
        data = await f.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
        try:
            _store_upload(f.filename, data)
        except ValueError as e:
            return back("/iimbcsitmpanel/media?error=" + quote_plus(str(e)))
    return back("/iimbcsitmpanel/media?saved=1")


def _clear_refs(node, ref: str):
    """Remove every reference to a deleted image: fields, galleries and <img> tags in rich text."""
    if isinstance(node, dict):
        for k, v in node.items():
            if v == ref:
                node[k] = ""
            elif isinstance(v, str) and ref in v and "<img" in v:
                node[k] = remove_image(v, ref)
            else:
                _clear_refs(v, ref)
    elif isinstance(node, list):
        node[:] = [v for v in node if v != ref]
        for v in node:
            _clear_refs(v, ref)


@app.post("/iimbcsitmpanel/media/delete", dependencies=[Depends(require_admin)])
def media_delete(filename: str = Form(...)):
    name = Path(filename).name  # strips any path components
    if not name or Path(name).suffix.lower() not in S.IMG_EXT:
        raise HTTPException(400)
    try:
        STORE.delete(name)
    except Exception:
        log.exception("Delete from %s failed", STORE.describe())
        return back("/iimbcsitmpanel/media?error=Could+not+delete+the+image.")
    db = load()
    _clear_refs(db, f"{S.UPLOAD_PREFIX}{name}")
    save(db)
    return back("/iimbcsitmpanel/media?saved=1")


@app.get("/iimbcsitmpanel/settings", dependencies=[Depends(require_admin)])
def settings_form(request: Request):
    return render(request, "admin/settings.html")


@app.post("/iimbcsitmpanel/settings", dependencies=[Depends(require_admin)])
async def settings_save(request: Request):
    f = await request.form()
    db = load()
    s = db["site"]
    for k in ("name", "short_name", "institute", "tagline", "email", "phone", "switchboard", "address", "footer_note"):
        s[k] = str(f.get(k, "")).strip()
    pairs = lambda a, b: {n.strip(): C.safe_url(u) for n, u in zip(f.getlist(a), f.getlist(b))
                          if n.strip() and C.safe_url(u)}
    s["iimb_links"] = pairs("link_name", "link_url")
    s["socials"] = pairs("social_name", "social_url")
    save(db)
    return back("/iimbcsitmpanel/settings?saved=1")