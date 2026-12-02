"""Site content: the JSON store, its default (seed) content, and the helpers
that turn it into what the templates need. No web framework imports here."""
from __future__ import annotations

import copy
import json
import logging
import os
import re
import threading
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import seed_content as SC
from .richtext import plain_to_html, to_text

BASE = Path(__file__).parent
DATA = Path(os.getenv("DATA_DIR", BASE.parent / "data"))
DATA.mkdir(parents=True, exist_ok=True)
DB = DATA / "content.json"
TZ = ZoneInfo(os.getenv("TZ", "Asia/Kolkata"))
LOCK = threading.Lock()

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MAX_UPCOMING_ON_HOME = 3
SCHEMA = 6           # 2 = rich-text bodies, slugs, galleries, research items; 3 = CSITM page content; 4 = new About page;
                     # 5 = Research banner; 6 = About / Events / Faculty Support banners, uncropped Research banner
RESEARCH_CATEGORIES = ["Project", "Publication", "Working paper", "Case study", "Report", "Article"]
EVENT_TYPES = ["Summit", "Conference", "Workshop", "Roundtable", "Panel discussion", "Seminar", "Webinar",
               "Masterclass", "Talk", "Book launch", "Book talk", "Doctoral consortium"]
DATE_PRECISIONS = [("day", "Exact date"), ("month", "Month only"), ("year", "Year only")]
NAV = [("Home", "/"), ("About Us", "/about"), ("Research", "/research"),
       ("Events", "/events"), ("Faculty Support", "/faculty-support")]
PAGE_KEYS = {"home": "Home", "about": "About Us", "research": "Research", "events": "Events",
             "support": "Faculty Support"}
PAGE_URLS = {"home": "/", "about": "/about", "research": "/research", "events": "/events",
             "support": "/faculty-support"}
SECTION_PAGES = ("about", "research", "events", "support")    # pages made of rich-text sections


def today() -> date:
    return datetime.now(TZ).date()


# ---------- default content (taken from the CSITM home page design) ----------
FOCUS_AREAS = ("Artificial Intelligence\nDigital Transformation\nProduct Management\n"
               "Digital Governance & Policy\nHealthcare Technology\n\n"
               "IT Outsourcing\nCloud Computing\nAgile Development\nDigital Platforms\nDigital Payments\n\n"
               "Techno-ethics, and Emerging Technologies (Blockchain, Extended Reality, IoT, RPA, etc.)\n"
               "Generative AI")

OVERVIEW_LEAD = ("The Centre for Software and Information Technology Management (CSITM) is IIMB's centre of "
                 "excellence on digital technology management. It fosters close links with the burgeoning IT "
                 "sector in India, especially with the technology hub of Bengaluru. It is also connected globally "
                 "with management researchers from top universities, practitioners from global tech companies, "
                 "volunteer-driven organizations and start-ups, reputed policymakers of India, and expert "
                 "intellectuals from different parts of the world.")
OVERVIEW_TEXT_OLD = ("For more than two decades, CSITM has been using its global network and resources to serve as a "
                 "hub for open exchange of information among academia, government, and industry on the evolving "
                 "nature and impact of contemporary technologies on business, government, and society.")
OVERVIEW_TEXT = SC.OVERVIEW_TEXT_FULL
# headings of the placeholder sections shipped before schema 3; such pages get the CSITM content
OLD_PLACEHOLDER_HEADINGS = {"about": ["Who we are", "A hub for open exchange", "What we do"],
                            "research": ["Our approach", "Focus areas"],
                            "support": ["Teaching technology", "Research computing", "Get help"]}
PERSON_DEFAULTS = {"name": "", "role": "", "area": "", "bio": "", "profile": "", "photo": "", "email": ""}


def seed() -> dict:
    db = _seed_raw()
    for key in SECTION_PAGES:
        for sec in db["pages"][key]["sections"]:
            sec["body"] = plain_to_html(sec["body"])
    return db


