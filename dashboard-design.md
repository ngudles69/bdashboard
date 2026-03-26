# Personal Dashboard — Design Summary

## Tech Stack

| Layer | Choice | Source |
|---|---|---|
| Server | **aiohttp** + **aiohttp-jinja2** | Lightweight async Python |
| Templating | **Jinja2** | Server-rendered, no build step |
| Styling | **DaisyUI 5 + Tailwind 4** | CDN only |
| Interactivity | **HTMX** | CDN only |
| Drag-drop | **SortableJS** | CDN, for kanban boards |

### CDN Links

```html
<link href="https://cdn.jsdelivr.net/npm/daisyui@4/dist/full.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
<script src="https://unpkg.com/htmx.org@2"></script>
<script src="https://cdn.jsdelivr.net/npm/sortablejs@latest/Sortable.min.js"></script>
```

### Python Dependencies

```
aiohttp
aiohttp-jinja2
```

---

## Pages

| Page | Route | Description |
|---|---|---|
| Overview Dashboard | `/` | Card grid — summary of everything |
| Project Detail | `/project/{slug}` | Per-project deep dive |
| PnL | `/pnl` | Sensitive — separate page |

---

## Cards (Prebuilt, Mix-and-Match)

Each card is a self-contained Jinja2 partial + Python data loader.

### Overview Dashboard Cards

| Card Type | Data Source | Description |
|---|---|---|
| `project_status` | `projects/{slug}/status.json` | Project name, status badge, todo count, next deadline |
| `project_todos` | `projects/{slug}/status.json` | Upcoming and overdue todos with color coding |
| `side_venture` | `ventures/{slug}/status.json` | Same shape as project status but separate section |
| `interview_tracker` | `interviews/tracker.json` | Company, role, stage, next step, date |
| `news_feed` | Live API fetch | World news headlines (client-side or server-proxied) |
| `pnl_summary` | `pnl/2026.csv` | Monthly PnL bar/sparkline, YTD total (no sensitive detail) |

### Project Detail Cards

| Card Type | Data Source | Description |
|---|---|---|
| `kanban_board` | `projects/{slug}/kanban.json` | Drag-drop task board (SortableJS + HTMX) |
| `meeting_minutes` | `projects/{slug}/meetings/*.md` | List of meetings, expandable, latest on top |
| `risks` | `projects/{slug}/status.json` | Risk register table |
| `links` | `projects/{slug}/links.json` | Links to files/docs with existence check |
| `timeline` | `projects/{slug}/status.json` | Key milestones and dates |

---

## Data Structure

```
dashboard/
  server.py                  # aiohttp entry point
  templates/
    base.html                # layout shell (nav, theme, CDN links)
    pages/
      overview.html           # overview dashboard page
      project_detail.html     # per-project page
      pnl.html                # PnL page
    cards/
      project_status.html     # each card is a Jinja2 partial
      project_todos.html
      side_venture.html
      interview_tracker.html
      news_feed.html
      pnl_summary.html
      kanban_board.html
      meeting_minutes.html
      risks.html
      links.html
      timeline.html
  cards/
    __init__.py
    project_status.py         # data loader for each card type
    project_todos.py
    side_venture.py
    interview_tracker.py
    news_feed.py
    pnl_summary.py
    kanban_board.py
    meeting_minutes.py
    risks.py
    links.py
    timeline.py
  static/
    style.css                 # minimal overrides if needed
  config.json                 # defines which cards on which pages, order
  data/
    projects/
      project-alpha/
        status.json           # status, todos, risks, milestones
        kanban.json           # kanban columns and tasks
        links.json            # file links [{name, path, type}]
        meetings/
          2026-03-20.md
          2026-03-13.md
      project-beta/
        ...
    ventures/
      side-hustle/
        status.json
    interviews/
      tracker.json
    pnl/
      2026.csv
```

---

## Config Format (`config.json`)

```json
{
  "theme": "dark",
  "overview": {
    "cards": [
      { "type": "project_status", "slug": "project-alpha", "size": "md" },
      { "type": "project_status", "slug": "project-beta", "size": "md" },
      { "type": "project_status", "slug": "project-gamma", "size": "md" },
      { "type": "project_todos", "slug": "project-alpha", "size": "lg" },
      { "type": "side_venture", "slug": "side-hustle", "size": "md" },
      { "type": "interview_tracker", "size": "md" },
      { "type": "news_feed", "size": "md" },
      { "type": "pnl_summary", "size": "sm" }
    ]
  },
  "project_detail": {
    "cards": [
      { "type": "kanban_board" },
      { "type": "meeting_minutes" },
      { "type": "risks" },
      { "type": "links" },
      { "type": "timeline" }
    ]
  }
}
```

---

## Data Formats

### `status.json` (per project)

