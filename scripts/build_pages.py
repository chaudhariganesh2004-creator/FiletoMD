"""
Generates FiletoMD's static SEO pages and sitemap.xml inside public/
without duplicating HTML layout boilerplate across routes.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
DEFAULT_SITE_ORIGIN = "https://filetomd.vercel.app"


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
    features: tuple[tuple[str, str], ...]
    faqs: tuple[tuple[str, str], ...]


PAGES: tuple[PageSpec, ...] = (
    PageSpec(
        slug="/",
        filename="index.html",
        nav_label="All Files",
        title="FiletoMD — Free PDF, Word, Excel & File to Markdown Converter",
        description="Convert PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, XML, ZIP, and MSG files into clean Markdown (.md) instantly for AI prompts, RAG, Obsidian, and Notion.",
        h1="Free Online File to Markdown Converter",
        subtitle="Convert PDF, Word (DOCX), Excel (XLSX), PowerPoint (PPTX), HTML, and structured data files into clean .md Markdown for LLMs, RAG, and docs.",
        drop_title="Drop any document here or click to browse",
        drop_hint="Supports .pdf, .docx, .pptx, .xlsx, .xls, .html, .htm, .csv, .json, .xml, .txt, .md, .zip, .msg (max 4 MB)",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("AI & RAG Ready", "Strips XML noise and preserves headings, lists, and tables so LLMs consume fewer tokens."),
            ("Zero Retention", "Files are processed transiently in ephemeral temp storage and deleted immediately after conversion."),
            ("No Sign-Up Required", "Drag and drop files up to 4 MB to copy Markdown or download clean .md files instantly."),
        ),
        faqs=(
            ("Which file formats can FiletoMD convert to Markdown?", "FiletoMD converts .pdf, .docx, .pptx, .xlsx, .xls, .html, .htm, .csv, .json, .xml, .txt, .md, .zip, and .msg files into .md."),
            ("Are uploaded files saved or used to train models?", "No. Uploaded files are converted in temporary runtime storage and deleted right after the Markdown response is returned."),
            ("Is FiletoMD an official Microsoft product?", "No. FiletoMD is an independent, unofficial open-source web app powered by Microsoft's MIT-licensed MarkItDown Python library."),
        ),
    ),
    PageSpec(
        slug="/pdf-to-markdown",
        filename="pdf-to-markdown.html",
        nav_label="PDF to MD",
        title="PDF to Markdown Converter Online Free | FiletoMD",
        description="Convert PDF to clean Markdown (.md) online for free. Extract headings, paragraphs, and structured text for ChatGPT, Claude, RAG pipelines, and Obsidian.",
        h1="Free PDF to Markdown Converter",
        subtitle="Transform research papers, manuals, invoices, and PDF reports into clean, token-efficient Markdown (.md) files.",
        drop_title="Drop a PDF file here or click to browse",
        drop_hint="Optimized for .pdf (also supports .docx, .pptx, .xlsx, .html, .csv, .txt up to 4 MB)",
        accept=".pdf,.docx,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("LLM & RAG Optimized", "Turns multi-page PDF documents into clean Markdown context for ChatGPT, Claude, and vector stores."),
            ("Structured Output", "Preserves logical reading flow, headings, and lists instead of raw copy-paste line breaks."),
            ("Instant .md Export", "Copy converted Markdown in one click or download a ready-to-use .md file."),
        ),
        faqs=(
            ("How do I convert a PDF to Markdown online?", "Drop your .pdf file (up to 4 MB) into FiletoMD, wait a moment for extraction, and copy or download the .md output."),
            ("Does PDF to Markdown work for RAG and LLM prompts?", "Yes. Markdown strips PDF layout overhead while keeping headings and sections clear for AI models."),
            ("Why is there a 4 MB limit?", "FiletoMD runs on serverless Python functions with a 4.5 MB payload ceiling, keeping uploads fast with zero persistence."),
        ),
    ),
    PageSpec(
        slug="/word-to-markdown",
        filename="word-to-markdown.html",
        nav_label="Word (DOCX) to MD",
        title="Word (DOCX) to Markdown Converter Online Free | FiletoMD",
        description="Convert Microsoft Word (.docx) documents to clean GitHub-Flavored Markdown (.md). Preserve headings, lists, links, and tables instantly.",
        h1="Free Word (DOCX) to Markdown Converter",
        subtitle="Turn .docx Word documents into clean Markdown (.md) with headings, lists, emphasis, and tables preserved.",
        drop_title="Drop a Word (.docx) document here or click to browse",
        drop_hint="Optimized for .docx (also supports .pdf, .pptx, .xlsx, .html, .csv up to 4 MB)",
        accept=".docx,.pdf,.pptx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("Clean Heading Hierarchy", "Maps Word Heading 1-6 styles directly into standard Markdown # headings."),
            ("Tables & Lists", "Converts Word bulleted lists, numbered steps, and tables into clean Markdown syntax."),
            ("Obsidian & GitHub Ready", "Download .md files ready for GitHub READMEs, static sites, Notion, or Obsidian vaults."),
        ),
        faqs=(
            ("Can I convert .docx files to GitHub-Flavored Markdown?", "Yes. FiletoMD extracts .docx headings, lists, links, and tables into standard Markdown."),
            ("Do I need Microsoft Word installed?", "No. Upload any .docx file from Windows, macOS, or Linux right in your browser."),
            ("Is my Word document stored on a server?", "No. Every file is processed transiently and deleted immediately after conversion."),
        ),
    ),
    PageSpec(
        slug="/excel-to-markdown",
        filename="excel-to-markdown.html",
        nav_label="Excel / CSV to MD",
        title="Excel (XLSX) & CSV to Markdown Table Converter | FiletoMD",
        description="Convert Excel spreadsheets (.xlsx, .xls) and CSV files into clean Markdown tables (.md) online for GitHub, Notion, docs, and AI prompts.",
        h1="Free Excel & CSV to Markdown Table Converter",
        subtitle="Turn .xlsx, .xls spreadsheets and .csv data files into clean GitHub-Flavored Markdown pipe tables.",
        drop_title="Drop an Excel (.xlsx/.xls) or CSV file here",
        drop_hint="Optimized for .xlsx, .xls, .csv (also supports .pdf, .docx, .pptx, .json up to 4 MB)",
        accept=".xlsx,.xls,.csv,.pdf,.docx,.pptx,.html,.htm,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("Multi-Sheet Support", "Extracts Excel workbook sheets cleanly into readable Markdown sections and tables."),
            ("GFM Pipe Tables", "Generates standard | col | tables that render cleanly in GitHub, Notion, and Obsidian."),
            ("AI-Friendly Data", "Makes spreadsheet metrics easy for LLMs to parse accurately without XML bloat."),
        ),
        faqs=(
            ("Does FiletoMD support both .xlsx and legacy .xls files?", "Yes. Both modern .xlsx workbooks, legacy .xls files, and .csv files are supported."),
            ("How are Excel tables formatted?", "Spreadsheets are converted into clean Markdown pipe tables ready to paste into docs or prompts."),
            ("Are financial or private sheets retained?", "No. Files are deleted immediately in a finally block after generating your Markdown."),
        ),
    ),
    PageSpec(
        slug="/html-to-markdown",
        filename="html-to-markdown.html",
        nav_label="HTML to MD",
        title="HTML to Markdown Converter Online Free | FiletoMD",
        description="Convert HTML pages and snippets (.html, .htm) into clean Markdown (.md). Strip boilerplate tags while keeping headings, links, code, and lists.",
        h1="Free HTML to Markdown Converter",
        subtitle="Convert saved .html and .htm web pages into crisp Markdown (.md) without noisy tags or inline scripts.",
        drop_title="Drop an HTML (.html / .htm) file here or click to browse",
        drop_hint="Optimized for .html, .htm (also supports .pdf, .docx, .xml, .json up to 4 MB)",
        accept=".html,.htm,.pdf,.docx,.pptx,.xlsx,.xls,.csv,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("Boilerplate Removal", "Converts semantic HTML tags into clean Markdown headings, links, and code blocks."),
            ("Static Site Migration", "Ideal for migrating legacy HTML pages into Hugo, Next.js MDX, Astro, or Jekyll."),
            ("Fast & Private", "Upload an HTML file, inspect the .md preview immediately, and export with zero sign-up."),
        ),
        faqs=(
            ("Does HTML to Markdown preserve links and headings?", "Yes. Semantic headings, paragraphs, lists, and anchor links map cleanly to Markdown syntax."),
            ("Can I convert XML or JSON files too?", "Yes. FiletoMD supports .html, .htm, .xml, .json, and text documents under the same 4 MB limit."),
            ("Why upload HTML files instead of pasting URLs?", "Uploading files directly avoids SSRF/crawler blocks and ensures exact source parity."),
        ),
    ),
    PageSpec(
        slug="/ppt-to-markdown",
        filename="ppt-to-markdown.html",
        nav_label="PowerPoint to MD",
        title="PowerPoint (PPTX) to Markdown Converter Online Free | FiletoMD",
        description="Convert PowerPoint (.pptx) slide decks into structured Markdown (.md) outlines, speaker notes, and tables for AI summarization and docs.",
        h1="Free PowerPoint (PPTX) to Markdown Converter",
        subtitle="Extract slide titles, bullet points, tables, and presenter notes from .pptx decks into structured Markdown (.md).",
        drop_title="Drop a PowerPoint (.pptx) deck here or click to browse",
        drop_hint="Optimized for .pptx (also supports .pdf, .docx, .xlsx, .html up to 4 MB)",
        accept=".pptx,.pdf,.docx,.xlsx,.xls,.html,.htm,.csv,.json,.xml,.txt,.md,.zip,.msg",
        features=(
            ("Slide-by-Slide Outlines", "Preserves deck structure, slide headings, and nested bullet lists cleanly."),
            ("Built for Summarization", "Feed slide decks into ChatGPT or Claude as lightweight Markdown instead of heavy binary files."),
            ("One-Click Download", "Grab the complete deck outline as a clean .md file in seconds."),
        ),
        faqs=(
            ("Does FiletoMD extract text from PowerPoint .pptx slides?", "Yes. Slide headings, body bullets, tables, and notes are converted into readable Markdown."),
            ("Can I paste the output into Notion or Obsidian?", "Yes. The generated .md uses standard Markdown headings and lists compatible with Notion and Obsidian."),
            ("Is there any account or usage fee?", "No. FiletoMD is a free open-source web utility with no login required."),
        ),
    ),
)


def render_page(page: PageSpec) -> str:
    nav_links = "\n      ".join(
        f'<a class="format-link{" active" if p.slug == page.slug else ""}" href="{p.slug}">{escape(p.nav_label)}</a>'
        for p in PAGES
    )

    feature_cards = "\n      ".join(
        f'<article class="feature-card"><h2>{escape(heading)}</h2><p>{escape(body)}</p></article>'
        for heading, body in page.features
    )

    faq_items = "\n      ".join(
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
  <link rel="stylesheet" href="/styles.css" />
  <script type="application/ld+json">{ld_json}</script>
</head>
<body>
  <main class="wrap">
    <div class="topbar">
      <a class="brand" href="/">
        <span class="brand-mark">.MD</span>
        <span>FiletoMD</span>
      </a>
      <span class="badge">Free Open-Source Utility • MIT</span>
    </div>

    <nav class="format-nav" aria-label="Supported converter formats">
      {nav_links}
    </nav>

    <header class="hero-head">
      <h1>{escape(page.h1)}</h1>
      <p class="subtitle">{escape(page.subtitle)}</p>
    </header>

    <section class="card">
      <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload file to convert to Markdown">
        <p class="drop-title">{escape(page.drop_title)}</p>
        <p class="drop-hint">{escape(page.drop_hint)}</p>
        <input id="fileInput" type="file" accept="{escape(page.accept)}" hidden />
      </div>

      <div class="controls">
        <span id="fileInfo" class="file-pill">No file selected</span>
        <div class="btn-row">
          <button id="convertBtn" type="button" class="primary" disabled>Convert to .md</button>
        </div>
      </div>
      <div id="statusMsg" class="status" role="status" aria-live="polite"></div>
    </section>

    <section class="card">
      <div class="output-head">
        <div>
          <h2 class="output-title">Converted Markdown Output</h2>
          <div id="stats" class="stats">Waiting for file conversion...</div>
        </div>
        <div class="btn-row">
          <button id="copyBtn" type="button" disabled>Copy Markdown</button>
          <button id="downloadBtn" type="button" class="primary" disabled>Download .md</button>
        </div>
      </div>
      <textarea id="mdOutput" readonly placeholder="Converted .md content will appear here..."></textarea>
    </section>

    <section class="seo-grid" aria-label="Key capabilities">
      {feature_cards}
    </section>

    <section class="card faq-section">
      <h2>Frequently Asked Questions</h2>
      {faq_items}
    </section>

    <footer>
      <div><strong>Privacy:</strong> Uploaded files (max 4 MB) are converted transiently in ephemeral temp storage and deleted immediately after processing. No files are stored or logged.</div>
      <div><strong>Attribution:</strong> FiletoMD is an independent, unofficial open-source tool powered by <a href="https://github.com/microsoft/markitdown" target="_blank" rel="noopener noreferrer">microsoft/markitdown</a> (MIT License). Not affiliated with or endorsed by Microsoft Corporation.</div>
    </footer>
  </main>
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
