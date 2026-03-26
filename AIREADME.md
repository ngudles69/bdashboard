# Design Sojourn Dashboard — AI Setup Guide

This file is for AI assistants (Claude, GPT, etc.) to understand how to configure, run, and extend this dashboard.

---

## Quick Start

```bash
# 1. Create virtual environment (Python 3.12+)
cd dashboard
uv venv .venv

# 2. Activate and install
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

uv pip install -r requirements.txt

# 3. Seed the database (first time only)
cd server
python seed_data.py

# 4. Start the server
python server.py
# → http://localhost:3030
```

---

## Project Structure

```
dashboard/                          ← Git repo root
├── AIREADME.md                     ← This file
├── config.json                     ← Path & server configuration
├── requirements.txt                ← Python dependencies (aiohttp, aiohttp-jinja2)
├── server.sh                       ← Shell launcher script
│
├── server/                         ← Python backend
│   ├── server.py                   ← Entry point — aiohttp app, signal handling
│   ├── routes.py                   ← All HTTP routes (pages, API, HTMX widgets)
│   ├── config.py                   ← Central config loader (reads config.json)
│   ├── database.py                 ← SQLite connection + init_db()
│   ├── schema.py                   ← Table DDL definitions (11 tables)
│   ├── seed_data.py                ← Sample data seeder (run once)
│   ├── market.py                   ← Yahoo Finance proxy with 15s cache
│   ├── themos.py                   ← Scans themos/ folder for venture data
│   └── candidates.py               ← Scans candidates/ folder for pipeline data
│
├── web/                            ← Frontend (Jinja2 templates)
│   ├── base.html                   ← Master layout (sidebar, header, right sidebar, toast, market JS)
│   ├── index.html                  ← Dashboard overview (summary cards, charts, tables)
│   ├── settings.html               ← Settings page (appearance, config paths)
│   ├── pnl.html                    ← PnL page (placeholder)
│   ├── project_detail.html         ← Project detail page (placeholder)
│   ├── css/style.css               ← Full custom dark theme (no Tailwind config needed)
│   └── js/app.js                   ← Client JS (sidebar highlight, openFolder helper)
│
└── .gitignore                      ← Excludes .venv, __pycache__, *.db, .env
```

---

## External Data Folders

The dashboard reads live data from **peer folders** outside the git repo. Paths are configured in `config.json`.

```
brianling/                          ← Parent directory
├── dashboard/                      ← This repo
├── work/                           ← Client projects (configured as paths.work)
│   ├── CMaas/
│   ├── NTUC/
│   ├── ABC/
│   ├── XYZ/
│   └── ProjectTemplate/
├── themos/                         ← Venture incubator (configured as paths.themos)
│   ├── AI-Design-Tool/
│   ├── Design-System-Kit/
│   └── Workshop-Platform/
└── candidates/                     ← Hiring pipeline (configured as paths.candidates)
    └── Wendy/
```

### Standard Folder Layout (aidata/)

Every project, venture, and candidate has a standardized `aidata/` subfolder. The dashboard reads these files for live status. Edit the files, refresh the page — data updates instantly.

```
<any-project>/
├── aidata/                         ← AI-readable structured data
│   ├── ARCHITECTURE.md             ← Folder structure map
│   ├── TRACKER.md                  ← Phase tracking with status and due dates
│   ├── TODO.md                     ← Task list (past due, urgent, active, backlog)
│   └── RISKS.md                    ← Risk register (active, watching, resolved)
├── Scope of Work/                  ← (work projects only)
├── Meeting Minutes/                ← (work projects only)
└── Project Status/                 ← (work projects only)
```

Candidates additionally have `PROFILE.md` inside `aidata/`.

### File Formats

**TRACKER.md** — Phase tracking:
```markdown
- [x] **Phase 1: Discovery** - complete - 2026-02-21 5pm - Description here
- [ ] **Phase 2: Wireframes** - active - 2026-03-31 5pm - Description here
- [ ] **Phase 2.1: Hotfix** - active - 2026-03-28 5pm - INSERTED — Urgent fix
- [ ] **Phase 3: Design** - pending - 2026-04-14 5pm - Description here
```

**TODO.md** — Task list:
```markdown
## Past Due
- [ ] Task name - 2026-03-18 5pm - Description

## Urgent
- [ ] Task name - 2026-03-26 5pm - Description

## Active
- [ ] Task name - 2026-04-01 5pm - Description

## Backlog
- [ ] Task name - TBD - Description
```

**RISKS.md** — Risk register:
```markdown
## Active Risks
- [ ] **Risk name** - high|medium|low - Description - *Mitigation: ...*

## Watching
- [ ] **Risk name** - low - Description - *Mitigation: ...*

## Resolved
- [x] **Risk name** - resolved - Description - *Resolution: ...*
```

**PROFILE.md** (candidates only):
```markdown
# Candidate Name

## Role
Junior Designer

## Stage
Portfolio Review

## Next Step
Schedule design exercise for Apr 1
```

### How the Dashboard Reads These Files

- **themos.py** scans each subfolder in the themos path, reads `concept.md`, parses `**Phase: XXX**` to determine status (active/planning/paused/done).
- **candidates.py** scans each subfolder in the candidates path, reads `aidata/PROFILE.md`, parses `## Role`, `## Stage`, `## Next Step` fields.
- Both return lists used directly by the Jinja2 templates — no database involved.

---

## Configuration — config.json