```json
{
  "name": "Project Alpha",
  "status": "on-track",
  "owner": "Me",
  "todos": [
    { "task": "Finalize API spec", "due": "2026-03-28", "done": false },
    { "task": "Review PR #42", "due": "2026-03-25", "done": true }
  ],
  "risks": [
    { "risk": "Vendor delay on API keys", "severity": "high", "mitigation": "Escalate to PM" }
  ],
  "milestones": [
    { "name": "MVP", "date": "2026-04-15" },
    { "name": "Beta", "date": "2026-06-01" }
  ]
}
```

### `kanban.json`

```json
{
  "columns": [
    {
      "name": "Backlog",
      "tasks": [
        { "id": "t1", "title": "Design DB schema", "priority": "high" }
      ]
    },
    {
      "name": "In Progress",
      "tasks": [
        { "id": "t2", "title": "Build auth flow", "priority": "medium" }
      ]
    },
    {
      "name": "Done",
      "tasks": []
    }
  ]
}
```

### `links.json`

```json
[
  { "name": "Architecture Deck", "path": "D:/Projects/alpha/arch-deck.pptx", "type": "pptx" },
  { "name": "Requirements Doc", "path": "D:/Projects/alpha/requirements.docx", "type": "docx" },
  { "name": "Figma Mockup", "url": "https://figma.com/file/abc123", "type": "url" }
]
```

### `tracker.json` (interviews)

```json
{
  "interviews": [
    {
      "company": "Acme Corp",
      "role": "Senior Engineer",
      "stage": "Technical Round",
      "date": "2026-03-30",
      "notes": "Focus on system design",
      "next_step": "Panel interview"
    }
  ]
}
```

### `2026.csv` (PnL)

```csv
month,revenue,expenses,pnl
Jan,5000,3200,1800
Feb,5500,3100,2400
Mar,4800,3300,1500
```

---

## Key Patterns

### Card as Jinja2 Partial (HTMX lazy-load)

Overview page loads card shells, HTMX fetches card content:

```html
<!-- overview.html -->
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
  {% for card in cards %}
  <div hx-get="/card/{{ card.type }}/{{ card.slug }}"
       hx-trigger="load"
       hx-swap="innerHTML"
       class="card bg-base-200 shadow-xl">
    <span class="loading loading-spinner"></span>
  </div>
  {% endfor %}
</div>
```

### File Link with Existence Check

Server checks if file exists, template shows status:

```html
<!-- links.html -->
{% for link in links %}
<a href="file:///{{ link.path }}" class="flex items-center gap-2">
  <span class="badge {{ 'badge-success' if link.exists else 'badge-error' }}">
    {{ link.type }}
  </span>
  {{ link.name }}
  {% if not link.exists %}
    <span class="text-error text-xs">(missing)</span>
  {% endif %}
</a>
{% endfor %}
```

### Kanban Drag-Drop (SortableJS + HTMX)

```html
<!-- kanban_board.html -->
<div class="flex gap-4 overflow-x-auto">
  {% for col in columns %}
  <div class="kanban-column min-w-64"
       hx-post="/kanban/{{ slug }}/reorder"
       hx-trigger="end"
       hx-swap="none">
    <h3 class="font-bold mb-2">{{ col.name }}</h3>
    <div class="sortable space-y-2" data-column="{{ col.name }}">
      {% for task in col.tasks %}
      <div class="card bg-base-100 p-3 cursor-move" data-id="{{ task.id }}">
        <input type="hidden" name="task" value="{{ task.id }}">
        {{ task.title }}
        <span class="badge badge-sm">{{ task.priority }}</span>
      </div>
      {% endfor %}
    </div>
  </div>
  {% endfor %}
</div>

<script>
document.querySelectorAll('.sortable').forEach(el => {
  new Sortable(el, { group: 'kanban', animation: 150 });
});
</script>
```

---

## Reference Repos

| Repo | What to borrow |
|---|---|
| [sunscrapers/fastapi-htmx-daisyui](https://github.com/sunscrapers/fastapi-htmx-daisyui) | HTMX + DaisyUI + Jinja2 wiring pattern |
| [volfpeter/fastapi-htmx-tailwind-example](https://github.com/volfpeter/fastapi-htmx-tailwind-example) | Dashboard layout, SSE, dynamic dialogs |
| [derhedwig/kanban](https://github.com/derhedwig/kanban) | Kanban board with HTMX |
| [HTMX Sortable example](https://htmx.org/examples/sortable/) | SortableJS + HTMX drag-drop recipe |
| [daisyUI + HTMX guide](https://daisyui.com/docs/install/htmx/) | Integration setup |
| [aio-libs/aiohttp-jinja2](https://github.com/aio-libs/aiohttp-jinja2) | Jinja2 renderer for aiohttp |
| [create-aio-app](https://github.com/aio-libs/create-aio-app) | aiohttp project scaffold |

---

## Startup

```bash
# Install
pip install aiohttp aiohttp-jinja2

# Run
python server.py
# → opens http://localhost:8080
```
