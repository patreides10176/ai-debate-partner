"""Start Debate Partner and open the bundled UI."""

import argparse
import os
import threading
import webbrowser

from app import __version__
from app.runtime import apply_config_to_environ, config_file, ensure_config


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="debate-partner",
        description="Run Debate Partner and open it in a browser.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000).")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not open a browser.",
    )
    parser.add_argument(
        "--show-config",
        action="store_true",
        help="Print the config file path and exit.",
    )
    parser.add_argument("--version", action="version", version=f"debate-partner {__version__}")
    args = parser.parse_args(argv)

    if args.show_config:
        print(ensure_config())
        return

    path = apply_config_to_environ()
    url = f"http://{_browser_host(args.host)}:{args.port}/"
    print(f"Config: {path}")
    print(f"Database: {_database_location()}")
    print(f"Open {url}")
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    import uvicorn

    uvicorn.run("app.main:app", host=args.host, port=args.port, log_level="info")


def _browser_host(host: str) -> str:
    if host in {"0.0.0.0", "::"}:
        return "127.0.0.1"
    return host


def _database_location() -> str:
    url = os.environ.get("DATABASE_URL", "")
    if url.startswith("sqlite:///"):
        return url.removeprefix("sqlite:///")
    return url or str(config_file())
