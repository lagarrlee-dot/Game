"""
server.py
----------
This module provides a very simple HTTP API for the Funhouse Casino
game. It exposes two endpoints:

    POST /spin
        Perform a spin using the game logic. The server records the
        outcome (win or lose) in a local SQLite database and returns
        the symbols and result in JSON format.

    GET /stats
        Retrieve cumulative statistics of wins and losses as JSON.

The server uses Python's built‑in `http.server` module to avoid
external dependencies. You can run it with:

    python server.py --port 8000

By default it listens on port 8000 on all interfaces. The database is
stored in `game.db` alongside this script. Because this server is
intended only for demonstration and local use, no security measures
have been implemented. Do not expose it to untrusted networks.
"""

from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Tuple

# When this module is executed as a script, Python does not treat the
# containing directory as a package, so relative imports (from . import ...)
# would fail. To allow both package-relative and direct execution, we
# manipulate sys.path to include the directory of this file. Then we
# import the local modules normally.
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database  # type: ignore  # noqa: E402
import game  # type: ignore  # noqa: E402


DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game.db")


class SlotServerHandler(BaseHTTPRequestHandler):
    """HTTP request handler for slot machine API."""

    def _set_headers(self, status_code: int = 200, content_type: str = "application/json") -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/stats":
            stats = database.get_stats(DB_NAME)
            self._set_headers()
            self.wfile.write(json.dumps(stats).encode())
        else:
            self._set_headers(404, "text/plain")
            self.wfile.write(b"Not Found")

    def do_POST(self) -> None:
        if self.path == "/spin":
            # Perform spin
            symbols, is_win = game.perform_spin()
            outcome = "win" if is_win else "lose"
            database.record_spin(DB_NAME, outcome)
            response = {"symbols": symbols, "result": outcome}
            self._set_headers()
            self.wfile.write(json.dumps(response).encode())
        else:
            self._set_headers(404, "text/plain")
            self.wfile.write(b"Not Found")

    # Suppress logging to stderr
    def log_message(self, format: str, *args) -> None:  # noqa: D401
        """Override to silence default logging."""
        return


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    """Initialise the database and start the HTTP server."""
    # Ensure database exists
    database.init_db(DB_NAME)
    server_address: Tuple[str, int] = (host, port)
    with HTTPServer(server_address, SlotServerHandler) as httpd:
        print(f"Starting Funhouse Casino server on {host}:{port}...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Funhouse Casino API server")
    parser.add_argument("--host", default="0.0.0.0", help="Host/IP to bind the server (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    args = parser.parse_args()
    run_server(args.host, args.port)