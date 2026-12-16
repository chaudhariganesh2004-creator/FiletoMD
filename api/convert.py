"""
Vercel Python Serverless Function for FiletoMD (entrypoint: api.convert:handler).
Serves /api/convert and safely falls back to clean-URL static files in public/.
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote, urlparse

from markitdown import MarkItDown

MAX_UPLOAD_BYTES = 4 * 1024 * 1024  # 4 MB safe margin under Vercel's 4.5 MB payload cap
PUBLIC_DIR = (Path(__file__).resolve().parent.parent / "public").resolve()

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".xls",
    ".html",
    ".htm",
    ".csv",
    ".json",
    ".xml",
    ".txt",
    ".md",
    ".zip",
    ".msg",
}

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
}

_CONVERTER: MarkItDown | None = None


def get_converter() -> MarkItDown:
    """Lazily initialize the MarkItDown converter once per warm serverless instance."""
    global _CONVERTER
    if _CONVERTER is None:
        _CONVERTER = MarkItDown()
    return _CONVERTER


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


def sanitize_filename(raw_name: str) -> tuple[str, str, str]:
    """Return a safe (filename, stem, lowercase_suffix) tuple without directory components."""
    decoded = unquote(raw_name or "").strip()
    base = Path(decoded.replace("\\", "/")).name or "upload.txt"
    clean = re.sub(r"[^\w.\- ]+", "_", base).strip() or "upload.txt"
    suffix = Path(clean).suffix.lower()
    stem = Path(clean).stem or "converted"
    return clean, stem, suffix


def convert_file_bytes(
    data: bytes,
    raw_filename: str,
    *,
    max_bytes: int = MAX_UPLOAD_BYTES,
) -> tuple[int, dict[str, object]]:
    """Validate an uploaded file buffer, convert it to Markdown, and delete temp storage."""
    if not data:
        return 400, {"ok": False, "error": "Empty file payload."}
    if len(data) > max_bytes:
        limit_mb = round(max_bytes / (1024 * 1024), 1)
        return 413, {"ok": False, "error": f"File exceeds {limit_mb} MB upload limit."}

    safe_name, stem, suffix = sanitize_filename(raw_filename)
    if suffix not in ALLOWED_EXTENSIONS:
        return 415, {
            "ok": False,
            "error": f"Unsupported file extension '{suffix or 'none'}'.",
            "supportedExtensions": sorted(ALLOWED_EXTENSIONS),
        }

    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(data)
            tmp_path = tmp.name

        result = get_converter().convert(tmp_path)
        return 200, {
            "ok": True,
            "sourceName": safe_name,
            "filename": f"{stem}.md",
            "bytesIn": len(data),
            "markdown": result.text_content or "",
        }
    except Exception as exc:  # pragma: no cover - runtime parser failure
        return 500, {"ok": False, "error": f"Conversion failed: {exc}"}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


class handler(BaseHTTPRequestHandler):
    """Vercel-compatible BaseHTTPRequestHandler for FiletoMD."""

    max_upload_bytes = MAX_UPLOAD_BYTES

    def _send_bytes(self, status: int, content_type: str, body: bytes, *, no_store: bool = False) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if no_store:
            self.send_header("Cache-Control", "no-store")
        if status >= 400:
            self.send_header("Connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self._send_bytes(status, "application/json; charset=utf-8", encoded, no_store=True)

    def do_GET(self) -> None:
        req_path = urlparse(self.path).path
        if req_path == "/api/convert":
            self._send_json(
                200,
                {
                    "ok": True,
                    "service": "filetomd",
                    "maxUploadBytes": self.max_upload_bytes,
                    "supportedExtensions": sorted(ALLOWED_EXTENSIONS),
                },
            )
            return

        target = resolve_public_file(req_path)
        if target is None:
            self._send_json(404, {"ok": False, "error": "Not found"})
            return

        ctype = CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self._send_bytes(200, ctype, target.read_bytes())

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/convert":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return

        raw_len = self.headers.get("Content-Length", "").strip()
        if not raw_len.isdigit():
            self._send_json(400, {"ok": False, "error": "Missing or invalid Content-Length."})
            return

        length = int(raw_len)
        if length <= 0:
            self._send_json(400, {"ok": False, "error": "Empty file payload."})
            return
        if length > self.max_upload_bytes:
            limit_mb = round(self.max_upload_bytes / (1024 * 1024), 1)
            self._send_json(
                413,
                {"ok": False, "error": f"File exceeds {limit_mb} MB serverless upload limit."},
            )
            return

        raw_name = self.headers.get("X-Filename", "upload.txt")
        data = self.rfile.read(length)
        status, payload = convert_file_bytes(
            data, raw_name, max_bytes=self.max_upload_bytes
        )
        self._send_json(status, payload)

    def log_message(self, format: str, *args: object) -> None:
        return
