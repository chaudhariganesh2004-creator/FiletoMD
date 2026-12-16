"""
Local development server for FiletoMD.
Run: python scripts/dev_server.py --host 127.0.0.1 --port 8765
"""

from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from api.convert import handler  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="FiletoMD Local Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"FiletoMD running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
