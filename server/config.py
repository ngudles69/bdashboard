"""Central config loader — reads config.json once, resolves all paths."""
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)

CONFIG_FILE = Path(__file__).parent.parent / "config.json"
DASHBOARD_ROOT = Path(__file__).parent.parent          # dashboard/
PROJECT_ROOT = DASHBOARD_ROOT.parent                   # brianling/

_config = None


def _load():
    global _config
    if _config is not None:
        return _config

    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            _config = json.load(f)
        log.info("Config loaded from %s", CONFIG_FILE)
    else:
        log.warning("Config not found at %s — using defaults", CONFIG_FILE)
        _config = {}
    return _config


def get_server_config():
    """Return server host/port settings."""
    cfg = _load()
    srv = cfg.get("server", {})
    return {
        "host": srv.get("host", "localhost"),
        "port": srv.get("port", 3030),
    }


def get_path(key: str) -> Path:
    """Resolve a named path from config.

    Paths in config.json are relative to config.json's parent (dashboard/).
    Returns an absolute resolved Path.
    """
    cfg = _load()
    paths = cfg.get("paths", {})
    raw = paths.get(key, "")

    if raw:
        p = (DASHBOARD_ROOT / raw).resolve()
    else:
        # Defaults if not in config
        defaults = {
            "work": PROJECT_ROOT / "work",
            "themos": PROJECT_ROOT / "themos",
            "candidates": PROJECT_ROOT / "candidates",
        }
        p = defaults.get(key, PROJECT_ROOT / key).resolve()

    return p


def reload():
    """Force reload config from disk."""
    global _config
    _config = None
    return _load()
