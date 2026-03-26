from datetime import date, datetime, timezone
from pathlib import Path

import aiohttp_jinja2
from aiohttp import web
from database import get_connection
from market import get_market_data
from themos import get_themos_stats
from candidates import get_candidates


def format_uptime(delta):
    total_seconds = int(delta.total_seconds())
    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    return " ".join(parts)


# ─── JSON status endpoint ───
async def status(request):
    app = request.app
    start_utc = app["start_time_utc"]
    start_local = app["start_time_local"]
    now_utc = datetime.now(timezone.utc)
    uptime = format_uptime(now_utc - start_utc)
    errors = app["critical_errors"]
    return web.json_response({
        "status": "OK" if not errors else "ERROR",
        "service": "dashboard",
        "start_time_utc": start_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "start_time_local": start_local.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "uptime": uptime,
        "critical_errors": errors,
    })


# ─── HTMX: uptime text (for stat card) ───
async def uptime_text(request):
    app = request.app
    start_utc = app["start_time_utc"]
    now_utc = datetime.now(timezone.utc)
    uptime = format_uptime(now_utc - start_utc)
    return web.Response(text=f"Up {uptime}", content_type="text/html")


# ─── HTMX: server status widget (right sidebar) ───
async def status_widget(request):
    app = request.app
    start_utc = app["start_time_utc"]
    now_utc = datetime.now(timezone.utc)
    uptime = format_uptime(now_utc - start_utc)
    errors = app["critical_errors"]
    ok = not errors
    dot = "status-online" if ok else "status-error"
    label = "Online" if ok else "Error"
    err_c = "color:#4ade80;" if ok else "color:#f87171;"

    html = f"""
    <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.65rem;">
        <span class="{dot}"></span>
        <span style="font-size:0.8rem;color:rgba(255,255,255,0.75);font-weight:500;">{label}</span>
    </div>
    <div style="display:flex;flex-direction:column;gap:0.4rem;">
        <div style="display:flex;justify-content:space-between;">
            <span style="font-size:0.7rem;color:rgba(255,255,255,0.25);">Uptime</span>
            <span style="font-size:0.7rem;color:rgba(255,255,255,0.55);font-variant-numeric:tabular-nums;">{uptime}</span>
        </div>
        <div style="display:flex;justify-content:space-between;">
            <span style="font-size:0.7rem;color:rgba(255,255,255,0.25);">Started</span>
            <span style="font-size:0.7rem;color:rgba(255,255,255,0.55);">{request.app['start_time_local'].strftime('%H:%M GMT+8')}</span>
        </div>
        <div style="display:flex;justify-content:space-between;">
            <span style="font-size:0.7rem;color:rgba(255,255,255,0.25);">Errors</span>
            <span style="font-size:0.7rem;{err_c}">{len(errors)}</span>
        </div>
    </div>"""
    return web.Response(text=html, content_type="text/html")


# ─── HTMX: key events widget (right sidebar) ───
async def events_widget(request):
    conn = get_connection()
    try:
        today = date.today().isoformat()
        rows = conn.execute(
            """SELECT m.name AS title, m.date, p.name AS project
               FROM milestones m JOIN projects p ON m.project_id = p.id
               WHERE m.date >= ?
               ORDER BY m.date ASC LIMIT 5""",
            (today,),
        ).fetchall()

        if not rows:
            return web.Response(
                text='<div style="font-size:0.75rem;color:rgba(255,255,255,0.2);text-align:center;padding:0.5rem;">No upcoming events</div>',
                content_type="text/html",
            )

        colors = ["#7c5cfc", "#f59e0b", "#22c55e", "#3b82f6", "#e879f9"]
        items = []
        for i, row in enumerate(rows):
            c = colors[i % len(colors)]
            items.append(f"""
            <div class="event-item">
                <span class="event-dot" style="background:{c};"></span>
                <div class="event-item-content">
                    <div class="event-item-title">{row['title']}</div>
                    <div class="event-item-time">{row['project']} &middot; {row['date']}</div>
                </div>
            </div>""")
        return web.Response(text="".join(items), content_type="text/html")
    finally:
        conn.close()


