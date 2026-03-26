"""Scan the themos/ folder for venture data — reads from disk every time."""
import re
import logging
from pathlib import Path
from config import get_path

log = logging.getLogger(__name__)


def _themos_dir():
    return get_path("themos")


def _parse_status(concept_path: Path) -> str:
    """Extract the Phase value from a concept.md file."""
    try:
        text = concept_path.read_text(encoding="utf-8")
        # Match **Phase: Something**
        m = re.search(r"\*\*Phase:\s*(.+?)\*\*", text)
        if m:
            raw = m.group(1).strip().lower()
            # Normalise to known statuses
            if "active" in raw or "prototype" in raw or "development" in raw:
                return "active"
            elif "planning" in raw or "plan" in raw:
                return "planning"
            elif "paused" in raw or "hold" in raw:
                return "paused"
            elif "done" in raw or "complete" in raw or "launched" in raw:
                return "done"
            return raw  # return as-is if unrecognised
    except Exception as e:
        log.warning("Could not parse status from %s: %s", concept_path, e)
    return "unknown"


def _parse_name(concept_path: Path) -> str:
    """Extract the H1 title from a concept.md file."""
    try:
        for line in concept_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()
    except Exception:
        pass
    return concept_path.parent.name  # fallback to folder name


def get_themos_ventures():
    """Return list of ventures by scanning themos/ subfolders on disk.

    Each entry: { name, folder, status }
    """
    if not _themos_dir().is_dir():
        return []

    ventures = []
    for child in sorted(_themos_dir().iterdir()):
        if not child.is_dir():
            continue
        concept = child / "concept.md"
        if concept.exists():
            ventures.append({
                "name": _parse_name(concept),
                "folder": child.name,
                "status": _parse_status(concept),
            })
        else:
            # Folder exists but no concept.md — still list it
            ventures.append({
                "name": child.name,
                "folder": child.name,
                "status": "unknown",
            })
    return ventures


def get_themos_stats():
    """Return summary counts from disk scan."""
    ventures = get_themos_ventures()
    active = sum(1 for v in ventures if v["status"] == "active")
    planning = sum(1 for v in ventures if v["status"] == "planning")
    paused = sum(1 for v in ventures if v["status"] == "paused")
    done = sum(1 for v in ventures if v["status"] == "done")
    return {
        "total": len(ventures),
        "active": active,
        "planning": planning,
        "paused": paused,
        "done": done,
        "ventures": ventures,
    }
