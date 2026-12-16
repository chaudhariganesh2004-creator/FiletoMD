# Doc2MD — File to Markdown Converter

An independent, lightweight web interface and serverless API for converting common document and data formats (`.pdf`, `.docx`, `.pptx`, `.xlsx`, `.xls`, `.html`, `.csv`, `.json`, `.xml`, `.txt`, `.md`, `.zip`, `.msg`) into clean `.md` files.

> **Disclaimer:** Doc2MD is an **independent, unofficial** web utility powered by the open-source [`microsoft/markitdown`](https://github.com/microsoft/markitdown) library (MIT License). It is not affiliated with, endorsed by, or operated by Microsoft Corporation.

## Project Layout (Vercel-Ready)

```text
├── api/
│   └── convert.py           # Python serverless endpoint (/api/convert)
├── public/
│   └── index.html           # Static frontend served at /
├── app.py                   # Optional local development runner (http://127.0.0.1:8765)
├── requirements.txt         # Pinned MarkItDown document extras (no audio/ffmpeg/Azure)
├── vercel.json              # Python function timeout & bundle exclusions
├── LICENSE                  # MIT License
└── THIRD_PARTY_NOTICES.md   # Upstream MIT notice & trademark compliance
```

## Deploy to Vercel

1. Import this repository in [Vercel](https://vercel.com/new).
2. Keep the default settings (**Framework Preset:** Other, **Output Directory:** `public` auto-detected, **Root Directory:** `.`).
3. Click **Deploy**.

### Operational Notes & Limits
- **4 MB Upload Limit:** Vercel serverless functions cap request/response payloads at `4.5 MB`, so direct uploads are capped at `4 MB` (`4,194,304` bytes).
- **Zero Retention:** Uploaded files are processed in a temporary `/tmp` file and deleted immediately inside a `finally` block. Nothing is stored in a database or logged.
- **No Audio / External Cloud Plugins:** Built with `markitdown[pdf,docx,pptx,xlsx,xls,outlook]` so it does not require `ffmpeg` or external Azure APIs in serverless environments.

## Run Locally

```bash
pip install -r requirements.txt
python app.py --host 127.0.0.1 --port 8765
```

Then open `http://127.0.0.1:8765`.