# ─── HTMX: todos widget (right sidebar) ───
async def todos_widget(request):
    conn = get_connection()
    try:
        today = date.today().isoformat()
        rows = conn.execute(
            """SELECT t.task, t.due, p.name AS project_name
               FROM todos t JOIN projects p ON t.project_id = p.id
               WHERE t.done = 0
               ORDER BY t.due ASC NULLS LAST LIMIT 6""",
        ).fetchall()

        if not rows:
            return web.Response(
                text='<div style="font-size:0.75rem;color:rgba(255,255,255,0.2);text-align:center;padding:0.5rem;">All clear</div>',
                content_type="text/html",
            )

        items = []
        for row in rows:
            overdue = bool(row["due"] and row["due"] < today)
            cls = "todo-due overdue" if overdue else "todo-due"
            due_text = row["due"] or ""
            items.append(f"""
            <div class="todo-item">
                <div class="todo-checkbox"></div>
                <div>
                    <div class="todo-text">{row['task']}</div>
                    <div class="{cls}">{row['project_name']}{(' &middot; ' + due_text) if due_text else ''}</div>
                </div>
            </div>""")
        return web.Response(text="".join(items), content_type="text/html")
    finally:
        conn.close()


# ─── Dashboard index ───
@aiohttp_jinja2.template("index.html")
async def index(request):
    conn = get_connection()
    try:
        today = date.today().isoformat()

        # Slug → folder name mapping
        slug_to_folder = {
            "cmaas": "CMaas", "ntuc": "NTUC", "abc": "ABC", "xyz": "XYZ",
        }

        # Projects with counts
        projects = []
        for row in conn.execute("SELECT id, slug, name, status, owner FROM projects"):
            pid = row["id"]
            todo_count = conn.execute(
                "SELECT COUNT(*) FROM todos WHERE project_id=? AND done=0", (pid,)
            ).fetchone()[0]
            risk_count = conn.execute(
                "SELECT COUNT(*) FROM risks WHERE project_id=?", (pid,)
            ).fetchone()[0]
            projects.append({
                "slug": row["slug"], "name": row["name"], "status": row["status"],
                "owner": row["owner"], "todo_count": todo_count, "risk_count": risk_count,
                "folder": "work/" + slug_to_folder.get(row["slug"], row["slug"]),
            })

        # Open todos
        todos = []
        for row in conn.execute(
            """SELECT t.task, t.due, p.name AS project_name
               FROM todos t JOIN projects p ON t.project_id = p.id
               WHERE t.done = 0
               ORDER BY t.due ASC NULLS LAST LIMIT 10"""
        ):
            overdue = bool(row["due"] and row["due"] < today)
            todos.append({
                "task": row["task"], "due": row["due"],
                "project_name": row["project_name"], "overdue": overdue,
            })

        # Candidates — read from candidates/ folder on disk
        interviews = get_candidates()

        # Ventures — read from themos/ folder on disk
        themos = get_themos_stats()
        ventures = themos["ventures"]

        # Recent meetings (activity)
        meetings = []
        for row in conn.execute(
            """SELECT m.date, m.content, p.name AS project_name
               FROM meetings m JOIN projects p ON m.project_id = p.id
               ORDER BY m.date DESC LIMIT 8"""
        ):
            meetings.append(dict(row))

        # ── Aggregated stats ──
        open_todos = conn.execute("SELECT COUNT(*) FROM todos WHERE done=0").fetchone()[0]
        overdue_todos = conn.execute(
            "SELECT COUNT(*) FROM todos WHERE done=0 AND due < ?", (today,)
        ).fetchone()[0]
        # Urgent = due today or tomorrow
        tomorrow = date.today().isoformat()  # simplification — "today" is urgent enough
        urgent_todos = conn.execute(
            "SELECT COUNT(*) FROM todos WHERE done=0 AND due >= ? AND due <= date(?, '+1 day')",
            (today, today),
        ).fetchone()[0]
        normal_todos = open_todos - overdue_todos - urgent_todos

        total_risks = conn.execute("SELECT COUNT(*) FROM risks").fetchone()[0]
        high_risks = conn.execute("SELECT COUNT(*) FROM risks WHERE severity='high'").fetchone()[0]
        medium_risks = conn.execute("SELECT COUNT(*) FROM risks WHERE severity='medium'").fetchone()[0]
        low_risks = conn.execute("SELECT COUNT(*) FROM risks WHERE severity='low'").fetchone()[0]

        # Project status breakdown
        on_track = conn.execute("SELECT COUNT(*) FROM projects WHERE status='on-track'").fetchone()[0]
        at_risk = conn.execute("SELECT COUNT(*) FROM projects WHERE status='at-risk'").fetchone()[0]
        blocked = conn.execute("SELECT COUNT(*) FROM projects WHERE status='blocked'").fetchone()[0]
        done = conn.execute("SELECT COUNT(*) FROM projects WHERE status='done'").fetchone()[0]

        stats = {
            "projects": len(projects),
            "open_todos": open_todos,
            "overdue_todos": overdue_todos,
            "urgent_todos": urgent_todos,
            "normal_todos": normal_todos,
            "ventures": themos["total"],
            "interviews": len(interviews),
            "themos_active": themos["active"],
            "themos_due": themos["planning"],
            "risks": total_risks,
            "high_risks": high_risks,
            "medium_risks": medium_risks,
            "low_risks": low_risks,
            "on_track": on_track,
            "at_risk": at_risk,
            "blocked": blocked,
            "done": done,
        }
    finally:
        conn.close()

    return {
        "stats": stats,
        "projects": projects,
        "todos": todos,
        "interviews": interviews,
        "ventures": ventures,
        "meetings": meetings,
    }


