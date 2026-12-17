"""
Vercel Python Serverless Function for FiletoMD (ASGI entrypoint: api.convert:app).
Converts uploaded documents into clean Markdown using Microsoft's MIT-licensed MarkItDown
with resilient PDF fallback and zero-retention temp cleanup.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from markitdown import MarkItDown

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))
MAX_UPLOAD_BYTES = (4 if IS_VERCEL else 50) * 1024 * 1024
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

# Silence noisy pdfminer font descriptor warnings during conversion
logging.getLogger("pdfminer").setLevel(logging.ERROR)

_CONVERTER: MarkItDown | None = None


def get_converter() -> MarkItDown:
    """Lazily initialize the MarkItDown converter once per warm serverless instance."""
    global _CONVERTER
    if _CONVERTER is None:
        _CONVERTER = MarkItDown()
    return _CONVERTER


def resolve_public_file(req_path: str) -> Path | None:
    """Safely resolve clean URLs and static assets inside public/."""
    clean_path = (req_path or "").lstrip("/")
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


def _fallback_pdf_extract(tmp_path: str) -> str:
    """Fallback text extraction with pdfminer if MarkItDown's pdfplumber pass errors on a font/page."""
    from pdfminer.high_level import extract_text

    return extract_text(tmp_path) or ""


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

        markdown_text = ""
        try:
            result = get_converter().convert(tmp_path)
            markdown_text = result.text_content or ""
        except Exception as primary_exc:
            err_lower = str(primary_exc).lower()
            if "password" in err_lower or "encrypted" in err_lower:
                return 422, {
                    "ok": False,
                    "error": "This PDF is password-protected or encrypted. Unlock it before converting.",
                }
            if suffix == ".pdf":
                markdown_text = _fallback_pdf_extract(tmp_path)
            else:
                raise primary_exc

        if suffix == ".pdf" and not markdown_text.strip():
            markdown_text = (
                "<!-- No selectable text was found in this PDF. "
                "It may consist of scanned images without an embedded text layer. -->\n"
            )

        return 200, {
            "ok": True,
            "sourceName": safe_name,
            "filename": f"{stem}.md",
            "bytesIn": len(data),
            "markdown": markdown_text,
        }
    except Exception as exc:
        err_lower = str(exc).lower()
        if "password" in err_lower or "encrypted" in err_lower:
            return 422, {
                "ok": False,
                "error": "This PDF is password-protected or encrypted. Unlock it before converting.",
            }
        return 500, {"ok": False, "error": f"Conversion failed: {type(exc).__name__}: {exc}"}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


app = FastAPI(title="FiletoMD API", docs_url=None, redoc_url=None)


def _json_response(status: int, payload: dict[str, object]) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content=payload,
        headers={
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@app.exception_handler(Exception)
async def _unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    return _json_response(
        500,
        {"ok": False, "error": f"Unexpected server error: {type(exc).__name__}: {exc}"},
    )


@app.get("/api/convert")
async def api_health() -> JSONResponse:
    return _json_response(
        200,
        {
            "ok": True,
            "service": "filetomd",
            "environment": "vercel" if IS_VERCEL else "local",
            "maxUploadBytes": MAX_UPLOAD_BYTES,
            "maxUploadMb": round(MAX_UPLOAD_BYTES / (1024 * 1024)),
            "supportedExtensions": sorted(ALLOWED_EXTENSIONS),
        },
    )


@app.post("/api/convert")
async def api_convert(request: Request) -> JSONResponse:
    raw_len = (request.headers.get("content-length") or "").strip()
    if raw_len.isdigit() and int(raw_len) > MAX_UPLOAD_BYTES:
        limit_mb = round(MAX_UPLOAD_BYTES / (1024 * 1024), 1)
        return _json_response(
            413,
            {"ok": False, "error": f"File exceeds {limit_mb} MB upload limit."},
        )

    data = await request.body()
    raw_name = request.headers.get("x-filename", "upload.txt")
    status, payload = convert_file_bytes(data, raw_name, max_bytes=MAX_UPLOAD_BYTES)
    return _json_response(status, payload)


@app.get("/", response_model=None)
@app.get("/{full_path:path}", response_model=None)
async def serve_static(full_path: str = "") -> Response:
    target = resolve_public_file(full_path)
    if target is None:
        return _json_response(404, {"ok": False, "error": "Not found"})
    ctype = CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
    return FileResponse(
        path=target,
        media_type=ctype,
        headers={"X-Content-Type-Options": "nosniff"},
    )
