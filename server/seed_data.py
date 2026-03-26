"""Seed the dashboard database with realistic sample data."""
import sqlite3
from pathlib import Path
from database import get_connection, init_db


def seed():
    init_db()
    conn = get_connection()

    # Check if already seeded
    count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
    if count > 0:
        print(f"Database already has {count} projects — skipping seed.")
        conn.close()
        return

    print("Seeding database...")

    # ── Projects ──
    projects = [
        ("cmaas", "CMaaS", "on-track", "Brian"),
        ("ntuc", "NTUC FairPrice", "on-track", "Brian"),
        ("abc", "ABC Corp", "at-risk", "Brian"),
        ("xyz", "XYZ Fintech", "on-track", "Brian"),
    ]
    for slug, name, status, owner in projects:
        conn.execute(
            "INSERT INTO projects (slug, name, status, owner) VALUES (?, ?, ?, ?)",
            (slug, name, status, owner),
        )
    conn.commit()

    # Get project IDs
    pid = {}
    for row in conn.execute("SELECT id, slug FROM projects"):
        pid[row["slug"]] = row["id"]

    # ── Todos ──
    # 4 past due, 2 urgent (due today/tomorrow), 20 normal (future/no date)
    todos = [
        # Past due (4)
        (pid["cmaas"], "Deliver revised wireframes to TechCorp", "2026-03-18", 0),
        (pid["ntuc"], "Send user testing report to Linda", "2026-03-20", 0),
        (pid["abc"], "Submit revised budget for wayfinding scope", "2026-03-22", 0),
        (pid["xyz"], "Share competitive analysis deck", "2026-03-19", 0),
        # Urgent - due today/tomorrow (2)
        (pid["cmaas"], "Prepare design review presentation", "2026-03-26", 0),
        (pid["abc"], "Finalize Concept B direction with Michael", "2026-03-27", 0),
        # Normal - future dates (12)
        (pid["cmaas"], "Update component library for dashboard", "2026-03-31", 0),
        (pid["cmaas"], "Create mobile wireframes", "2026-04-02", 0),
        (pid["cmaas"], "Design system color tokens", "2026-04-07", 0),
        (pid["ntuc"], "Deliver app wireframes", "2026-04-01", 0),
        (pid["ntuc"], "Loyalty program flow mockups", "2026-04-05", 0),
        (pid["ntuc"], "In-store touchpoint concepts", "2026-04-10", 0),
        (pid["abc"], "Wayfinding icon set design", "2026-04-03", 0),
        (pid["abc"], "Digital signage content templates", "2026-04-08", 0),
        (pid["abc"], "Employee app onboarding flow", "2026-04-12", 0),
        (pid["xyz"], "Finalize MVP wireframes", "2026-04-02", 0),
        (pid["xyz"], "Onboarding flow UI design", "2026-04-08", 0),
        (pid["xyz"], "Dashboard screen high-fidelity", "2026-04-14", 0),
        # Normal - no date (8)
        (pid["cmaas"], "Prototype interactive walkthrough", None, 0),
        (pid["cmaas"], "Accessibility audit checklist", None, 0),
        (pid["ntuc"], "Checkout flow optimization research", None, 0),
        (pid["ntuc"], "Design handoff documentation", None, 0),
        (pid["abc"], "Floor identity color system", None, 0),
        (pid["abc"], "Lobby digital canvas storyboard", None, 0),
        (pid["xyz"], "Transaction flow edge cases", None, 0),
        (pid["xyz"], "Investor demo prototype", None, 0),
    ]
    for project_id, task, due, done in todos:
        conn.execute(
            "INSERT INTO todos (project_id, task, due, done) VALUES (?, ?, ?, ?)",
            (project_id, task, due, done),
        )

    # ── Risks ──
    risks = [
        (pid["cmaas"], "API documentation delay from TechCorp", "medium", "Follow up weekly with CTO"),
        (pid["cmaas"], "Scope creep on mobile requirements", "low", "Stick to agreed SOW scope"),
        (pid["ntuc"], "Loyalty program API not ready for integration", "medium", "Design with mock data first"),
        (pid["ntuc"], "Stakeholder alignment on checkout flow", "low", "Schedule alignment workshop"),
        (pid["abc"], "Budget overrun on wayfinding scope", "high", "Propose phased delivery approach"),
        (pid["abc"], "Timeline slip risk - 1-2 weeks", "high", "Prioritize critical floors first"),
        (pid["abc"], "Vendor availability for signage production", "medium", "Get quotes from 3 vendors early"),
        (pid["xyz"], "Founders adding features beyond MVP scope", "medium", "Maintain strict parking lot list"),
        (pid["xyz"], "Regulatory compliance for fintech flows", "high", "Engage compliance advisor early"),
    ]
    for project_id, risk, severity, mitigation in risks:
        conn.execute(
            "INSERT INTO risks (project_id, risk, severity, mitigation) VALUES (?, ?, ?, ?)",
            (project_id, risk, severity, mitigation),
        )

    # ── Milestones ──
    milestones = [
        (pid["cmaas"], "Wireframe Sign-off", "2026-03-31"),
        (pid["cmaas"], "UI Design Complete", "2026-04-14"),
        (pid["cmaas"], "Design System Delivery", "2026-04-28"),
        (pid["cmaas"], "Final Prototype Handoff", "2026-05-12"),
        (pid["ntuc"], "App Wireframes Delivery", "2026-04-01"),
        (pid["ntuc"], "Visual Design Approval", "2026-04-15"),
        (pid["ntuc"], "Prototype & User Testing", "2026-04-28"),
        (pid["abc"], "Concept Final Approval", "2026-03-28"),
        (pid["abc"], "Detailed Design Complete", "2026-04-11"),
        (pid["abc"], "Production Files Handoff", "2026-04-25"),
        (pid["xyz"], "MVP Wireframes Complete", "2026-04-02"),
        (pid["xyz"], "UI Design - Core Flows", "2026-04-16"),
        (pid["xyz"], "Investor Demo Ready", "2026-04-28"),
    ]
    for project_id, name, dt in milestones:
        conn.execute(
            "INSERT INTO milestones (project_id, name, date) VALUES (?, ?, ?)",
            (project_id, name, dt),
        )

    # ── Interviews (candidates being hired at Design Sojourn) ──
    interviews = [
        ("Wendy", "Junior Designer", "Portfolio Review", "2026-03-28", "Strong visual design. Referral from David.", "Schedule design exercise for Apr 1"),
        ("Wendy", "Junior Designer", "Initial Screen", "2026-03-20", "Good culture fit, keen learner.", "Send portfolio review brief"),
    ]
    for company, role, stage, dt, notes, next_step in interviews:
        conn.execute(
            "INSERT INTO interviews (company, role, stage, date, notes, next_step) VALUES (?, ?, ?, ?, ?, ?)",
            (company, role, stage, dt, notes, next_step),
        )

    # ── Ventures ──
    ventures = [
        ("ai-design-tool", "AI Design Critique Tool", "active", "Brian"),
        ("design-system-kit", "Design System Starter Kit", "active", "Brian"),
        ("workshop-platform", "Workshop Platform", "planning", "Brian"),
    ]
    for slug, name, status, owner in ventures:
        conn.execute(
            "INSERT INTO ventures (slug, name, status, owner) VALUES (?, ?, ?, ?)",
            (slug, name, status, owner),
        )

    # ── PnL ──
    pnl_data = [
        ("Jan", 2026, 28000, 12000, 16000),
        ("Feb", 2026, 35000, 14000, 21000),
        ("Mar", 2026, 42000, 15500, 26500),
    ]
    for month, year, rev, exp, pnl in pnl_data:
        conn.execute(
            "INSERT INTO pnl (month, year, revenue, expenses, pnl) VALUES (?, ?, ?, ?, ?)",
            (month, year, rev, exp, pnl),
        )

    # ── Meetings (recent entries for activity feed) ──
    meetings = [
        (pid["cmaas"], "2026-03-24", "Design review with TechCorp. Dashboard layout approved."),
        (pid["cmaas"], "2026-03-17", "Sprint review. User research phase completed."),
        (pid["cmaas"], "2026-03-10", "Project kickoff with TechCorp."),
        (pid["ntuc"], "2026-03-22", "Stakeholder update. Journey maps presented."),
        (pid["ntuc"], "2026-03-14", "User testing session. 8 participants."),
        (pid["abc"], "2026-03-25", "Design workshop. Concept B selected."),
        (pid["abc"], "2026-03-18", "Site visit to One-North HQ."),
        (pid["xyz"], "2026-03-25", "Concept review with founders."),
        (pid["xyz"], "2026-03-20", "Product strategy workshop."),
    ]
    for project_id, dt, content in meetings:
        conn.execute(
            "INSERT INTO meetings (project_id, date, content) VALUES (?, ?, ?)",
            (project_id, dt, content),
        )

    # ── Links ──
    links = [
        (pid["cmaas"], "Scope of Work", "../../work/CMaas/Scope of Work/CMaas_SOW_v1.0.md", None, "file"),
        (pid["cmaas"], "Figma - Dashboard", None, "https://figma.com/file/cmaas-dashboard", "url"),
        (pid["ntuc"], "Scope of Work", "../../work/NTUC/Scope of Work/NTUC_SOW_v2.1.md", None, "file"),
        (pid["ntuc"], "Figma - App Redesign", None, "https://figma.com/file/ntuc-app", "url"),
        (pid["abc"], "Scope of Work", "../../work/ABC/Scope of Work/ABC_SOW_v1.0.md", None, "file"),
        (pid["abc"], "Miro - Workshop Board", None, "https://miro.com/board/abc-workshop", "url"),
        (pid["xyz"], "Scope of Work", "../../work/XYZ/Scope of Work/XYZ_SOW_v0.5.md", None, "file"),
        (pid["xyz"], "Figma - MVP Screens", None, "https://figma.com/file/xyz-mvp", "url"),
    ]
    for project_id, name, path, url, link_type in links:
        conn.execute(
            "INSERT INTO links (project_id, name, path, url, type) VALUES (?, ?, ?, ?, ?)",
            (project_id, name, path, url, link_type),
        )

    conn.commit()
    conn.close()
    print("Database seeded successfully!")
    print(f"  - {len(projects)} projects")
    print(f"  - {len(todos)} todos (4 past due, 2 urgent, 20 normal)")
    print(f"  - {len(risks)} risks")
    print(f"  - {len(milestones)} milestones")
    print(f"  - {len(interviews)} interviews")
    print(f"  - {len(ventures)} ventures")
    print(f"  - {len(pnl_data)} PnL entries")
    print(f"  - {len(meetings)} meeting records")
    print(f"  - {len(links)} project links")


if __name__ == "__main__":
    seed()