async def header_status_dot(request):
    """Tiny dot for header button only."""
    errors = request.app["critical_errors"]
    cls = "status-online" if not errors else "status-error"
    return web.Response(text=f'<span class="{cls}"></span>', content_type="text/html")


async def server_status_card(request):
    """Return inline HTML for the server summary card value."""
    errors = request.app["critical_errors"]
    if errors:
        return web.Response(
            text='<span class="status-error"></span> ERROR',
            content_type="text/html",
        )
    return web.Response(
        text='<span class="status-online"></span> ONLINE',
        content_type="text/html",
    )


async def market_api(request):
    """Return live market data as JSON."""
    data = await get_market_data()
    return web.json_response(data)


async def open_folder(request):
    """Open a project folder in the OS file manager (Explorer/Finder)."""
    import subprocess, platform
    from config import get_path, PROJECT_ROOT

    raw = request.query.get("path", "")
    if not raw:
        return web.json_response({"error": "No path specified"}, status=400)

    # Resolve: first segment maps to a config path key, rest is relative
    parts = raw.replace("\\", "/").split("/", 1)
    base_key = parts[0]        # e.g. "work", "themos", "candidates", "dashboard"
    sub_path = parts[1] if len(parts) > 1 else ""

    try:
        base_dir = get_path(base_key)
    except Exception:
        base_dir = PROJECT_ROOT / base_key

    target = (base_dir / sub_path).resolve()

    # Security: must stay under project root
    if not str(target).startswith(str(PROJECT_ROOT.resolve())):
        return web.json_response({"error": "Invalid path"}, status=400)
    if not target.is_dir():
        return web.json_response({"error": f"Folder not found: {target}"}, status=404)

    try:
        if platform.system() == "Windows":
            # Use os.startfile on Windows — more reliable than explorer subprocess
            import os
            os.startfile(str(target))
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return web.json_response({"ok": True, "path": str(target)})
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)


@aiohttp_jinja2.template("settings.html")
async def settings_page(request):
    from config import get_path
    config_paths = {}
    for key in ["work", "themos", "candidates"]:
        config_paths[key] = str(get_path(key))
    return {"config_paths": config_paths}


async def favicon(request):
    raise web.HTTPNoContent()


def setup_routes(app):
    # Pages
    app.router.add_get("/", index)
    app.router.add_get("/settings", settings_page)
    app.router.add_get("/favicon.ico", favicon)
    # API
    app.router.add_get("/status", status)
    # API
    app.router.add_get("/api/market", market_api)
    app.router.add_get("/open-folder", open_folder)
    # HTMX widget fragments
    app.router.add_get("/header-status-dot", header_status_dot)
    app.router.add_get("/server-status-card", server_status_card)
    app.router.add_get("/uptime-text", uptime_text)
    app.router.add_get("/status-widget", status_widget)
    app.router.add_get("/events-widget", events_widget)
    app.router.add_get("/todos-widget", todos_widget)
