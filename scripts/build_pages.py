"""
Generates FiletoMD's clean dual-pane studio pages and sitemap.xml inside public/.
Single source of truth for navigation, workbench, spec tables, API snippets, and legal attribution.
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
    drop_title: str
    drop_hint: str
    accept: str
    faqs: tuple[tuple[str, str], ...]
    is_api_docs: bool = False


PAGES: tuple[PageSpec, ...] = (
    PageSpec(
        slug="/",
        filename="index.html",
        nav_label="All Files",
        title="FiletoMD — File to Markdown Converter",
        description="Convert PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, ZIP, and MSG files into clean Markdown (.md) instantly for AI prompts, RAG pipelines, Obsidian, and Notion.",
        h1="File to Markdown",
        subtitle="Convert PDF, Word, Excel, PowerPoint, and HTML documents into clean, structured Markdown with zero retention.",
        drop_title="Drop files here or click to browse",
        drop_hint="PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, ZIP, MSG",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("Which file formats are supported?", "FiletoMD converts .pdf, .docx, .pptx, .xlsx, .xls, .html, .htm, .csv, .json, .xml, .txt, .md, .zip, and .msg files into .md."),
            ("Are uploaded files stored or logged?", "No. Files are written to a temporary /tmp file for conversion and deleted immediately inside a finally block with no-store response headers."),
            ("Is FiletoMD affiliated with Microsoft?", "No. FiletoMD is an independent MIT-licensed web utility built with open-source Python parsers (pdfminer.six, mammoth, openpyxl, python-pptx, markdownify, FastAPI)."),
        ),
    ),
    PageSpec(
        slug="/pdf-to-markdown",
        filename="pdf-to-markdown.html",
        nav_label="PDF",
        title="PDF to Markdown Converter | FiletoMD",
        description="Convert PDF files to clean Markdown (.md) online. Extract readable headings, paragraphs, and structured text for LLMs, RAG pipelines, and Obsidian.",
        h1="PDF to Markdown",
        subtitle="Extract readable text, headings, and structured sections from PDFs into compact Markdown for LLMs and docs.",
        drop_title="Drop PDF files or click to browse",
        drop_hint="Optimized for .pdf (also accepts DOCX, XLSX, PPTX, HTML, CSV)",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("How does PDF to Markdown handle complex layouts?", "FiletoMD extracts text via pure-Python pdfminer.six without native C++ crashes, handles malformed font descriptors cleanly, and preserves reading order."),
            ("What happens with scanned image-only PDFs?", "If a PDF contains only scanned images without an embedded text layer, FiletoMD returns a clear notice rather than silent empty output."),
            ("Can I convert multiple PDFs together?", "Yes. Drop up to 10 files into the queue and export them individually or as a single combined .md bundle."),
        ),
    ),
    PageSpec(
        slug="/word-to-markdown",
        filename="word-to-markdown.html",
        nav_label="Word",
        title="Word (DOCX) to Markdown Converter | FiletoMD",
        description="Convert Microsoft Word (.docx) documents into clean GitHub-Flavored Markdown (.md) with headings, lists, links, and tables intact.",
        h1="Word (DOCX) to Markdown",
        subtitle="Map Word Heading styles, nested lists, emphasis, links, and tables straight into portable .md files.",
        drop_title="Drop .docx files or click to browse",
        drop_hint="Optimized for .docx (also accepts PDF, XLSX, PPTX, HTML)",
        accept=".docx,.pdf,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("Does it preserve Word headings and tables?", "Yes. Heading 1-6 styles, emphasis, bulleted lists, links, and tables map to standard GitHub-Flavored Markdown."),
            ("Do I need Microsoft Word installed?", "No. Conversion runs server-side in Python via mammoth and lxml."),
            ("Can I add YAML frontmatter for Obsidian or Notion?", "Yes. Toggle Include YAML frontmatter in the left rail to prepend source metadata and token estimates."),
        ),
    ),
    PageSpec(
        slug="/excel-to-markdown",
        filename="excel-to-markdown.html",
        nav_label="Excel",
        title="Excel (XLSX) & CSV to Markdown Converter | FiletoMD",
        description="Convert Excel spreadsheets (.xlsx, .xls) and CSV files into clean GitHub-Flavored Markdown pipe tables (.md).",
        h1="Excel & CSV to Markdown",
        subtitle="Turn multi-sheet Excel workbooks and CSV exports into clean pipe tables ready for GitHub, Notion, and AI prompts.",
        drop_title="Drop .xlsx, .xls, or .csv files",
        drop_hint="Optimized for spreadsheets (also accepts PDF, DOCX, JSON)",
        accept=".xlsx,.xls,.csv,.pdf,.docx,.pptx,.html,.htm,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("Are both .xlsx and legacy .xls supported?", "Yes. openpyxl handles modern .xlsx workbooks while xlrd handles legacy .xls spreadsheets."),
            ("Are Markdown tables formatted for GitHub?", "Yes. Output uses standard GitHub-Flavored pipe tables with header separator rows."),
            ("Can I test table formatting immediately?", "Click Revenue CSV under the dropzone to run a live spreadsheet conversion."),
        ),
    ),
    PageSpec(
        slug="/html-to-markdown",
        filename="html-to-markdown.html",
        nav_label="HTML",
        title="HTML to Markdown Converter | FiletoMD",
        description="Convert HTML pages (.html, .htm) into clean Markdown (.md) for Astro, Next.js MDX, Hugo, and documentation sites.",
        h1="HTML to Markdown",
        subtitle="Strip wrapper boilerplate from saved .html pages while keeping semantic headings, anchor links, lists, and code blocks.",
        drop_title="Drop .html or .htm files",
        drop_hint="Optimized for HTML/XML (also accepts PDF, DOCX, JSON)",
        accept=".html,.htm,.pdf,.docx,.pptx,.xlsx,.xls,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("Does HTML conversion preserve links and code blocks?", "Yes. BeautifulSoup and markdownify map semantic tags cleanly into Markdown."),
            ("Why upload HTML files instead of scraping URLs?", "Direct file uploads prevent SSRF risk and ensure deterministic output without crawler blocks."),
            ("Can I preview the converted result before downloading?", "Switch between Markdown and Preview in the right pane toolbar."),
        ),
    ),
    PageSpec(
        slug="/ppt-to-markdown",
        filename="ppt-to-markdown.html",
        nav_label="PowerPoint",
        title="PowerPoint (PPTX) to Markdown Converter | FiletoMD",
        description="Convert PowerPoint (.pptx) slide decks into structured Markdown (.md) outlines, tables, and speaker notes.",
        h1="PowerPoint (PPTX) to Markdown",
        subtitle="Extract slide titles, bullet lists, tables, and presenter notes from .pptx decks into structured Markdown.",
        drop_title="Drop .pptx slide decks or click to browse",
        drop_hint="Optimized for .pptx (also accepts PDF, DOCX, XLSX, HTML)",
        accept=".pptx,.pdf,.docx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("Are speaker notes and slide tables included?", "Yes. python-pptx extracts slide titles, bulleted body content, tables, and notes."),
            ("Can I batch-convert multiple slide decks?", "Yes. Queue up to 10 decks and download either individual .md files or one combined bundle."),
            ("Are uploaded presentations deleted after conversion?", "Yes. Temporary files are removed immediately inside a finally block."),
        ),
    ),
    PageSpec(
        slug="/api-docs",
        filename="api-docs.html",
        nav_label="API",
        title="API Reference | FiletoMD",
        description="Stateless POST /api/convert HTTP API documentation, cURL and Python examples, status codes, and payload limits for FiletoMD.",
        h1="API Reference",
        subtitle="Stateless FastAPI endpoint for automated document-to-Markdown pipelines via POST /api/convert.",
        drop_title="Test POST /api/convert live",
        drop_hint="Drop any supported file to inspect JSON conversion output and latency",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        faqs=(
            ("What headers are required on POST /api/convert?", "Send Content-Type: application/octet-stream, X-Filename: <name.ext>, and the raw binary body."),
            ("What limits apply on Vercel vs. self-hosted local runs?", "Vercel serverless functions cap request bodies at 4 MB (under the 4.5 MB edge ceiling); local Uvicorn instances allow up to 50 MB."),
            ("Can I fork and self-host FiletoMD?", "Yes. The repository is MIT-licensed and deploys cleanly to Vercel or any Python ASGI host."),
        ),
        is_api_docs=True,
    ),
)

FORMAT_ROWS = (
    ("PDF", ".pdf", "pdfminer.six", "Reading order, paragraphs, headings, clean text flow", "/pdf-to-markdown"),
    ("Word", ".docx", "mammoth + markdownify", "Heading 1-6, lists, emphasis, links, tables", "/word-to-markdown"),
    ("Spreadsheets", ".xlsx, .xls, .csv", "openpyxl + xlrd + csv", "Multi-sheet sections and GFM pipe tables", "/excel-to-markdown"),
    ("Presentations", ".pptx", "python-pptx", "Slide titles, bullets, tables, speaker notes", "/ppt-to-markdown"),
    ("Web & Markup", ".html, .htm, .xml, .json", "beautifulsoup4 + markdownify + defusedxml", "Headings, links, lists, code blocks", "/html-to-markdown"),
    ("Archives & Mail", ".zip, .msg", "zipfile + olefile", "Archive members and Outlook message headers/body", "/"),
)


def render_page(page: PageSpec) -> str:
    nav_links = "\n            ".join(
        f'<a class="nav-link{" active" if p.slug == page.slug else ""}" href="{p.slug}">{escape(p.nav_label)}</a>'
        for p in PAGES
    )

    format_rows = "\n            ".join(
        f'<tr><td><a class="table-link" href="{href}">{escape(name)}</a></td>'
        f'<td><code>{escape(exts)}</code></td>'
        f'<td><code>{escape(parser)}</code></td>'
        f'<td>{escape(preserves)}</td></tr>'
        for name, exts, parser, preserves, href in FORMAT_ROWS
    )

    faq_items = "\n          ".join(
        f'<details class="faq-item"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
        for q, a in page.faqs
    )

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

    api_status_table = ""
    if page.is_api_docs:
        api_status_table = """
      <div class="table-wrap" style="margin-top:20px">
        <table class="data-table">
          <thead><tr><th>Endpoint / Status</th><th>Behavior</th></tr></thead>
          <tbody>
            <tr><td><code>GET /api/convert</code></td><td>Returns active environment (<code>local</code> / <code>vercel</code>), <code>maxUploadBytes</code>, and <code>supportedExtensions</code>.</td></tr>
            <tr><td><code>200 OK</code></td><td>JSON: <code>{ ok: true, sourceName, filename, bytesIn, markdown }</code>.</td></tr>
            <tr><td><code>400 Bad Request</code></td><td>Empty request body or invalid upload stream.</td></tr>
            <tr><td><code>413 Payload Too Large</code></td><td>Exceeds active size limit (4 MB on Vercel serverless, 50 MB local).</td></tr>
            <tr><td><code>415 Unsupported Media Type</code></td><td>File extension is outside the safe document allowlist.</td></tr>
            <tr><td><code>422 Unprocessable Entity</code></td><td>Password-protected or encrypted PDF detected.</td></tr>
          </tbody>
        </table>
      </div>"""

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

    favicon = (
        "data:image/svg+xml,"
        "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Crect width='32' height='32' rx='6' fill='%2309090b'/%3E"
        "%3Ctext x='16' y='21' text-anchor='middle' font-family='monospace' font-weight='700' font-size='13' fill='%23ffffff'%3E.MD%3C/text%3E"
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
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" />
  <link rel="stylesheet" href="/styles.css" />
  <script type="application/ld+json">{ld_json}</script>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <div class="brand-group">
        <a class="brand" href="/">
          <span class="brand-mark">.MD</span>
          <span>FiletoMD</span>
        </a>
        <span class="nav-sep" aria-hidden="true"></span>
        <nav class="nav-links" aria-label="Converter formats">
          {nav_links}
        </nav>
      </div>
      <div class="nav-right">
        <span id="envPill" class="env-pill">
          <span class="env-dot" aria-hidden="true"></span>
          <span id="limitHint">Zero retention</span>
        </span>
        <a class="gh-link" href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56 0-.28-.01-1.02-.02-2-3.2.7-3.88-1.54-3.88-1.54-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.29 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.79 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.8 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14 0 1.55-.01 2.79-.01 3.17 0 .31.21.68.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>
          <span>GitHub</span>
        </a>
      </div>
    </div>
  </header>

  <main>
    <div class="container">
      <div class="studio-header">
        <div>
          <h1>{escape(page.h1)}</h1>
          <p class="studio-subtitle">{escape(page.subtitle)}</p>
        </div>
        <span class="header-meta" id="headerLimitMeta">Up to 10 files per batch</span>
      </div>

      <section class="studio-shell" aria-label="Document to Markdown Studio">
        <aside class="studio-rail">
          <div class="rail-block">
            <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload files to convert to Markdown">
              <div class="dropzone-icon" aria-hidden="true">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M12 16V4m0 0-4 4m4-4 4 4" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" stroke-linecap="round" stroke-linejoin="round"/></svg>
              </div>
              <p class="drop-title">{escape(page.drop_title)}</p>
              <p class="drop-hint">{escape(page.drop_hint)}</p>
              <input id="fileInput" type="file" accept="{escape(page.accept)}" multiple hidden />
            </div>

            <div class="sample-links">
              <span>Try sample:</span>
              <div class="sample-link-group">
                <button type="button" class="link-btn" data-sample="csv">Revenue CSV</button>
                <button type="button" class="link-btn" data-sample="html">Release HTML</button>
              </div>
            </div>
          </div>

          <div id="queuePanel" class="rail-block hidden" aria-label="File batch queue">
            <div class="rail-label">
              <span id="queueSummary">Queue (0/0)</span>
              <button id="downloadAllBtn" type="button" class="link-btn" disabled>Download bundle (.md)</button>
            </div>
            <div id="queueItems" class="queue-list"></div>
          </div>

          <div class="rail-block">
            <div class="rail-label"><span>Output formatting</span></div>
            <div class="option-list">
              <div class="option-row">
                <label for="sw-cleanSpacing">Trim extra blank lines</label>
                <button id="sw-cleanSpacing" type="button" role="switch" aria-checked="false" data-cleaner="cleanSpacing" class="switch"></button>
              </div>
              <div class="option-row">
                <label for="sw-frontmatter">Include YAML frontmatter</label>
                <button id="sw-frontmatter" type="button" role="switch" aria-checked="false" data-cleaner="frontmatter" class="switch"></button>
              </div>
              <div class="option-row">
                <label for="sw-aiPrompt">Wrap as LLM prompt</label>
                <button id="sw-aiPrompt" type="button" role="switch" aria-checked="false" data-cleaner="aiPrompt" class="switch"></button>
              </div>
            </div>
          </div>

          <div class="rail-footer">
            Files convert inside ephemeral /tmp storage and are removed immediately after response.
          </div>
        </aside>

        <section class="studio-canvas" aria-label="Markdown output canvas">
          <div class="canvas-toolbar">
            <div class="seg-group" role="tablist" aria-label="Output view mode">
              <button id="viewRawBtn" type="button" class="seg-btn active">Markdown</button>
              <button id="viewPreviewBtn" type="button" class="seg-btn">Preview</button>
            </div>
            <div class="canvas-actions">
              <button id="convertBtn" type="button" class="btn" disabled>Re-run</button>
              <button id="copyBtn" type="button" class="btn" disabled>Copy</button>
              <button id="downloadBtn" type="button" class="btn primary" disabled>Download .md</button>
            </div>
          </div>

          <div id="statusBanner" class="canvas-status" role="status" aria-live="polite">
            <span id="statusMsg">Waiting for file input.</span>
            <span id="fileInfo" class="stats-mono">No file selected</span>
          </div>

          <div class="canvas-body">
            <div id="emptyState" class="empty-state">
              <p style="margin:0;font-weight:500;color:var(--ink)">Drop a document on the left to inspect converted Markdown.</p>
              <p style="margin:4px 0 0;font-size:12.5px">Headings, pipe tables, lists, and code blocks preserve cleanly.</p>
              <pre class="empty-code-sample"><code># Q4 Financial Summary

| Segment    | Q4 Revenue | Growth |
| ---        | ---        | ---    |
| Enterprise | $198,500   | +39.8% |
| Mid-Market | $114,200   | +29.2% |</code></pre>
            </div>
            <textarea id="mdOutput" class="md-raw hidden" readonly aria-label="Converted Markdown output"></textarea>
            <div id="mdPreview" class="md-preview hidden" aria-label="Rendered Markdown preview"></div>
          </div>

          <div class="canvas-footer">
            <span id="ragMetrics">0 words · ~0 tokens · 0 chunks</span>
            <span id="contextBadge">Ready</span>
          </div>
        </section>
      </section>
    </div>

    <section class="doc-section" id="how-it-works">
      <div class="container">
        <div class="doc-head">
          <h2>Stateless architecture</h2>
          <p>Deterministic parsing with zero file persistence.</p>
        </div>
        <div class="spec-grid">
          <div class="spec-cell">
            <div class="spec-num">01 / INTAKE</div>
            <h3>Validate &amp; Sanitize</h3>
            <p>Payloads are bounded against the runtime size cap, directory paths are stripped via Path.name, and extensions must match the document allowlist.</p>
          </div>
          <div class="spec-cell">
            <div class="spec-num">02 / PARSE</div>
            <h3>Format-Aware Engine</h3>
            <p>Each file routes lazily to a lightweight, serverless-safe Python parser (pdfminer.six, mammoth, openpyxl, python-pptx, beautifulsoup4, markdownify) for fast cold starts.</p>
          </div>
          <div class="spec-cell">
            <div class="spec-num">03 / SCRUB</div>
            <h3>Immediate Cleanup</h3>
            <p>Temporary /tmp files are removed unconditionally inside a finally block before returning JSON with Cache-Control: no-store headers.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="doc-section" id="formats">
      <div class="container">
        <div class="doc-head">
          <h2>Supported formats</h2>
          <p>Select a dedicated converter route or drop any mix into the studio.</p>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Format</th>
                <th>Extensions</th>
                <th>Parser</th>
                <th>Preserved Output</th>
              </tr>
            </thead>
            <tbody>
              {format_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="doc-section" id="api">
      <div class="container">
        <div class="doc-head">
          <h2>HTTP API</h2>
          <p>Single stateless endpoint for scripts and CI pipelines.</p>
        </div>
        <div class="code-box">
          <div class="code-bar">
            <div class="code-tabs" role="tablist" aria-label="API code language">
              <button type="button" class="code-tab active" data-code-tab="curl">cURL</button>
              <button type="button" class="code-tab" data-code-tab="python">Python</button>
            </div>
            <button id="copyApiSnippet" type="button" class="code-copy">Copy</button>
          </div>
          <pre data-code-panel="curl"><code>{escape(curl_cmd)}</code></pre>
          <pre data-code-panel="python" class="hidden"><code>{escape(py_cmd)}</code></pre>
        </div>
        {api_status_table}
      </div>
    </section>

    <section class="doc-section" id="faq">
      <div class="container">
        <div class="doc-head">
          <h2>Questions</h2>
          <p>Limits, privacy guarantees, and open-source licensing.</p>
        </div>
        <div class="faq-list">
          {faq_items}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <span style="font-weight:600;color:var(--ink)">FiletoMD</span>
        <div class="footer-links">
          <a href="/pdf-to-markdown">PDF</a>
          <a href="/word-to-markdown">Word</a>
          <a href="/excel-to-markdown">Excel</a>
          <a href="/html-to-markdown">HTML</a>
          <a href="/ppt-to-markdown">PowerPoint</a>
          <a href="/api-docs">API Docs</a>
          <a href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub</a>
        </div>
      </div>
      <div class="footer-bottom">
        <div>Privacy: Uploaded files convert transiently in ephemeral /tmp storage and are deleted immediately. Zero retention, zero analytics tracking.</div>
        <div>Attribution: Independent open-source utility inspired by <a href="https://github.com/microsoft/markitdown" target="_blank" rel="noopener noreferrer">microsoft/markitdown</a> and powered by permissive MIT/BSD Python parsers.</div>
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
