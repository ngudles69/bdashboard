"""Scan the candidates/ folder for pipeline data — reads from disk every time."""
import re
import logging
from pathlib import Path
from config import get_path

log = logging.getLogger(__name__)


def _candidates_dir():
    return get_path("candidates")


def _parse_field(text: str, field: str) -> str:
    """Extract a ## Field value from markdown."""
    pattern = rf"^##\s+{re.escape(field)}\s*\n+(.+)"
    m = re.search(pattern, text, re.MULTILINE)
    if m:
        return m.group(1).strip()
    return ""


def get_candidates():
    """Return list of candidates by scanning candidates/ subfolders on disk.

    Each entry: { name, role, stage, next_step }
    """
    if not _candidates_dir().is_dir():
        return []

    candidates = []
    for child in sorted(_candidates_dir().iterdir()):
        if not child.is_dir():
            continue

        name = child.name
        role = ""
        stage = ""
        next_step = ""

        profile = child / "aidata" / "PROFILE.md"
        if profile.exists():
            try:
                text = profile.read_text(encoding="utf-8")
                role = _parse_field(text, "Role")
                stage = _parse_field(text, "Stage")
                next_step = _parse_field(text, "Next Step")
            except Exception as e:
                log.warning("Could not parse %s: %s", profile, e)

        candidates.append({
            "name": name,
            "role": role or "—",
            "stage": stage or "—",
            "next_step": next_step or "—",
        })

    return candidates