def _seed_raw() -> dict:
    return {
        "site": {
            "name": "Centre for Software and Information Technology Management",
            "short_name": "CSITM",
            "institute": "Indian Institute of Management Bangalore",
            "tagline": "IIMB's centre of excellence on digital technology management.",
            "email": "csitm@iimb.ac.in",
            "phone": "+91-80-2699 3353",
            "switchboard": "IIMB switchboard: +91-80-26993000 / 26582450",
            "address": "Bannerghatta Road, Bengaluru, India 560076",
            "footer_note": "Bannerghatta Road, Bengaluru 560076",
            "iimb_links": copy.deepcopy(SC.IIMB_LINKS),
            "socials": {},
        },
        "pages": {
            "home": {
                "hero_label": "Centre of Excellence",
                "title": "Centre for Software and Information Technology Management",
                "subtitle": "IIMB's centre of excellence on digital technology management, with close links "
                            "to the IT sector in India and the technology hub of Bengaluru.",
                "cta_label": "Explore CSITM",
                "hero_video": True,
                "hero_image": "",
                "intro": True,
                "overview": {
                    "label": "Overview",
                    "title": "IIMB's centre of excellence on digital technology management",
                    "lead": OVERVIEW_LEAD,
                    "text": OVERVIEW_TEXT,
                    "steps": [
                        {"title": "Events", "body": "Numerous seminars, panel discussions, conferences and workshops."},
                        {"title": "Training", "body": "Disseminating the collected knowledge on managing digital technologies in organizations."},
                        {"title": "Research and consulting", "body": "Applying that knowledge through research and consulting activities on managing digital technologies in organizations."},
                    ],
                },
                "focus": {"label": "Focus areas", "title": "Where our work concentrates", "items": FOCUS_AREAS},
                "events_title": "Events",
                "recent_title": "Recent events",
                "recent": copy.deepcopy(SC.HOME_RECENT),
            },
            "about": copy.deepcopy(SC.ABOUT_PAGE),
            "research": copy.deepcopy(SC.RESEARCH_PAGE),
            "events": copy.deepcopy(SC.EVENTS_PAGE),
            "support": copy.deepcopy(SC.SUPPORT_PAGE),
        },
        "events": [
            {"id": "ispm8", "title": "8th India Software Product Management Summit", "type": "Summit",
             "date": "2026-02-20", "end_date": "2026-02-22", "date_precision": "day", "time": "",
             "venue": "Co-hosted by CSITM with the International Software Product Management Association (ISPMA)",
             "image": "", "highlight": True, "slug": "8th-india-software-product-management-summit",
             "images": [], **copy.deepcopy(SC.SPM8_UPDATE)},
            *copy.deepcopy(SC.EVENTS),
        ],
        "research": copy.deepcopy(SC.RESEARCH),
        "schema": SCHEMA,
    }


EVENT_DEFAULTS = {"type": "", "time": "", "venue": "", "description": "", "image": "", "highlight": False,
                  "slug": "", "body": "", "images": [], "links": [], "date_precision": "day"}
RESEARCH_DEFAULTS = {"title": "", "slug": "", "category": "Project", "date": "", "date_precision": "day",
                     "authors": "", "summary": "", "body": "", "image": "", "images": [], "links": [],
                     "featured": False}


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:80].rstrip("-") or "item"


def unique_slug(wanted: str, items: list, own_id: str = "") -> str:
    base = slugify(wanted)
    taken = {i.get("slug") for i in items if i.get("id") != own_id}
    slug, n = base, 2
    while slug in taken:
        slug, n = f"{base}-{n}", n + 1
    return slug


def _fill(target: dict, defaults: dict) -> None:
    """Add any keys missing from target (recursively for nested dicts)."""
    for k, v in defaults.items():
        if k not in target:
            target[k] = copy.deepcopy(v)
        elif isinstance(v, dict) and isinstance(target[k], dict) and k not in ("iimb_links", "socials"):
            _fill(target[k], v)


def migrate(db: dict) -> dict:
    """Bring content.json written by the older version of the site up to date."""
    s = seed()
    db.setdefault("site", {})
    _fill(db["site"], s["site"])
    db.setdefault("pages", {})
    home = db["pages"].get("home")
    if not isinstance(home, dict) or "overview" not in home:     # old generic home page layout
        db["pages"]["home"] = s["pages"]["home"]
    for key, page in s["pages"].items():
        db["pages"].setdefault(key, page)
        _fill(db["pages"][key], page)
    db.setdefault("events", [])
    db.setdefault("research", [])
    old_schema = db.get("schema", 1)
    for coll, defaults in (("events", EVENT_DEFAULTS), ("research", RESEARCH_DEFAULTS)):
        for item in db[coll]:
            _fill(item, defaults)
            item.setdefault("id", os.urandom(4).hex())
            if not item["slug"]:
                item["slug"] = unique_slug(item.get("title") or item["id"], db[coll], item["id"])
    for e in db["events"]:
        e.setdefault("end_date", e.get("date"))
        if e.get("url") and not e["links"]:          # v1 single link -> links list
            e["links"] = [{"label": "More details", "url": e["url"]}]
        e.pop("url", None)
    if old_schema < 2:                               # v1 plain-text section bodies -> HTML
        for key in ("about", "research", "support"):
            for sec in db["pages"][key].get("sections", []):
                sec["body"] = plain_to_html(sec.get("body", ""))
    if old_schema < 3:
        _add_csitm_content(db, s)
    if old_schema < 4:
        about = db["pages"]["about"]
        if [sec.get("heading") for sec in about.get("sections", [])] == SC.ABOUT_HEADINGS_V3:
            db["pages"]["about"] = copy.deepcopy(s["pages"]["about"])
    if old_schema < 5 and not db["pages"]["research"].get("hero_image"):    # only when no banner was chosen yet
        db["pages"]["research"]["hero_image"] = s["pages"]["research"]["hero_image"]
    if old_schema < 6:
        for key in ("about", "events", "support"):        # only pages with no banner chosen yet
            if not db["pages"][key].get("hero_image"):
                db["pages"][key]["hero_image"] = s["pages"][key]["hero_image"]
        db["pages"]["research"]["hero_full"] = True        # show the whole Research photo
    db["pages"]["support"].setdefault("people", [])
    for person in db["pages"]["support"]["people"]:
        _fill(person, PERSON_DEFAULTS)
    db["schema"] = SCHEMA
    return db


