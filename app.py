"""
Local development web server for FiletoMD.
Serves static SEO pages/assets from public/ and delegates /api/convert to api/convert.py.

Run: python app.py --host 127.0.0.1 --port 8765
"""

from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from api.convert import handler as ApiHandler

PUBLIC_DIR = (Path(__file__).resolve().parent / "public").resolve()

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
}


def resolve_public_file(req_path: str) -> Path | None:
    """Safely resolve clean URLs and static assets inside public/."""
    clean_path = urlparse(req_path).path.lstrip("/")
    if not clean_path:
        clean_path = "index.html"

    candidates = [PUBLIC_DIR / clean_path]
    if "." not in Path(clean_path).name:
        candidates.append(PUBLIC_DIR / f"{clean_path}.html")

    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved.is_relative_to(PUBLIC_DIR) and resolved.is_file():
            return resolved
    return None


class LocalConverterHandler(ApiHandler):
    """Local HTTP handler combining clean-URL static public/ serving and /api/convert."""

    def do_GET(self) -> None:
        if urlparse(self.path).path == "/api/convert":
            super().do_GET()
            return

        target = resolve_public_file(self.path)
        if target is None:
            self._send_json(404, {"ok": False, "error": "Not found"})
            return

        body = target.read_bytes()
        ctype = CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/convert":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return
        super().do_POST()


def main() -> None:
    parser = argparse.ArgumentParser(description="FiletoMD Local Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), LocalConverterHandler)
    print(f"FiletoMD running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
