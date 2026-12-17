#!/usr/bin/env python3
"""Stateless Social & YouTube Extractor for Telegram Bots (Replaces blocked yt-dlp / instaloader / Telethon)
Pricing & No-KYC USDT TRC20 top-up ($10 min, failed = $0):
    https://everyinfra.com/en/pricing?ref=c2-fa-g2-b2&utm_source=gist&utm_medium=opensource&utm_campaign=c2-fa-g2-b2
Test Live JSON in Telegram (1.1s, RU/FA/EN):
    https://t.me/SocialJsonBot?start=c2-fa-g2-b2

Install:
    pip install httpx
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from urllib.parse import urlsplit, urlunsplit
import httpx

API_URL = "https://api.everyinfra.com/api/v1/social"
CACHE_TTL_SEC = 4 * 3600


def clean_url(raw_url: str) -> str:
    parts = urlsplit(raw_url.strip())
    return urlunsplit((parts.scheme or "https", parts.netloc, parts.path.rstrip("/"), "", ""))


def init_cache(path: str = "social_bot_cache.db") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS responses (
            cache_key TEXT PRIMARY KEY,
            payload_json TEXT NOT NULL,
            fetched_at INTEGER NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def fetch_gateway(platform: str, action: str, params: dict) -> dict:
    api_key = os.environ["EVERYINFRA_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}"}
    for attempt in range(3):
        r = httpx.post(
            API_URL,
            headers=headers,
            json={"platform": platform, "action": action, "params": params},
            timeout=60,
        )
        if r.status_code in (429, 503):
            time.sleep(min(int(r.headers.get("Retry-After", 3 * (attempt + 1))), 15))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"Gateway timeout on {platform}.{action}")


def cached_call(conn: sqlite3.Connection, platform: str, action: str, params: dict) -> dict:
    key = f"{platform}:{action}:{json.dumps(params, sort_keys=True)}"
    now = int(time.time())
    row = conn.execute("SELECT payload_json, fetched_at FROM responses WHERE cache_key = ?", (key,)).fetchone()
    if row and (now - row[1]) < CACHE_TTL_SEC:
        return json.loads(row[0])

    data = fetch_gateway(platform, action, params)
    conn.execute(
        "INSERT OR REPLACE INTO responses (cache_key, payload_json, fetched_at) VALUES (?, ?, ?)",
        (key, json.dumps(data, ensure_ascii=False), now),
    )
    conn.commit()
    return data


if __name__ == "__main__":
    # Zero Instagram cookies, zero YouTube yt-dlp IP blocks, zero Telegram SIM cards:
    # tiktok/youtube/telegram from $0.56/1k | instagram.stories $1.50/1k | reels $1.19/1k
    db = init_cache()
    print("Ready:", db)