def _add_csitm_content(db: dict, s: dict) -> None:
    """Schema 3: bring in the content of the CSITM pages on iimb.ac.in. Only placeholder text that was never
    edited is replaced, and only events / research items whose web address is not used yet are added."""
    pages = db["pages"]
    for key, headings in OLD_PLACEHOLDER_HEADINGS.items():
        if [sec.get("heading") for sec in pages[key].get("sections", [])] == headings:
            pages[key] = copy.deepcopy(s["pages"][key])
    if pages["support"].get("subtitle") == "Help for IIMB faculty with technology in teaching and research.":
        pages["support"]["subtitle"] = s["pages"]["support"]["subtitle"]
    home = pages["home"]
    if home.get("overview", {}).get("text") == OVERVIEW_TEXT_OLD:
        home["overview"]["text"] = OVERVIEW_TEXT
    old_recent = [r.get("title") for r in home.get("recent", []) if not r.get("url")]
    if old_recent == [r["title"] for r in SC.HOME_RECENT]:
        home["recent"] = copy.deepcopy(SC.HOME_RECENT)
    if set(db["site"].get("iimb_links", {})) == {"IIMB Home", "About IIMB", "Centres of Excellence",
                                                  "Programmes", "Library"}:
        db["site"]["iimb_links"] = copy.deepcopy(SC.IIMB_LINKS)
    for coll in ("events", "research"):
        taken = {i.get("slug") for i in db[coll]}
        for item in s[coll]:
            if item["slug"] not in taken:
                db[coll].append(copy.deepcopy(item))
    spm8 = next((e for e in db["events"] if e.get("slug") == "8th-india-software-product-management-summit"), None)
    if spm8 and not spm8.get("body") and not spm8.get("description"):
        spm8.update(copy.deepcopy(SC.SPM8_UPDATE))


def save(db: dict) -> None:
    with LOCK:
        tmp = DB.with_suffix(".tmp")
        tmp.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(DB)


def load() -> dict:
    if not DB.exists():
        save(seed())
    raw = json.loads(DB.read_text(encoding="utf-8"))
    db = migrate(copy.deepcopy(raw))
    if db != raw:
        try:
            save(db)
        except OSError:
            # still serve the page; the upgrade is retried on the next request
            logging.getLogger("csitm.content").exception(
                "Cannot write %s: check that the data folder is writable by uid 10001", DB)
    return db


# ---------- events ----------
def classify(events: list) -> dict:
    t, out = today(), {"present": [], "upcoming": [], "past": []}
    for e in events:
        start = date.fromisoformat(e["date"])
        end = date.fromisoformat(e.get("end_date") or e["date"])
        status = "past" if end < t else "upcoming" if start > t else "present"
        out[status].append({**e, "status": status})
    out["present"].sort(key=lambda e: e["date"])
    out["upcoming"].sort(key=lambda e: e["date"])
    out["past"].sort(key=lambda e: e["date"], reverse=True)
    return out


def event_link(e: dict) -> str:
    return f"/events/{e['slug']}" if e.get("slug") else "/events"


def research_link(r: dict) -> str:
    return f"/research/{r['slug']}"


def research_sorted(items: list) -> list:
    """Featured first, then newest date; items without a date keep the order they were added (newest first)."""
    order = sorted(enumerate(items), key=lambda p: (bool(p[1].get("featured")), p[1].get("date") or "", p[0]), reverse=True)
    return [r for _, r in order]


