# Social Sim

Social Sim is a Django server-rendered social feed with session authentication, media-backed posts and stories, real likes/comments/follows/saves, campaign management, CSRF-protected ad events, analytics, and a staff dashboard.

## Run on Windows

From this folder in PowerShell:

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py createsuperuser
..\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000. Run tests with `..\.venv\Scripts\python.exe manage.py test tests`.

## Advertisement tracking

Campaigns are stored in `advertisements.Campaign`. Events are stored in `AdvertisementEvent` with an event UUID and database indexes. The click view records a click before redirecting to the validated `URLField` destination. The event endpoint is a standard CSRF-protected Django form endpoint; no REST API or third-party ad API is used. Current analytics calculate reach as distinct authenticated users with impression events.

The feed currently includes the first eligible active campaign as a sponsored card. The database model and endpoint are ready for a client-side `IntersectionObserver` submission; the current template exposes a manual impression form because server-rendered forms are the authoritative path in this build.

## DM Sim Labs integration

DM Sim Labs is a Node/Express application using SQLite. Its `campaigns` and `ads` tables are read directly by the Django adapter in `advertisements/integration.py`; no REST API, webhook, API key, or frontend call is used.

Set the same database path in Social Sim after DM Sim Labs has created its database:

```powershell
$env:DM_SIM_DB_PATH = "C:\Users\ranji\Downloads\insta  clone\DM-SIM-LABS\dm-sim-labs-master\data\dmsimlabs.db"
```

Then start both applications in separate terminals:

```powershell
# DM Sim Labs
cd "C:\Users\ranji\Downloads\insta  clone\DM-SIM-LABS\dm-sim-labs-master"
npm.cmd run seed
npm.cmd start

# Social Sim
cd "C:\Users\ranji\Downloads\insta  clone\social-sim"
$env:DM_SIM_DB_PATH = "C:\Users\ranji\Downloads\insta  clone\DM-SIM-LABS\dm-sim-labs-master\data\dmsimlabs.db"
..\.venv\Scripts\python.exe manage.py runserver
```

When a DM Sim Labs campaign is `Active`, within its start/end dates, under budget, and has an active ad creative, Social Sim displays it as a sponsored feed card. Social Sim writes impressions and clicks to a shared `socialsim_ad_events` table in the DM database and increments the matching campaign/ad counters.

The adapter uses a dedicated alias rather than replacing Social Sim's default database. This preserves existing Social Sim users and content while allowing the ad system to read the DM database.

The existing DM Sim Labs source was inspected and no source files were modified. To integrate without APIs:

1. Point both Django projects at the same PostgreSQL database.
2. Compare DM Sim Labs campaign columns with `advertisements_campaign` and map them through a shared Django model or an explicit database view.
3. Preserve `campaign_id`, owner, creative, URL, targeting, dates, status, budgets, and event ownership.
4. Grant the Social Sim database role read/write only to the mapped campaign/event tables.
5. Run migrations against a staging database first and verify foreign-key ownership and budget semantics.

## Render deployment

Create a Render PostgreSQL database and web service from this folder. `render.yaml` runs `build.sh`, which migrates and collects static assets, and starts Gunicorn. Set `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS` in Render. Media files on Render require persistent disk or external object storage; this project keeps media server-side locally and documents that production storage choice as a required hosting step. Deployment and a public URL cannot be claimed complete until a Render account/service is connected and verified.

## Scope note

The implemented foundation is production-oriented but intentionally does not claim every page in the large specification is complete. Direct messages, reels, notifications, full moderation/reporting, age/location targeting rules, budget charging, and production media persistence still need their dedicated models/views and deployment configuration before launch.
