# FiletoMD — Free Online File to Markdown Converter

An independent, lightweight web interface and serverless API for converting PDF, Word (`.docx`), PowerPoint (`.pptx`), Excel (`.xlsx`, `.xls`), HTML, CSV, JSON, XML, ZIP, and Outlook (`.msg`) files into clean `.md` Markdown for AI prompts, RAG pipelines, Obsidian, and Notion.

> **Disclaimer:** FiletoMD is an **independent** MIT-licensed web utility inspired by [`microsoft/markitdown`](https://github.com/microsoft/markitdown) and powered by lightweight serverless-safe Python parsers (`pdfminer.six`, `mammoth`, `openpyxl`, `xlrd`, `python-pptx`, `beautifulsoup4`, `markdownify`, `FastAPI`). It is not affiliated with or operated by Microsoft Corporation.

## Project Layout & SEO Routes (Vercel-Ready)

```text
├── api/
│   └── convert.py               # Python serverless endpoint (/api/convert)
├── public/
│   ├── index.html               # / (All Formats Converter)
│   ├── pdf-to-markdown.html     # /pdf-to-markdown
│   ├── word-to-markdown.html    # /word-to-markdown
│   ├── excel-to-markdown.html   # /excel-to-markdown
│   ├── html-to-markdown.html    # /html-to-markdown
│   ├── ppt-to-markdown.html     # /ppt-to-markdown
│   ├── api-docs.html            # /api-docs (HTTP endpoint reference)
│   ├── styles.css               # Unified editorial design system & responsive layout
│   ├── app.js                   # Workbench, live Markdown preview, pipeline & matrix UI
│   ├── robots.txt               # Crawler rules
│   └── sitemap.xml              # Search engine sitemap
├── scripts/
│   ├── build_pages.py           # Generates SEO HTML routes & sitemap.xml
│   └── dev_server.py            # Optional local server (http://127.0.0.1:8765)
├── pyproject.toml               # Explicit Vercel Python entrypoint (api.convert:app)
├── requirements.txt             # Slim serverless parsers (~18 MB total; zero native ML bloat)
├── vercel.json                  # cleanUrls, Python maxDuration: 60, bundle exclusions
├── LICENSE                      # MIT License
└── THIRD_PARTY_NOTICES.md       # Upstream MIT notice & trademark compliance
```

## Deploy to Vercel

1. Import this repository in [Vercel](https://vercel.com/new).
2. Keep the default settings (**Framework Preset:** `Other`, **Output Directory:** `public` auto-detected, **Root Directory:** `.`).
3. Click **Deploy**.
4. *(Optional SEO step)* After Vercel assigns your live URL (or custom domain), update `DEFAULT_SITE_ORIGIN` in `scripts/build_pages.py` and re-run `python scripts/build_pages.py` so `sitemap.xml` matches your live production domain.

### Operational Notes & Limits
- **4 MB Upload Limit:** Vercel serverless functions cap request/response payloads at `4.5 MB`, so direct uploads are capped at `4 MB` (`4,194,304` bytes).
- **Zero Retention:** Uploaded files are processed in a temporary `/tmp` file and deleted immediately inside a `finally` block. Nothing is stored in a database or logged.
- **No Audio / External Cloud Plugins:** Built with `markitdown[pdf,docx,pptx,xlsx,xls,outlook]` so it does not require `ffmpeg` or external Azure APIs in serverless environments.

## Run Locally

```bash
pip install -r requirements.txt
python scripts/build_pages.py
python scripts/dev_server.py --host 127.0.0.1 --port 8765
```

Then open `http://127.0.0.1:8765`.