def home_events(db: dict) -> dict:
    """What the home page shows, following the rules of the original design:
    upcoming = anything not yet finished; when nothing is upcoming, show the latest highlight."""
    ev = classify(db["events"])
    upcoming = ev["present"] + ev["upcoming"]
    highlights = [e for e in ev["past"] if e.get("highlight")]
    has_upcoming = bool(upcoming)
    featured = upcoming[0] if has_upcoming else (highlights[0] if highlights else None)
    column = upcoming[:MAX_UPCOMING_ON_HOME] if has_upcoming else highlights[:1]
    recent = [r for r in db["pages"]["home"].get("recent", []) if r.get("title")]
    if not recent:                                   # fall back to the latest past events
        recent = [{"kind": e.get("type") or "Event", "title": e["title"],
                   "meta": e.get("venue") or date_range(e), "url": event_link(e)} for e in ev["past"][:3]]
    return {"upcoming": upcoming, "has_upcoming": has_upcoming, "featured": featured,
            "column": column, "recent": recent, "counts": {k: len(v) for k, v in ev.items()}}


def api_event(e: dict) -> dict:
    """Event in the shape the original front-end script used (camelCase endDate etc.)."""
    return {"id": e["id"], "title": e["title"], "type": e.get("type", ""), "date": e["date"],
            "endDate": e.get("end_date") or e["date"], "time": e.get("time", ""), "venue": e.get("venue", ""),
            "description": e.get("description", ""), "image": e.get("image", ""), "url": event_link(e),
            "slug": e.get("slug", ""), "body": e.get("body", ""), "images": e.get("images", []),
            "links": e.get("links", []), "highlight": bool(e.get("highlight")), "status": e.get("status", "")}


def api_research(r: dict) -> dict:
    return {k: r.get(k) for k in ("id", "slug", "title", "category", "date", "authors", "summary", "body",
                                   "image", "images", "links", "featured")} | {"url": research_link(r)}


# ---------- formatting helpers (also used as template filters) ----------
def date_parts(iso: str) -> dict:
    d = date.fromisoformat(iso)
    return {"day": f"{d.day:02d}", "month": MONTHS[d.month - 1], "year": d.year, "date": d.day}


def precision(item: dict) -> str:
    p = item.get("date_precision") or "day"
    return p if p in ("day", "month", "year") else "day"


def date_label(item: dict) -> str:
    """A single date as the item's precision allows: '4 Dec 2026', 'Dec 2026' or '2026'."""
    if not item.get("date"):
        return ""
    d, p = date_parts(item["date"]), precision(item)
    return str(d["year"]) if p == "year" else f"{d['month']} {d['year']}" if p == "month" else f"{d['date']} {d['month']} {d['year']}"


def date_block(item: dict) -> dict:
    """Big / small lines of the date block on cards: 20 / FEB, or FEB / 2016 for month-only dates."""
    d, p = date_parts(item["date"]), precision(item)
    if p == "year":
        return {"big": str(d["year"]), "small": "", "wide": True}
    if p == "month":
        return {"big": d["month"], "small": str(d["year"]), "wide": False}
    return {"big": d["day"], "small": d["month"], "wide": False}


def date_range(e: dict) -> str:
    """'20–22 Feb 2026', '30 Jan – 2 Feb 2026' or '4 Dec 2026'; 'Jan 2016' / 'Sep – Oct 2024' for month-only."""
    a = date_parts(e["date"])
    end = e.get("end_date") or e.get("endDate")
    p = precision(e)
    if p != "day":
        b = date_parts(end) if end else a
        if p == "year":
            return f"{a['year']}" if a["year"] == b["year"] else f"{a['year']} – {b['year']}"
        if (a["month"], a["year"]) == (b["month"], b["year"]):
            return f"{a['month']} {a['year']}"
        if a["year"] == b["year"]:
            return f"{a['month']} – {b['month']} {b['year']}"
        return f"{a['month']} {a['year']} – {b['month']} {b['year']}"
    if not end or end == e["date"]:
        return f"{a['date']} {a['month']} {a['year']}"
    b = date_parts(end)
    if a["month"] == b["month"] and a["year"] == b["year"]:
        return f"{a['date']}–{b['date']} {a['month']} {a['year']}"
    if a["year"] == b["year"]:
        return f"{a['date']} {a['month']} – {b['date']} {b['month']} {b['year']}"
    return f"{a['date']} {a['month']} {a['year']} – {b['date']} {b['month']} {b['year']}"