```json
{
    "server": {
        "host": "localhost",
        "port": 3030
    },
    "paths": {
        "work": "../work",
        "themos": "../themos",
        "candidates": "../candidates"
    }
}
```

- **Paths are relative to the `dashboard/` directory** (where config.json lives).
- `../work` resolves to the parent's `work/` folder.
- To point to an absolute path, use: `"work": "C:/Users/me/projects/work"`.
- After changing config.json, **restart the server**.
- The config is loaded by `server/config.py` via `get_path("work")`, `get_path("themos")`, etc.

---

## Database — SQLite

- **Location:** `server/dashboard.db` (auto-created on first run)
- **Init:** `database.py → init_db()` creates tables from `schema.py` if they don't exist
- **Seed:** Run `python seed_data.py` to populate with sample data (safe to re-run — skips if data exists)
- **Tables:** projects, todos, risks, milestones, kanban_columns, kanban_tasks, interviews, pnl, meetings, links, ventures (11 total)

### What Uses the Database vs Files

| Data Source | Storage | Module |
|-------------|---------|--------|
| Projects, Todos, Risks, Milestones, Meetings, PnL | SQLite DB | routes.py queries |
| Themos ventures | Disk (themos/ folders) | themos.py |
| Candidates | Disk (candidates/ folders) | candidates.py |
| Market data | Yahoo Finance API (15s cache) | market.py |
| Server status | In-memory (app dict) | routes.py |
| Appearance settings | Browser localStorage | JS in base.html |

---

## Routes Reference

### Pages
| Route | Template | Description |
|-------|----------|-------------|
| `GET /` | index.html | Dashboard overview |
| `GET /settings` | settings.html | Appearance + config |

### API
| Route | Returns | Description |
|-------|---------|-------------|
| `GET /status` | JSON | Server status, uptime, errors |
| `GET /api/market` | JSON | Live market data (S&P, STI, Gold, BTC) |
| `GET /open-folder?path=work/CMaas` | JSON | Opens folder in OS file manager |

### HTMX Widget Fragments (return HTML)
| Route | Used By | Refresh |
|-------|---------|---------|
| `GET /header-status-dot` | Header status icon | 30s |
| `GET /server-status-card` | Summary card | 10s |
| `GET /uptime-text` | Summary card | 10s |
| `GET /status-widget` | Left sidebar server panel | 30s |
| `GET /events-widget` | Right sidebar Key Events | 120s |
| `GET /todos-widget` | Right sidebar Todos | 120s |

---

## Frontend Stack

- **Templates:** Jinja2 (server-rendered)
- **Interactivity:** HTMX (polling widgets, swaps)
- **Styling:** DaisyUI v4 + Tailwind v3 (both via CDN) + custom `style.css`
- **Charts:** Chart.js v4 (CDN)
- **Icons:** Inline SVGs (Heroicons style)
- **Toast:** Custom JS system — `window.dsToast(message, 'success|error|warning|info')`
- **Folder links:** `window.openFolder('work/CMaas')` calls server endpoint that runs `os.startfile()` (Windows) or `open` (macOS)

### Theme System

- Dark purple theme defined entirely in `css/style.css`
- All panels use `rgba(21,21,56,0.55)` — semi-transparent so background color shows through
- Sidebars use `backdrop-filter: blur()` for frosted glass effect
- Background color + panel opacity + glow effect configurable in Settings page
- Persisted in `localStorage` keys: `ds-bg-color`, `ds-panel-opacity`, `ds-glow`

---

## Adding a New Project

1. Create the folder: `work/NewProject/`
2. Create the standard structure:
   ```
   work/NewProject/
   ├── aidata/
   │   ├── ARCHITECTURE.md
   │   ├── TRACKER.md
   │   ├── TODO.md
   │   └── RISKS.md
   ├── Scope of Work/
   ├── Meeting Minutes/
   └── Project Status/
   ```
3. Add a database record:
   ```sql
   INSERT INTO projects (slug, name, status, owner) VALUES ('newproject', 'New Project', 'on-track', 'Brian');
   ```
4. Add the slug-to-folder mapping in `routes.py` → `slug_to_folder` dict.
5. Refresh the dashboard.

## Adding a New Venture (Themos)

1. Create the folder: `themos/MyVenture/`
2. Create `concept.md` with a `**Phase: Active**` or `**Phase: Planning**` line.
3. Create `aidata/` folder with ARCHITECTURE.md, TRACKER.md, TODO.md, RISKS.md.
4. Refresh — it appears automatically (no database needed).

## Adding a New Candidate

1. Create the folder: `candidates/CandidateName/`
2. Create `aidata/PROFILE.md` with `## Role`, `## Stage`, `## Next Step` sections.
3. Optionally add TRACKER.md, TODO.md, RISKS.md.
4. Refresh — they appear automatically (no database needed).

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 3030 in use | Change in config.json or kill: `powershell "Get-NetTCPConnection -LocalPort 3030 \| ForEach { Stop-Process -Id $_.OwningProcess -Force }"` |
| Database missing | Server auto-creates on startup. Run `seed_data.py` for sample data. |
| Market data shows "—" | Yahoo Finance may be rate-limited. Server caches for 15s. Check `market.py` logs. |
| Folders don't open | Windows uses `os.startfile()`. Check server logs for errors. Ensure paths resolve correctly in config.json. |
| Themos/candidates not showing | Check config.json paths. Ensure `concept.md` (themos) or `aidata/PROFILE.md` (candidates) exists. |
| Appearance not persisting | Settings are in browser localStorage. Clear with Reset button in Settings or `localStorage.clear()`. |
