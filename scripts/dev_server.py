"""
Local development server for FiletoMD using Uvicorn + FastAPI (api.convert:app).
Run: python scripts/dev_server.py --host 127.0.0.1 --port 8765
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import uvicorn

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from api.convert import app  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="FiletoMD Local Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    print(f"FiletoMD running at http://{args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
