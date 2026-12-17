"""
Generates FiletoMD's complete portal static pages and sitemap.xml inside public/.
Single source of truth for navigation, interactive workbench, pipeline explainer,
format capability matrix, API docs, JSON-LD schema, and legal attribution.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
DEFAULT_SITE_ORIGIN = "https://filetomd.vercel.app"
GITHUB_URL = "https://github.com/chaudhariganesh2004-creator/FiletoMD"


@dataclass(frozen=True)
class PageSpec:
    slug: str
    filename: str
    nav_label: str
    title: str
    description: str
    h1: str
    subtitle: str
    bullets: tuple[str, ...]
    drop_title: str
    drop_hint: str
    accept: str
    default_matrix: str
    faqs: tuple[tuple[str, str], ...]
    is_api_docs: bool = False


PAGES: tuple[PageSpec, ...] = (
    PageSpec(
        slug="/",
        filename="index.html",
        nav_label="All Files",
        title="FiletoMD — Free PDF, Word, Excel & File to Markdown Converter",
        description="Convert PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, ZIP, and MSG files into clean Markdown (.md) instantly for AI prompts, RAG pipelines, Obsidian, and Notion.",
        h1="Convert messy files into clean, AI-ready Markdown.",
        subtitle="Drop PDFs, Word documents, Excel spreadsheets, PowerPoint decks, or HTML files and get structured Markdown in seconds — zero sign-up, zero storage.",
        bullets=(
            "Preserves headings, lists, and GitHub-Flavored pipe tables",
            "Reduces boilerplate markup before feeding ChatGPT, Claude, or RAG stores",
            "Processes transiently up to 4 MB and deletes /tmp uploads immediately",
        ),
        drop_title="Drop any file here or click to browse",
        drop_hint="Supports .pdf, .docx, .pptx, .xlsx, .xls, .html, .htm, .csv, .json, .xml, .txt, .md, .zip, .msg",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="pdf",
        faqs=(
            ("Which file formats can FiletoMD convert to Markdown?", "FiletoMD converts .pdf, .docx, .pptx, .xlsx, .xls, .html, .htm, .csv, .json, .xml, .txt, .md, .zip, and .msg files into clean .md."),
            ("Are uploaded files stored, logged, or used for training?", "No. Uploaded files are written to an ephemeral temp file for conversion and deleted immediately inside a finally block with no-store headers."),
            ("Is FiletoMD an official Microsoft product?", "No. FiletoMD is an independent, unofficial open-source web utility powered by Microsoft's MIT-licensed MarkItDown library."),
        ),
    ),
    PageSpec(
        slug="/pdf-to-markdown",
        filename="pdf-to-markdown.html",
        nav_label="PDF",
        title="PDF to Markdown Converter Online Free | FiletoMD",
        description="Convert PDF files to clean Markdown (.md) online for free. Extract readable headings and structured text for ChatGPT, Claude, RAG pipelines, and Obsidian.",
        h1="Convert PDF documents into clean Markdown.",
        subtitle="Turn research papers, technical manuals, invoices, and multi-page PDFs into structured .md text ready for LLMs, vector stores, and Markdown notes.",
        bullets=(
            "Extracts logical reading flow instead of broken PDF line wraps",
            "Inspect Raw .md or Rendered Preview side by side before downloading",
            "Transient 4 MB serverless processing with zero account walls",
        ),
        drop_title="Drop a PDF document here or click to browse",
        drop_hint="Focused on .pdf (also accepts .docx, .pptx, .xlsx, .html, .csv)",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="pdf",
        faqs=(
            ("How do I convert a PDF to Markdown online?", "Drop your .pdf file (up to 4 MB) into the workbench above, review Raw or Rendered Markdown, and copy or download the .md file."),
            ("Why convert PDFs to Markdown for RAG and LLMs?", "Raw PDF layout coordinates confuse language models and inflate token usage; Markdown keeps headings and structure compact."),
            ("Why is uploads capped at 4 MB?", "FiletoMD runs on serverless Python functions with a 4.5 MB HTTP body ceiling, ensuring fast stateless conversions with zero database persistence."),
        ),
    ),
    PageSpec(
        slug="/word-to-markdown",
        filename="word-to-markdown.html",
        nav_label="Word",
        title="Word (DOCX) to Markdown Converter Online Free | FiletoMD",
        description="Convert Microsoft Word (.docx) files into clean GitHub-Flavored Markdown (.md). Preserve headings, lists, links, emphasis, and tables without Office installed.",
        h1="Convert Word (.docx) files to clean Markdown.",
        subtitle="Map Word Heading styles, nested bullet lists, emphasis, and tables straight into portable .md files for GitHub, Notion, Hugo, and Obsidian.",
        bullets=(
            "Converts Heading 1-6 styles into standard # Markdown syntax",
            "Preserves numbered steps, nested lists, and inline links cleanly",
            "Instant Raw & Rendered Preview with one-click .md export",
        ),
        drop_title="Drop a Word (.docx) file here or click to browse",
        drop_hint="Focused on .docx (also accepts .pdf, .pptx, .xlsx, .html)",
        accept=".docx,.pdf,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="docx",
        faqs=(
            ("Can I convert .docx files to GitHub-Flavored Markdown?", "Yes. FiletoMD extracts Word headings, paragraphs, emphasis, lists, links, and tables into clean Markdown."),
            ("Do I need Microsoft Word or LibreOffice installed?", "No. Upload any .docx document directly from Windows, macOS, Linux, or mobile browsers."),
            ("Are confidential contracts or resumes kept on the server?", "No. Temporary files exist only during conversion and are removed immediately afterward."),
        ),
    ),
    PageSpec(
        slug="/excel-to-markdown",
        filename="excel-to-markdown.html",
        nav_label="Excel",
        title="Excel (XLSX) & CSV to Markdown Table Converter | FiletoMD",
        description="Convert Excel workbooks (.xlsx, .xls) and CSV spreadsheets into clean GitHub-Flavored Markdown pipe tables (.md) for docs, PRs, Notion, and LLM prompts.",
        h1="Convert Excel & CSV sheets into Markdown tables.",
        subtitle="Turn .xlsx workbooks, legacy .xls files, and .csv exports into structured GitHub-Flavored pipe tables that render cleanly in GitHub, Notion, and AI chats.",
        bullets=(
            "Formats rows and columns into crisp | Header | pipe tables",
            "Handles multi-sheet Excel workbooks plus plain .csv datasets",
            "Strips heavy OOXML styling so LLMs read tabular metrics accurately",
        ),
        drop_title="Drop an Excel (.xlsx / .xls) or CSV file here",
        drop_hint="Focused on .xlsx, .xls, .csv (also accepts .pdf, .docx, .json)",
        accept=".xlsx,.xls,.csv,.pdf,.docx,.pptx,.html,.htm,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="xlsx",
        faqs=(
            ("Does FiletoMD support both .xlsx and legacy .xls files?", "Yes. Modern .xlsx workbooks, legacy .xls spreadsheets, and .csv files are all supported."),
            ("Do converted Markdown tables work in GitHub and Notion?", "Yes. Output uses standard GFM pipe-table syntax with alignment separator rows."),
            ("Can I test a spreadsheet right now without uploading mine?", "Click the Revenue CSV sample button inside the workbench to inspect a live table conversion."),
        ),
    ),
    PageSpec(
        slug="/html-to-markdown",
        filename="html-to-markdown.html",
        nav_label="HTML",
        title="HTML to Markdown Converter Online Free | FiletoMD",
        description="Convert HTML pages (.html, .htm) into crisp Markdown (.md). Strip boilerplate tags while preserving semantic headings, anchor links, lists, and code.",
        h1="Convert HTML markup into clean Markdown.",
        subtitle="Turn saved .html and .htm web pages into lightweight Markdown (.md) ready for Astro, Next.js MDX, Hugo, Jekyll, and documentation repositories.",
        bullets=(
            "Converts semantic tags into Markdown headings, links, and lists",
            "Strips noisy wrapper markup and boilerplate containers cleanly",
            "Direct file upload prevents SSRF issues and crawler blocks",
        ),
        drop_title="Drop an HTML (.html / .htm) file here or click to browse",
        drop_hint="Focused on .html, .htm (also accepts .xml, .json, .pdf, .docx)",
        accept=".html,.htm,.pdf,.docx,.pptx,.xlsx,.xls,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="html",
        faqs=(
            ("Does HTML to Markdown keep headings and links intact?", "Yes. Semantic headings, paragraphs, lists, and anchor links map cleanly into Markdown."),
            ("Can I test HTML conversion immediately?", "Click the Release HTML sample preset in the workbench to watch a live HTML-to-Markdown conversion."),
            ("Why convert uploaded HTML files instead of scraping URLs?", "Uploading saved HTML files guarantees deterministic parsing and eliminates remote SSRF risk."),
        ),
    ),
    PageSpec(
        slug="/ppt-to-markdown",
        filename="ppt-to-markdown.html",
        nav_label="PowerPoint",
        title="PowerPoint (PPTX) to Markdown Converter Online Free | FiletoMD",
        description="Convert PowerPoint (.pptx) slide decks into structured Markdown (.md) outlines, bullet lists, tables, and presenter notes for AI summarization.",
        h1="Convert PowerPoint (.pptx) decks to Markdown.",
        subtitle="Extract slide titles, nested bullet points, embedded tables, and speaker notes from .pptx presentations into concise, readable Markdown (.md).",
        bullets=(
            "Turns slide-by-slide outlines into clean Markdown sections",
            "Makes large pitch or training decks easy to summarize with LLMs",
            "One-click Copy or Download .md with zero sign-up",
        ),
        drop_title="Drop a PowerPoint (.pptx) file here or click to browse",
        drop_hint="Focused on .pptx (also accepts .pdf, .docx, .xlsx, .html)",
        accept=".pptx,.pdf,.docx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="pptx",
        faqs=(
            ("Does FiletoMD extract text from PowerPoint .pptx slides?", "Yes. Slide headings, body bullets, tables, and speaker notes convert into Markdown."),
            ("Can I paste the converted deck into Notion or Obsidian?", "Yes. Standard headings and bullet lists import cleanly into Notion, Obsidian, and GitHub."),
            ("Is there any account requirement or file retention?", "No account is needed, and temporary files are removed immediately after processing."),
        ),
    ),
    PageSpec(
        slug="/api-docs",
        filename="api-docs.html",
        nav_label="API Docs",
        title="FiletoMD Developer API & Self-Hosting Docs | FiletoMD",
        description="Integrate FiletoMD's stateless Python serverless POST /api/convert endpoint with curl or Python requests, or deploy your own MIT-licensed instance on Vercel.",
        h1="Stateless HTTP API for file-to-Markdown pipelines.",
        subtitle="Call POST /api/convert with raw binary bytes and an X-Filename header, or fork the MIT repository and deploy to Vercel in one click.",
        bullets=(
            "Single POST /api/convert endpoint returning clean JSON + Markdown",
            "Strict extension allowlist, filename sanitization, and 4 MB ceiling",
            "Zero database state — ephemeral /tmp deleted inside finally blocks",
        ),
        drop_title="Test POST /api/convert directly in the workbench",
        drop_hint="Drop any supported file (max 4 MB) to inspect live /api/convert latency and JSON output",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        default_matrix="pdf",
        faqs=(
            ("What headers does POST /api/convert require?", "Send Content-Type: application/octet-stream, X-Filename: <your-file.ext>, and raw file bytes in the request body."),
            ("What HTTP status codes should my client handle?", "200 (converted), 400 (empty/missing Content-Length), 413 (> 4 MB), 415 (unsupported file extension), and 500 (parser error)."),
            ("Can I deploy FiletoMD on my own Vercel account?", "Yes. Fork the MIT repo, import into Vercel, and keep default settings (public/ static + api/convert.py)."),
        ),
        is_api_docs=True,
    ),
)

PIPELINE_STEPS = (
    (
        "ingest",
        "01",
        "Validate & Sanitize",
        "Edge-safe intake before parsing",
        "Every upload is checked against a strict 4.0 MB payload cap (safely under Vercel's 4.5 MB ceiling), stripped of any directory path components via Path.name, and matched against a 14-extension allowlist.",
        "REQUEST HEADERS\nPOST /api/convert\nX-Filename: ../../reports/Q4-Invoice.pdf\nContent-Length: 412800  (<= 4,194,304 bytes OK)\n\nSANITIZED\nsafe_name -> \"Q4-Invoice.pdf\"\nsuffix    -> \".pdf\" (allowlisted)",
    ),
    (
        "parse",
        "02",
        "MarkItDown Engine",
        "Format-aware extraction in /tmp",
        "The verified buffer is written to an isolated tempfile and routed through Microsoft's MIT-licensed MarkItDown parser (pdfminer.six, mammoth, openpyxl, python-pptx, beautifulsoup4).",
        "RUNTIME PIPELINE\ntmp_path = tempfile.NamedTemporaryFile(suffix='.pdf')\nmarkdown = MarkItDown().convert(tmp_path).text_content\n\nPARSERS BUNDLED\n.pdf  -> pdfminer.six / pdfplumber\n.docx -> mammoth + lxml\n.xlsx -> openpyxl + pandas\n.pptx -> python-pptx",
    ),
    (
        "diff",
        "03",
        "Before vs. After",
        "Strip markup noise for AI & docs",
        "Heavy PDF layout streams and Office XML tags bloat LLM context windows. FiletoMD emits compact GitHub-Flavored Markdown with headings, pipe tables, and lists intact.",
        "BEFORE (HTML / Office XML clutter)\n<table class=\"MsoTableGrid\"><tr><td width=\"210\"><p>\n  <span style=\"font-size:11pt\">Q4 Revenue</span>\n</p></td><td>$198,500</td></tr></table>\n\nAFTER (FiletoMD Output)\n| Metric | Value |\n| --- | --- |\n| Q4 Revenue | $198,500 |",
    ),
    (
        "scrub",
        "04",
        "Zero Retention",
        "Immediate temp file cleanup",
        "Conversion responses include Cache-Control: no-store and X-Content-Type-Options: nosniff, while the finally block deletes the temporary file immediately before returning JSON.",
        "RESPONSE & CLEANUP\nfinally:\n    if tmp_path and os.path.exists(tmp_path):\n        os.remove(tmp_path)\n\nHTTP/1.1 200 OK\nCache-Control: no-store\nX-Content-Type-Options: nosniff",
    ),
)

FORMAT_SPECS = (
    ("pdf", "PDF Documents", ".pdf", "pdfminer.six + pdfplumber", "Reading order, paragraphs, headings, extracted text", "ChatGPT, Claude, RAG chunkers, research notes", "/pdf-to-markdown"),
    ("docx", "Microsoft Word", ".docx", "mammoth + lxml", "Heading 1-6 hierarchy, bold/italic, lists, links, tables", "GitHub READMEs, Notion, Obsidian, static docs", "/word-to-markdown"),
    ("xlsx", "Excel & CSV", ".xlsx / .xls / .csv", "openpyxl + xlrd + pandas", "Workbook sheets, header rows, GFM pipe tables", "Data summaries, AI analysis, GitHub PR tables", "/excel-to-markdown"),
    ("pptx", "PowerPoint Decks", ".pptx", "python-pptx", "Slide titles, bullet hierarchies, tables, speaker notes", "Meeting recaps, executive summaries, LLM prompts", "/ppt-to-markdown"),
    ("html", "Web & Data Markup", ".html / .htm / .xml / .json", "beautifulsoup4 + markdownify + defusedxml", "Headings, anchor links, lists, code blocks, structured nodes", "Hugo, Astro, Next.js MDX, legacy doc migrations", "/html-to-markdown"),
    ("archive", "Archives & Outlook", ".zip / .msg", "markitdown + olefile", "Archive member extraction and email subject/body headers", "Support ticket ingestion and batch doc inspection", "/"),
)


def render_pipeline_section() -> str:
    tabs = []
    panels = []
    for idx, (pid, step, name, title, desc, code) in enumerate(PIPELINE_STEPS):
        active = idx == 0
        tabs.append(
            f'<button type="button" role="tab" aria-selected="{"true" if active else "false"}" '
            f'data-pipe="{pid}" class="pipe-tab{" active" if active else ""}">'
            f'<span class="pipe-step">STEP {step}</span>'
            f'<span class="pipe-name">{escape(name)}</span>'
            f'</button>'
        )
        panels.append(
            f'<div data-pipe-panel="{pid}" class="pipeline-stage{"" if active else " hidden"}">'
            f'<div class="pipe-copy">'
            f'<h3>{escape(title)}</h3>'
            f'<p>{escape(desc)}</p>'
            f'<a class="btn" href="/api-docs">Read API &amp; Security Specs</a>'
            f'</div>'
            f'<div class="pipe-code"><pre><code>{escape(code)}</code></pre></div>'
            f'</div>'
        )
    return (
        '<section class="section-band" id="how-it-works">\n'
        '  <div class="container">\n'
        '    <div class="section-head">\n'
        '      <h2>Built for deterministic, zero-retention file parsing.</h2>\n'
        '      <p>Follow the four-stage stateless pipeline from raw upload to clean Markdown without storing user files.</p>\n'
        '    </div>\n'
        '    <div class="pipeline-shell">\n'
        '      <div class="pipeline-tabs" role="tablist" aria-label="Conversion pipeline stages">\n        '
        + "\n        ".join(tabs)
        + "\n      </div>\n      "
        + "\n      ".join(panels)
        + "\n    </div>\n  </div>\n</section>"
    )


def render_format_matrix(default_key: str) -> str:
    buttons = []
    panels = []
    for key, label, exts, parser, output_desc, dest, href in FORMAT_SPECS:
        active = key == default_key
        buttons.append(
            f'<button type="button" role="tab" aria-selected="{"true" if active else "false"}" '
            f'data-format="{key}" class="matrix-btn{" active" if active else ""}">'
            f'<span>{escape(label)}</span>'
            f'<span class="matrix-ext">{escape(exts)}</span>'
            f'</button>'
        )
        panels.append(
            f'<article data-format-panel="{key}" class="matrix-detail{"" if active else " hidden"}">'
            f'<h3>{escape(label)} ({escape(exts)})</h3>'
            f'<p>Dedicated converter tuned for clean Markdown extraction and low token overhead.</p>'
            f'<table class="spec-table">'
            f'<tr><th>Parser Engine</th><td><code>{escape(parser)}</code></td></tr>'
            f'<tr><th>Preserved Output</th><td>{escape(output_desc)}</td></tr>'
            f'<tr><th>Best Used For</th><td>{escape(dest)}</td></tr>'
            f'<tr><th>Max Payload</th><td>4.0 MB (stateless /tmp)</td></tr>'
            f'</table>'
            f'<a class="btn primary" href="{href}">Open {escape(label)} Converter</a>'
            f'</article>'
        )
    return (
        '<section class="section-band alt" id="formats">\n'
        '  <div class="container">\n'
        '    <div class="section-head">\n'
        '      <h2>Inspect supported parsers by document type.</h2>\n'
        '      <p>Each format uses a specialized open-source Python parser bundled under permissive MIT and BSD licenses.</p>\n'
        '    </div>\n'
        '    <div class="matrix-grid">\n'
        '      <div class="matrix-list" role="tablist" aria-label="Document format specifications">\n        '
        + "\n        ".join(buttons)
        + "\n      </div>\n      <div>\n        "
        + "\n        ".join(panels)
        + "\n      </div>\n    </div>\n  </div>\n</section>"
    )


def render_api_section(is_full_docs: bool) -> str:
    curl_cmd = (
        "curl -X POST https://your-domain.vercel.app/api/convert \\\n"
        '  -H "Content-Type: application/octet-stream" \\\n'
        '  -H "X-Filename: Q4-Report.pdf" \\\n'
        "  --data-binary @Q4-Report.pdf"
    )
    py_cmd = (
        "import requests\n\n"
        'with open("Q4-Report.pdf", "rb") as f:\n'
        '    res = requests.post(\n'
        '        "https://your-domain.vercel.app/api/convert",\n'
        '        headers={"X-Filename": "Q4-Report.pdf"},\n'
        "        data=f.read(),\n"
        "        timeout=60,\n"
        "    )\n"
        'print(res.json()["markdown"])'
    )
    heading = "Endpoint reference & status codes" if is_full_docs else "Automate conversions with one HTTP endpoint."
    sub = (
        "Send raw file bytes directly to /api/convert with an X-Filename header. No API key or SDK boilerplate needed for self-hosted deployments."
    )
    extra = ""
    if is_full_docs:
        extra = (
            '<div style="margin-top:20px" class="matrix-detail">\n'
            '  <h3>HTTP Status &amp; Limits</h3>\n'
            '  <table class="spec-table">\n'
            '    <tr><th>GET /api/convert</th><td>Returns service metadata, <code>maxUploadBytes</code> (<code>4194304</code>), and <code>supportedExtensions</code>.</td></tr>\n'
            '    <tr><th>200 OK</th><td>JSON payload: <code>{ ok, sourceName, filename, bytesIn, markdown }</code>.</td></tr>\n'
            '    <tr><th>400 Bad Request</th><td>Missing/invalid <code>Content-Length</code> or empty body.</td></tr>\n'
            '    <tr><th>413 Payload Too Large</th><td>File exceeds 4.0 MB limit (safe margin under Vercel 4.5 MB cap).</td></tr>\n'
            '    <tr><th>415 Unsupported Media Type</th><td>Extension is not in the safe document allowlist (audio/executables excluded).</td></tr>\n'
            '  </table>\n'
            '</div>'
        )
    return (
        '<section class="section-band" id="api">\n'
        '  <div class="container">\n'
        '    <div class="section-head">\n'
        f'      <h2>{heading}</h2>\n'
        f'      <p>{sub}</p>\n'
        '    </div>\n'
        '    <div class="api-grid">\n'
        '      <div class="code-card">\n'
        '        <div class="code-card-head"><span>cURL</span><button type="button" class="btn subtle" data-copy-target="snippet-curl">Copy</button></div>\n'
        f'        <pre><code id="snippet-curl">{escape(curl_cmd)}</code></pre>\n'
        '      </div>\n'
        '      <div class="code-card">\n'
        '        <div class="code-card-head"><span>Python (requests)</span><button type="button" class="btn subtle" data-copy-target="snippet-py">Copy</button></div>\n'
        f'        <pre><code id="snippet-py">{escape(py_cmd)}</code></pre>\n'
        '      </div>\n'
        '    </div>\n'
        f'    {extra}\n'
        '  </div>\n'
        '</section>'
    )


def render_page(page: PageSpec) -> str:
    nav_links = "\n          ".join(
        f'<a class="nav-link{" active" if p.slug == page.slug else ""}" href="{p.slug}">{escape(p.nav_label)}</a>'
        for p in PAGES
    )

    bullet_items = "\n            ".join(
        f'<li><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M16.5 5.5L8 14l-4.5-4.5" stroke-linecap="round" stroke-linejoin="round"/></svg><span>{escape(b)}</span></li>'
        for b in page.bullets
    )

    faq_items = "\n        ".join(
        f'<details class="faq-item"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
        for q, a in page.faqs
    )

    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "SoftwareApplication",
                    "name": "FiletoMD",
                    "applicationCategory": "UtilitiesApplication",
                    "operatingSystem": "Web",
                    "description": page.description,
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                    "license": "https://opensource.org/licenses/MIT",
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a},
                        }
                        for q, a in page.faqs
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    middle_sections = (
        render_api_section(True) + "\n" + render_pipeline_section()
        if page.is_api_docs
        else render_pipeline_section() + "\n" + render_format_matrix(page.default_matrix) + "\n" + render_api_section(False)
    )

    favicon = (
        "data:image/svg+xml,"
        "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Crect width='32' height='32' rx='8' fill='%2300543f'/%3E"
        "%3Ctext x='16' y='21' text-anchor='middle' font-family='monospace' font-weight='700' font-size='13' fill='%23c5e000'%3E.MD%3C/text%3E"
        "%3C/svg%3E"
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(page.title)}</title>
  <meta name="description" content="{escape(page.description)}" />
  <meta name="robots" content="index, follow" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="FiletoMD" />
  <meta property="og:title" content="{escape(page.title)}" />
  <meta property="og:description" content="{escape(page.description)}" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="{escape(page.title)}" />
  <meta name="twitter:description" content="{escape(page.description)}" />
  <link rel="icon" href="{favicon}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" />
  <link rel="stylesheet" href="/styles.css" />
  <script type="application/ld+json">{ld_json}</script>
</head>
<body>
  <div class="hero-shell">
    <div class="container nav-wrap">
      <header class="topbar">
        <a class="brand" href="/">
          <span class="brand-mark">.MD</span>
          <span>FiletoMD</span>
        </a>
        <nav class="nav-links" aria-label="FiletoMD portal routes">
          {nav_links}
        </nav>
        <div class="nav-meta">
          <a class="nav-gh" href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56 0-.28-.01-1.02-.02-2-3.2.7-3.88-1.54-3.88-1.54-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.29 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.79 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.8 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14 0 1.55-.01 2.79-.01 3.17 0 .31.21.68.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>
            <span>MIT Source</span>
          </a>
        </div>
      </header>
    </div>

    <div class="container hero-grid">
      <div class="hero-copy">
        <h1>{escape(page.h1)}</h1>
        <p class="hero-lead">{escape(page.subtitle)}</p>
        <ul class="hero-specs">
          {bullet_items}
        </ul>
        <div class="format-pills" aria-label="Quick format links">
          <a class="format-pill" href="/pdf-to-markdown">.pdf</a>
          <a class="format-pill" href="/word-to-markdown">.docx</a>
          <a class="format-pill" href="/excel-to-markdown">.xlsx / .csv</a>
          <a class="format-pill" href="/ppt-to-markdown">.pptx</a>
          <a class="format-pill" href="/html-to-markdown">.html / .xml</a>
          <a class="format-pill" href="/api-docs">POST /api/convert</a>
        </div>
      </div>

      <section class="workbench" aria-label="File to Markdown Converter Workbench">
        <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload file to convert to Markdown">
          <div class="dropzone-icon" aria-hidden="true">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M12 16V4m0 0-4 4m4-4 4 4" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </div>
          <p class="drop-title">{escape(page.drop_title)}</p>
          <p class="drop-hint">{escape(page.drop_hint)} • <strong id="limitHint">Batch up to 10 files</strong></p>
          <input id="fileInput" type="file" accept="{escape(page.accept)}" multiple hidden />
        </div>

        <div class="wb-bar">
          <div class="sample-row">
            <span class="sample-label">Try sample:</span>
            <button type="button" class="btn subtle" data-sample="csv">Revenue CSV</button>
            <button type="button" class="btn subtle" data-sample="html">Release HTML</button>
          </div>
          <button id="convertBtn" type="button" class="btn primary" disabled>Convert to .md</button>
        </div>

        <div id="statusBanner" class="status-banner" role="status" aria-live="polite">
          <span id="statusMsg">Drop one or more files, or pick a sample above.</span>
          <span id="fileInfo" class="file-pill">No file</span>
        </div>

        <div id="queuePanel" class="queue-panel hidden" aria-label="Batch conversion queue">
          <div class="queue-head">
            <span id="queueSummary">Batch queue (0/0)</span>
            <button id="downloadAllBtn" type="button" class="btn subtle" disabled>Download Combined (.md)</button>
          </div>
          <div id="queueItems" class="queue-items"></div>
        </div>

        <div class="output-panel">
          <div class="output-toolbar">
            <div class="seg-group" role="tablist" aria-label="Markdown output mode">
              <button id="viewRawBtn" type="button" class="seg-btn active">Raw Markdown</button>
              <button id="viewPreviewBtn" type="button" class="seg-btn">Rendered Preview</button>
            </div>
            <span id="stats" class="stats-mono">Ready</span>
            <div class="sample-row">
              <button id="copyBtn" type="button" class="btn subtle" disabled>Copy</button>
              <button id="downloadBtn" type="button" class="btn primary" disabled>Download .md</button>
            </div>
          </div>
          <div class="cleaners-bar" aria-label="Markdown output enhancers">
            <div class="cleaners-group">
              <button type="button" class="chip-toggle" data-cleaner="cleanSpacing" aria-pressed="false">Clean Spacing</button>
              <button type="button" class="chip-toggle" data-cleaner="frontmatter" aria-pressed="false">YAML Frontmatter</button>
              <button type="button" class="chip-toggle" data-cleaner="aiPrompt" aria-pressed="false">AI Prompt Wrap</button>
            </div>
          </div>
          <textarea id="mdOutput" class="md-raw" readonly aria-label="Converted Markdown output" placeholder="# Converted Markdown will appear here..."></textarea>
          <div id="mdPreview" class="md-preview hidden" aria-label="Rendered Markdown preview"></div>
          <div class="rag-strip" aria-label="LLM token and RAG chunk estimates">
            <span id="ragMetrics">0 words • ~0 tokens • 0 RAG chunks (1k)</span>
            <span id="contextBadge" class="rag-badge">Ready</span>
          </div>
        </div>
      </section>
    </div>
  </div>

  <main>
    {middle_sections}

    <section class="section-band alt" id="faq">
      <div class="container">
        <div class="section-head">
          <h2>Frequently asked questions</h2>
          <p>Technical limits, retention guarantees, and open-source licensing details.</p>
        </div>
        <div class="faq-list">
          {faq_items}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <h3>FiletoMD</h3>
          <p style="margin:0;font-size:13px;line-height:1.6;max-width:40ch">
            Stateless file-to-Markdown workspace built for developers, writers, and AI engineers. Runs on ephemeral /tmp storage with zero database persistence.
          </p>
        </div>
        <div class="footer-col">
          <h3>Converters</h3>
          <ul>
            <li><a href="/pdf-to-markdown">PDF to Markdown</a></li>
            <li><a href="/word-to-markdown">Word (DOCX) to Markdown</a></li>
            <li><a href="/excel-to-markdown">Excel &amp; CSV to Markdown</a></li>
            <li><a href="/html-to-markdown">HTML to Markdown</a></li>
            <li><a href="/ppt-to-markdown">PowerPoint to Markdown</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h3>Developers &amp; License</h3>
          <ul>
            <li><a href="/api-docs">API Reference (/api/convert)</a></li>
            <li><a href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub Repository (MIT)</a></li>
            <li><a href="{GITHUB_URL}/blob/main/THIRD_PARTY_NOTICES.md" target="_blank" rel="noopener noreferrer">Third-Party Notices</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-legal">
        <div><strong>Privacy:</strong> Uploaded files (max 4.0 MB) are converted transiently and deleted immediately inside a <code>finally</code> block. Nothing is retained or logged.</div>
        <div><strong>Attribution:</strong> FiletoMD is an independent, unofficial open-source web utility powered by <a href="https://github.com/microsoft/markitdown" target="_blank" rel="noopener noreferrer">microsoft/markitdown</a> (MIT License). Not affiliated with, endorsed by, or operated by Microsoft Corporation.</div>
      </div>
    </div>
  </footer>

  <script src="/app.js"></script>
</body>
</html>
"""


def render_sitemap(origin: str = DEFAULT_SITE_ORIGIN) -> str:
    urls = "\n".join(
        f"  <url><loc>{origin}{'' if p.slug == '/' else p.slug}</loc><priority>{'1.0' if p.slug == '/' else '0.8'}</priority></url>"
        for p in PAGES
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""


def main() -> None:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        out_path = PUBLIC_DIR / page.filename
        out_path.write_text(render_page(page), encoding="utf-8")
        print(f"Generated {out_path.relative_to(ROOT)}")

    sitemap_path = PUBLIC_DIR / "sitemap.xml"
    sitemap_path.write_text(render_sitemap(), encoding="utf-8")
    print(f"Generated {sitemap_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
