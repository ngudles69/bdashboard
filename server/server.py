import asyncio
import signal
import logging
from datetime import datetime, timezone
from pathlib import Path

import aiohttp_jinja2
import jinja2
from aiohttp import web
from config import get_server_config
from database import init_db
from routes import setup_routes

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

_srv = get_server_config()
HOST = _srv["host"]
PORT = _srv["port"]
BASE_DIR = Path(__file__).parent.parent
WEB_DIR = BASE_DIR / "web"


async def on_startup(app):
    app["start_time_utc"] = datetime.now(timezone.utc)
    app["start_time_local"] = datetime.now().astimezone()
    app["critical_errors"] = []
    init_db()
    log.info("Server starting on http://%s:%s", HOST, PORT)


async def on_cleanup(app):
    log.info("Server shutting down...")


def create_app():
    app = web.Application()
    aiohttp_jinja2.setup(app, loader=jinja2.FileSystemLoader(str(WEB_DIR)))
    app.router.add_static("/static/css", str(WEB_DIR / "css"))
    app.router.add_static("/static/js", str(WEB_DIR / "js"))
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    setup_routes(app)
    return app


def main():
    app = create_app()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    runner = web.AppRunner(app)
    loop.run_until_complete(runner.setup())

    site = web.TCPSite(runner, HOST, PORT)
    loop.run_until_complete(site.start())

    log.info("Press Ctrl+C to stop")

    shutdown_event = asyncio.Event()

    def _signal_handler():
        log.info("Caught shutdown signal")
        shutdown_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _signal_handler)
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            signal.signal(sig, lambda s, f: _signal_handler())

    try:
        loop.run_until_complete(shutdown_event.wait())
    except KeyboardInterrupt:
        log.info("KeyboardInterrupt received")
    finally:
        log.info("Cleaning up...")
        loop.run_until_complete(runner.cleanup())
        loop.close()
        log.info("Shutdown complete")


if __name__ == "__main__":
    main()
