#!/usr/bin/env python3
"""Per-platform YouTube / TikTok / Douyin / LinkedIn Transcript API client (asyncio + SQLite dedup cache).
Avoids datacenter HTTP 429 on VPS/Cloud Run; routes only captionless long videos to minute-based ASR ($2.50/1,000 min).
Live per-request rates (2026-12-19): youtube.transcript / tiktok.transcript / douyin.transcript / linkedin.transcript = $0.56/1K.
"""
from __future__ import annotations

import asyncio
import json
import os
import sqlite3
import sys
import urllib.request

API_URL = "https://api.everyinfra.com/api/v1/social"
ACTIONS = {
    "youtube": "transcript",
    "tiktok": "transcript",
    "douyin": "transcript",
    "linkedin": "transcript",
    "bilibili": "subtitles",
    "reddit": "post_transcript",
    "twitter": "video_transcript",
    "facebook": "post_transcript",
}


def init_cache(db_path: str = "transcript_cache.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS transcripts ("
        "platform TEXT NOT NULL, url TEXT NOT NULL, mode TEXT NOT NULL, "
        "payload_json TEXT NOT NULL, PRIMARY KEY (platform, url))"
    )
    conn.commit()
    return conn


def fetch_once(platform: str, url: str, api_key: str) -> dict:
    if platform not in ACTIONS:
        raise ValueError(f"Unsupported platform: {platform}. Live options: {sorted(ACTIONS)}")
    body = json.dumps({"platform": platform, "action": ACTIONS[platform], "params": {"url": url}}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


async def process_batch(items: list[tuple[str, str]], api_key: str, concurrency: int = 5) -> list[dict]:
    conn = init_cache()
    sem = asyncio.Semaphore(concurrency)

    async def worker(platform: str, url: str) -> dict:
        row = conn.execute("SELECT mode, payload_json FROM transcripts WHERE platform=? AND url=?", (platform, url)).fetchone()
        if row:
            return {"platform": platform, "url": url, "cached": True, "mode": row[0]}
        async with sem:
            data = await asyncio.to_thread(fetch_once, platform, url, api_key)
        segs = data.get("segments") or data.get("data", {}).get("segments") or []
        mode = "subtitle_api" if segs else "route_long_video_asr_250_per_1k_min"
        conn.execute(
            "INSERT OR REPLACE INTO transcripts VALUES (?, ?, ?, ?)",
            (platform, url, mode, json.dumps(data, ensure_ascii=False)),
        )
        conn.commit()
        return {"platform": platform, "url": url, "cached": False, "mode": mode, "segments": len(segs)}

    return await asyncio.gather(*(worker(p, u) for p, u in items))


if __name__ == "__main__":
    key = os.environ.get("EVERYINFRA_API_KEY", "")
    if not key or len(sys.argv) < 3:
        print("Usage: EVERYINFRA_API_KEY=... python3 youtube_tiktok_transcript_no429.py youtube https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        raise SystemExit(2)
    res = asyncio.run(process_batch([(sys.argv[1], sys.argv[2])], key))
    print(json.dumps(res, ensure_ascii=False, indent=2))
