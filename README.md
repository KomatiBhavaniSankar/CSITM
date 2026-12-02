# CSITM, IIM Bangalore: website + CMS

The new CSITM home page design (video hero, overview, focus areas, events) running on the
FastAPI back end, with every piece of text, every event and every photo editable from the admin panel.

- Public site: `http://localhost:8007`
- Admin panel: `http://localhost:8007/iimbcsitmpanel` (email + one-time code, no password)

## Quick start (local, images on disk)

```bash
cp .env.example .env          # set SECRET_KEY and MAIN_ADMIN_EMAIL; SMTP for login emails
docker compose up --build
```

No SMTP yet? Set `DEV_PRINT_OTP=1` in `.env` and read the sign-in code with `docker compose logs -f web`.

## Production (images in Amazon S3)

1. **Create a bucket**, e.g. `csitm-media` in `ap-south-1` (Mumbai).
2. **Make the images readable.** Either
   - put CloudFront in front of the bucket (recommended) and set `S3_PUBLIC_BASE_URL=https://dxxxx.cloudfront.net`, or
   - turn off "Block public access" for the bucket and attach [`docs/s3-bucket-policy.json`](docs/s3-bucket-policy.json)
     (replace `YOUR-BUCKET-NAME`). It only exposes the `uploads/` folder.
3. **Give the app write access** with [`docs/s3-iam-policy.json`](docs/s3-iam-policy.json): attach it to the EC2/ECS role
   (best, no keys needed), or to an IAM user and put its keys in `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`.
4. In `.env` set `S3_BUCKET`, `S3_REGION`, optionally `S3_PUBLIC_BASE_URL`, plus `APP_BASE_URL=https://your-domain`.
5. Run:

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Serve it over HTTPS (Nginx, Caddy or a load balancer forwarding to port 8007). The admin session cookie is
HTTPS-only in production; set `HTTPS_ONLY=0` in `.env` only for a temporary plain-HTTP trial.

Uploaded files get a long `Cache-Control` header (their names are unique), so a CDN can cache them indefinitely.

### Test the S3 path locally (MinIO)

```bash
docker compose -f docker-compose.yml -f docker-compose.s3-local.yml up --build
```

This starts MinIO (an S3-compatible server) with a public `csitm-media` bucket. Upload a photo in the admin
panel and it is stored in MinIO; the MinIO console is at `http://localhost:9001` (minioadmin / minioadmin).

## How it fits together

| Part | Where |
| --- | --- |
| Routes (public site, admin, JSON API) | `app/main.py` |
| Content model, default content, event rules, search | `app/content.py` |
| Image storage: local disk or S3 | `app/storage.py` |
| Public templates (new design) | `app/templates/*.html` |
| Admin templates | `app/templates/admin/` |
| Design CSS / behaviour JS | `app/static/css/site.css`, `app/static/js/site.js` |
| Logos, campus video and poster | `app/static/assets/` |

Pages: `/`, `/about`, `/research`, `/events`, `/faculty-support`, `/search?q=`.

### Default content

The text of the CSITM pages on iimb.ac.in (Home, About Us, Research, Events, Faculty Support) is in
`app/seed_content.py`: page sections, the four faculty cards, ~95 events (summits, conferences, workshops,
roundtables, seminars, webinar and masterclass series) and 26 research items (reports, publications, projects,
working papers). A fresh install starts with it. An existing `content.json` is upgraded once (schema 3): pages that
still show the old placeholder sections get the new text, and events / research items whose web address is not
taken yet are added. Pages, events and items an admin has edited are left as they are.

Events and research items have a **Show the date as** setting (exact date, month only, year only) for entries where
only the month or year is known. Past events are grouped by year and can be filtered by type. The Events page has
its own editable banner and sections (flagship summit, event series, archives) under **Pages → Events page**, and the
Faculty Support page has editable faculty cards (name, role, area, bio, IIMB profile, optional portrait and email).
The old static links (`home.html`, `events.html`, …) redirect to these.

### Content

All text and events are in `content.json` in the `/data` volume (admins in `admins.json`). Photos are in
`/data/uploads` (local) or the S3 bucket (production). Pages store a photo as `/uploads/<name>`, which is turned
into the right URL at render time, so you can move from local to S3 without editing any page (copy the files
from `/data/uploads` into the bucket's `uploads/` folder). In S3 mode `/uploads/<name>` also redirects to the bucket.

Delete `content.json` to reset to the default content. A `content.json` from the previous version of the site is
upgraded automatically on first load (new fields are added; the home page gets the new layout).

### Opening intro

The home page opens with the IIMB → CSITM logo animation (`static/css/intro.css`, `static/js/intro.js`,
images in `static/assets/intro/`). It plays once per browser session, can be skipped (button or Esc), never
shows for visitors who turn off animations or JavaScript, and can be switched off under **Home page → Opening
intro** in the admin panel. Add `?intro=1` to the home URL to replay it. Pacing is set in the `T` timeline in `intro.js`.

### Editing content

- **Images are uploaded where they are used.** Every image spot (event and research covers, page banners,
  section photos, the home background) has its own **Upload image** button and accepts drag & drop. Events and
  research items also have a **photo gallery** (upload many at once, reorder, remove). Everything uploaded is
  also listed in the **Media library**, so the same photo can be reused with *Choose from library*.
- **Rich text editor** for event and research descriptions and page sections: paragraph/heading/quote styles,
  bold, italic, underline, strikethrough, bulleted and numbered lists, links (Ctrl+K), inline images
  (upload, library, drag & drop or paste), divider, clear formatting, undo/redo. Text pasted from Word or Google
  Docs is cleaned up. The HTML is sanitised on the server with an allow-list (`app/richtext.py`) on save and on
  display, so scripts, event handlers and `javascript:` links can never reach the site.
- **Every event and research item has its own page**: `/events/<web-address>` and `/research/<web-address>`,
  with cover banner, full description, gallery (opens in a lightbox), link buttons (Register, PDF, DOI …) and,
  for events, *Add to calendar* (`.ics`). List pages show short cards with **View details**.

### Events

Each event has a start date, optional end date, type (Summit, Workshop, …), venue/partner line, description,
photo, optional link and a **Highlight** flag. Status is worked out from today's date in Asia/Kolkata.
The home page follows the design's rules:

- hero button shows "Upcoming events" with a count, or "View past events" when nothing is upcoming;
- the glass card in the hero shows the next event, or the latest highlighted past event;
- the "Coming up" column lists up to 3 upcoming events, or the latest highlight;
- "Recent events" is a curated list edited on the Home page; empty = the 3 latest past events.

### JSON API (read only)

`/api/site`, `/api/home`, `/api/events`, `/api/research`, `/api/pages/{home|about|research|support}`.
Events use the field names of the original front-end script (`title, type, date, endDate, venue, url, highlight`) plus `slug, body, images, links`. Research items: `/api/research`.

### Admins

Sign-in is by email + one-time code only. The main admin (`MAIN_ADMIN_EMAIL`) adds or removes secondary admins
under **Admins**. Keep one app process (`WEB_CONCURRENCY=1`, the default): sign-in codes are held in memory.

## Without Docker

```bash
pip install -r requirements.txt
SECRET_KEY=dev MAIN_ADMIN_EMAIL=you@example.com DEV_PRINT_OTP=1 uvicorn app.main:app --port 8007 --reload
```
