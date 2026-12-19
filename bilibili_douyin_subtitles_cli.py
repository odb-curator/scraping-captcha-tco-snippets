#!/usr/bin/env python3
"""Cross-border Douyin Transcript ($0.56/1K) & Bilibili Subtitles ($0.79/1K) CLI exporter.
Exports clean plain-text + timestamped Markdown for VN/JP/ID/RU research pipelines without VPS 429 blocks.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import urllib.request

ENDPOINT = "https://api.everyinfra.com/api/v1/social"
ROUTE_ACTION = {"douyin": "transcript", "bilibili": "subtitles", "youtube": "transcript", "tiktok": "transcript"}


def extract(platform: str, url: str, api_key: str) -> dict:
    payload = {"platform": platform, "action": ROUTE_ACTION[platform], "params": {"url": url}}
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Export Douyin / Bilibili / YouTube / TikTok subtitles to Markdown")
    ap.add_argument("--platform", choices=sorted(ROUTE_ACTION), required=True)
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", default="transcript_out.md")
    args = ap.parse_args()
    api_key = os.environ["EVERYINFRA_API_KEY"]
    data = extract(args.platform, args.url, api_key)
    segs = data.get("segments") or data.get("data", {}).get("segments") or []
    if not segs:
        print("NO_NATIVE_CAPTIONS -> route to long-video minute ASR ($2.50 / 1,000 min)")
        return 0
    lines = [f"# {args.platform.upper()} Transcript", f"Source: {args.url}", ""]
    for s in segs:
        sec = int(float(s.get("start", 0)))
        txt = str(s.get("text", "")).strip()
        if txt:
            lines.append(f"- `[{sec // 60:02d}:{sec % 60:02d}]` {txt}")
    pathlib.Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {len(segs)} segments -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
