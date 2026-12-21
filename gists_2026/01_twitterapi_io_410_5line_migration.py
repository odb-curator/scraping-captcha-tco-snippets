#!/usr/bin/env python3
"""EN / JA / PT-BR: TwitterAPI.io (kaitoeasyapi) HTTP 410 Gone (2026-12-19) — 5-Line Python Migration
-----------------------------------------------------------------------------------------
[EN] api.twitterapi.io permanently discontinued (HTTP 410) on Dec 19, 2026.
     Drop-in replacement: EveryInfra 31 sync twitter.* endpoints ($0.556/1K profile/user_posts/post/comments/followers_list, $0.792/1K search).
[JA] api.twitterapi.io は 2026-12-19 より HTTP 410 Gone 永久停止。5行の Python (httpx) で 31 種同期 twitter.* API ($0.556/1K〜) へ即時移行。
[PT-BR] api.twitterapi.io retornando HTTP 410 Gone desde 19/12/2026. Migre em 5 linhas para 31 endpoints síncronos twitter.* ($0.556/1K, Pay-as-you-go USD, Cartão ou USDT).

Free zero-login mapper: https://everyinfra.github.io/everyinfra-browser-extension/twitterapi-io-migration-tool.html?ref=c2-gist-tw410-b1
Console (Per-Key USD Hard Cap): https://everyinfra.com/app?ref=c2-gist-tw410-b1
Docs: https://everyinfra.com/en/twitter-api?ref=c2-gist-tw410-b1
"""
import os, httpx

# === 5-LINE DROP-IN REPLACEMENT FOR api.twitterapi.io ===
def x_api(action: str, params: dict) -> dict:
    r = httpx.post(
        "https://api.everyinfra.com/v1/execute",
        headers={"Authorization": f"Bearer {os.environ['EVERYINFRA_API_KEY']}"},
        json={"platform": "twitter", "action": action, "params": params}, timeout=30.0,
    )
    r.raise_for_status(); return r.json()

if __name__ == "__main__":
    print(x_api("profile", {"username": "elonmusk"}))          # $0.556 / 1K
    print(x_api("search", {"keyword": "python scraping"}))     # $0.792 / 1K
