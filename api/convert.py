"""
Vercel Python Serverless Function for FiletoMD (ASGI entrypoint: api.convert:app).
Uses lightweight, serverless-safe Python parsers (lazy-loaded per format) so
Vercel Lambda cold starts stay fast (~18 MB total) with zero native ML crashes.
"""

from __future__ import annotations

import csv
import io
import json
import logging
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import unquote
import zipfile

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response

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

logging.getLogger("pdfminer").setLevel(logging.ERROR)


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


def _format_gfm_table(rows: list[list[object]]) -> str:
    """Render a 2D list of cells into a clean GitHub-Flavored Markdown pipe table."""
    clean_rows = [
        [str("" if cell is None else cell).replace("\n", " ").replace("|", "\\|").strip() for cell in row]
        for row in rows
    ]
    non_empty = [r for r in clean_rows if any(c for c in r)]
    if not non_empty:
        return ""
    width = max(len(r) for r in non_empty)
    padded = [r + [""] * (width - len(r)) for r in non_empty]
    header = "| " + " | ".join(padded[0]) + " |"
    sep = "| " + " | ".join(["---"] * width) + " |"
    body = ["| " + " | ".join(r) + " |" for r in padded[1:]]
    return "\n".join([header, sep, *body])


def _decode_text(data: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _convert_pdf(path: str) -> str:
    from pdfminer.high_level import extract_text

    text = extract_text(path) or ""
    # Normalize form-feeds into clean section spacing while keeping paragraphs readable
    text = text.replace("\x0c", "\n\n").strip()
    if not text:
        return (
            "<!-- No selectable text was found in this PDF. "
            "It may consist of scanned images without an embedded text layer. -->\n"
        )
    return re.sub(r"\n{3,}", "\n\n", text) + "\n"


def _convert_docx(path: str) -> str:
    import mammoth
    from markdownify import markdownify

    with open(path, "rb") as f:
        html = mammoth.convert_to_html(f).value or ""
    return markdownify(html, heading_style="ATX").strip() + "\n"


def _convert_xlsx(path: str) -> str:
    import openpyxl

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sections: list[str] = []
    try:
        for name in wb.sheetnames:
            ws = wb[name]
            rows = list(ws.iter_rows(values_only=True))
            table = _format_gfm_table([list(r) for r in rows])
            if table:
                sections.append(f"## {name}\n\n{table}")
    finally:
        wb.close()
    return ("\n\n".join(sections) + "\n") if sections else ""


def _convert_xls(path: str) -> str:
    import xlrd

    wb = xlrd.open_workbook(path)
    sections: list[str] = []
    for sheet in wb.sheets():
        rows = [sheet.row_values(r) for r in range(sheet.nrows)]
        table = _format_gfm_table(rows)
        if table:
            sections.append(f"## {sheet.name}\n\n{table}")
    return ("\n\n".join(sections) + "\n") if sections else ""


def _convert_csv(data: bytes) -> str:
    text = _decode_text(data)
    rows = list(csv.reader(io.StringIO(text)))
    return (_format_gfm_table([list(r) for r in rows]) + "\n") if rows else ""


def _convert_pptx(path: str) -> str:
    from pptx import Presentation

    prs = Presentation(path)
    slides_out: list[str] = []
    for idx, slide in enumerate(prs.slides, start=1):
        parts: list[str] = [f"## Slide {idx}"]
        for shape in slide.shapes:
            if shape.has_text_frame:
                txt = "\n".join(
                    p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip()
                )
                if txt:
                    parts.append(txt)
            if shape.has_table:
                tbl_rows = [[c.text for c in r.cells] for r in shape.table.rows]
                tbl_md = _format_gfm_table(tbl_rows)
                if tbl_md:
                    parts.append(tbl_md)
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                parts.append(f"### Notes\n\n{notes}")
        if len(parts) > 1:
            slides_out.append("\n\n".join(parts))
    return ("\n\n".join(slides_out) + "\n") if slides_out else ""


def _convert_html(data: bytes) -> str:
    from bs4 import BeautifulSoup
    from markdownify import markdownify

    soup = BeautifulSoup(_decode_text(data), "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    body_html = str(soup.body or soup)
    md = markdownify(body_html, heading_style="ATX").strip()
    if title and not md.startswith(f"# {title}"):
        md = f"# {title}\n\n{md}" if md else f"# {title}"
    return (md + "\n") if md else ""


def _convert_xml(data: bytes) -> str:
    from defusedxml import ElementTree

    text = _decode_text(data)
    ElementTree.fromstring(text.encode("utf-8"))
    return f"```xml\n{text.strip()}\n```\n"


def _convert_json(data: bytes) -> str:
    text = _decode_text(data)
    parsed = json.loads(text)
    pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
    return f"```json\n{pretty}\n```\n"


def _convert_msg(path: str) -> str:
    import olefile

    if not olefile.isOleFile(path):
        raise ValueError("Invalid Outlook .msg OLE container.")
    parts: list[str] = []
    with olefile.OleFileIO(path) as ole:
        for stream_name, label in (
            ("__substg1.0_0037001F", "Subject"),
            ("__substg1.0_0C1A001F", "From"),
            ("__substg1.0_1000001F", "Body"),
        ):
            if ole.exists(stream_name):
                raw = ole.openstream(stream_name).read()
                txt = raw.decode("utf-16-le", errors="ignore").strip("\x00 \r\n")
                if txt:
                    parts.append(f"## {label}\n\n{txt}" if label != "Subject" else f"# {txt}")
    return ("\n\n".join(parts) + "\n") if parts else ""


def _convert_zip(path: str) -> str:
    sections: list[str] = []
    max_entries = 40
    max_total_bytes = 12 * 1024 * 1024
    total_read = 0

    with zipfile.ZipFile(path, "r") as zf:
        for idx, info in enumerate(zf.infolist()):
            if info.is_dir():
                continue
            if idx >= max_entries:
                sections.append("> Archive truncated after 40 entries.")
                break
            member_ext = Path(info.filename).suffix.lower()
            if member_ext == ".zip" or member_ext not in ALLOWED_EXTENSIONS:
                continue
            if info.file_size > MAX_UPLOAD_BYTES or total_read + info.file_size > max_total_bytes:
                continue
            total_read += info.file_size
            member_bytes = zf.read(info.filename)
            status, res = convert_file_bytes(
                member_bytes, Path(info.filename).name, max_bytes=MAX_UPLOAD_BYTES
            )
            if status == 200 and res.get("markdown"):
                sections.append(f"# {info.filename}\n\n{str(res['markdown']).strip()}")

    return ("\n\n---\n\n".join(sections) + "\n") if sections else "<!-- No convertible files found inside archive. -->\n"


def _dispatch_conversion(data: bytes, tmp_path: str, suffix: str) -> str:
    if suffix == ".pdf":
        return _convert_pdf(tmp_path)
    if suffix == ".docx":
        return _convert_docx(tmp_path)
    if suffix == ".xlsx":
        return _convert_xlsx(tmp_path)
    if suffix == ".xls":
        return _convert_xls(tmp_path)
    if suffix == ".csv":
        return _convert_csv(data)
    if suffix == ".pptx":
        return _convert_pptx(tmp_path)
    if suffix in (".html", ".htm"):
        return _convert_html(data)
    if suffix == ".xml":
        return _convert_xml(data)
    if suffix == ".json":
        return _convert_json(data)
    if suffix in (".txt", ".md"):
        return _decode_text(data)
    if suffix == ".msg":
        return _convert_msg(tmp_path)
    if suffix == ".zip":
        return _convert_zip(tmp_path)
    raise ValueError(f"Unsupported extension: {suffix}")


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

        markdown_text = _dispatch_conversion(data, tmp_path, suffix)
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
