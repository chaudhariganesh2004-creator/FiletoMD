"""
Local development web server for Doc2MD.
Serves public/index.html at / and delegates /api/convert to api/convert.py.

Run: python app.py --host 127.0.0.1 --port 8765
"""

from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer
from pathlib import Path

from api.convert import handler as ApiHandler

PUBLIC_INDEX = Path(__file__).resolve().parent / "public" / "index.html"


class LocalConverterHandler(ApiHandler):
    """Local HTTP handler combining static public/index.html and /api/convert."""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = PUBLIC_INDEX.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/api/convert":
            super().do_GET()
            return

        self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/api/convert":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return
        super().do_POST()


def main() -> None:
    parser = argparse.ArgumentParser(description="Doc2MD Local Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), LocalConverterHandler)
    print(f"Doc2MD running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