def focus_columns(items: str) -> list[list[str]]:
    """Focus areas are one per line; a blank line starts the next column."""
    cols, cur = [], []
    for line in (items or "").replace("\r", "").split("\n"):
        if line.strip():
            cur.append(line.strip())
        elif cur:
            cols.append(cur)
            cur = []
    if cur:
        cols.append(cur)
    if len(cols) == 1 and len(cols[0]) > 4:          # no blank lines: split evenly into three
        flat, n = cols[0], -(-len(cols[0]) // 3)
        cols = [flat[i:i + n] for i in range(0, len(flat), n)]
    return cols


def body_blocks(body: str) -> list[dict]:
    """Section text -> paragraphs and bullet lists ('- ' at the start of a line)."""
    blocks = []
    for line in (body or "").replace("\r", "").split("\n"):
        s = line.strip()
        if not s:
            continue
        if s.startswith(("- ", "• ", "* ")):
            if not blocks or blocks[-1]["type"] != "list":
                blocks.append({"type": "list", "items": []})
            blocks[-1]["items"].append(s[2:].strip())
        else:
            blocks.append({"type": "p", "text": s})
    return blocks


SAFE_URL = re.compile(r"^(https?://|mailto:|tel:|/|#)", re.I)


def safe_url(u: str) -> str:
    u = (u or "").strip()
    return u if SAFE_URL.match(u) and not u.startswith("//") else ""


def tel_href(phone: str) -> str:
    return "tel:" + re.sub(r"[^\d+]", "", phone or "")


# ---------- search ----------
def _snippet(text: str, terms: list[str], width: int = 180) -> str:
    low = text.lower()
    pos = min((low.find(t) for t in terms if t in low), default=0)
    start = max(pos - width // 3, 0)
    out = text[start:start + width].strip()
    return ("…" if start else "") + out + ("…" if start + width < len(text) else "")


def search(db: dict, q: str) -> list[dict]:
    terms = [t for t in re.split(r"\s+", q.lower().strip()) if t][:8]
    if not terms:
        return []
    docs = []
    home = db["pages"]["home"]
    ov = home["overview"]
    docs.append(("Home", home["title"], "/", " ".join([home["subtitle"], ov["title"], ov["lead"], ov["text"]]
                 + [f"{s['title']} {s['body']}" for s in ov["steps"]] + [home["focus"]["items"]])))
    for key in SECTION_PAGES:
        p = db["pages"][key]
        docs.append((PAGE_KEYS[key], p["title"], PAGE_URLS[key], p["subtitle"]))
        for s in p["sections"]:
            docs.append((PAGE_KEYS[key], s["heading"] or p["title"], PAGE_URLS[key], to_text(s["body"])))
    for person in db["pages"]["support"].get("people", []):
        docs.append((PAGE_KEYS["support"], person.get("name", ""), PAGE_URLS["support"] + "#people",
                     " ".join([person.get("role", ""), person.get("area", ""), person.get("bio", "")])))
    ev = classify(db["events"])
    for e in ev["present"] + ev["upcoming"] + ev["past"]:
        docs.append((f"{e.get('type') or 'Event'} · {date_range(e)}", e["title"], event_link(e),
                     " ".join([e.get("description", ""), e.get("venue", ""), e.get("type", ""), to_text(e.get("body", ""))])))
    for r in research_sorted(db.get("research", [])):
        docs.append((f"Research · {r.get('category') or 'Project'}", r["title"], research_link(r),
                     " ".join([r.get("summary", ""), r.get("authors", ""), to_text(r.get("body", ""))])))
    for r in home.get("recent", []):
        docs.append((r.get("kind") or "Event", r.get("title", ""), safe_url(r.get("url", "")) or "/events", r.get("meta", "")))
    results = []
    for kind, title, url, text in docs:
        hay = f"{title} {text}".lower()
        if all(t in hay for t in terms):
            score = sum(3 for t in terms if t in title.lower()) + sum(hay.count(t) for t in terms)
            clean = re.sub(r"(^|\n)\s*[-•*]\s+", r"\1", text).replace("\n", " · " if "\n- " in text or text.startswith("- ") else " ")
            results.append({"kind": kind, "title": title, "url": url,
                            "snippet": _snippet(clean, terms), "score": score})
    results.sort(key=lambda r: -r["score"])
    return results[:40]


def research_date(r: dict) -> str:
    """Date on research cards: 'Sep 2016' for exact or month dates, '2017' for year-only."""
    if not r.get("date"):
        return ""
    d = date_parts(r["date"])
    return str(d["year"]) if precision(r) == "year" else f"{d['month']} {d['year']}"
