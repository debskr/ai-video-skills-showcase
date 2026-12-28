#!/usr/bin/env python3
"""
Injects a local MP4 and PNG screenshot as self-contained base64 data URIs into a
pre-registered Antigravity HTML artifact player so <agent-embed> plays reliably inline.
"""

import argparse
import base64
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", required=True)
    parser.add_argument("--mp4", required=True)
    parser.add_argument("--poster", required=True)
    args = parser.parse_args()

    html_path = Path(args.html)
    html = html_path.read_text(encoding="utf-8")

    mp4_b64 = base64.b64encode(Path(args.mp4).read_bytes()).decode("ascii")
    poster_b64 = base64.b64encode(Path(args.poster).read_bytes()).decode("ascii")

    html = html.replace("__VIDEO_DATA_URI__", f"data:video/mp4;base64,{mp4_b64}")
    html = html.replace("__POSTER_DATA_URI__", f"data:image/png;base64,{poster_b64}")
    html_path.write_text(html, encoding="utf-8")
    print(f"Embedded media into {html_path} ({html_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
