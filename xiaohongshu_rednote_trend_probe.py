#!/usr/bin/env python3
"""RedNote (Xiaohongshu) 21-Endpoint Sync REST API CLI Probe (2026).
20 core sync actions ($5.56/1K): search, search_suggest, trending, feed_categories,
hashtag, hashtag_detail, note, note_location, video, comments, comments_batch,
sub_comments, search_users, profile, user_posts, followers_list, following_list,
product_search, product_detail, reviews.
Pugongying commercial creator square ($16.00/1K): pgy_content_square.
Docs: https://everyinfra.com/en/xiaohongshu-api?ref=c2-xhs-gh-b1
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.request

GATEWAY = "https://api.everyinfra.com/api/v1/social"
CORE_ACTIONS = {
    "search", "search_suggest", "trending", "feed_categories",
    "hashtag", "hashtag_detail", "note", "note_location", "video",
    "comments", "comments_batch", "sub_comments", "search_users",
    "profile", "user_posts", "followers_list", "following_list",
    "product_search", "product_detail", "reviews", "pgy_content_square",
}


def call_xhs(action: str, params: dict, api_key: str) -> dict:
    if action not in CORE_ACTIONS:
        raise ValueError(f"Unsupported action: {action}")
    body = json.dumps({"platform": "xiaohongshu", "action": action, "params": params}).encode("utf-8")
    req = urllib.request.Request(
        GATEWAY,
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Probe RedNote / Xiaohongshu 21 sync REST API endpoints")
    ap.add_argument("--action", default="search", choices=sorted(CORE_ACTIONS))
    ap.add_argument("--keyword", default="skincare")
    ap.add_argument("--url", default="")
    ap.add_argument("--user-id", default="")
    ap.add_argument("--product-id", default="")
    args = ap.parse_args()
    key = os.environ.get("EVERYINFRA_API_KEY", "")
    if not key:
        print("Set EVERYINFRA_API_KEY first. Docs: https://everyinfra.com/en/xiaohongshu-api?ref=c2-xhs-gh-b1")
        return 2
    params = {}
    if args.url:
        params["url"] = args.url
    elif args.user_id:
        params["user_id"] = args.user_id
    elif args.product_id:
        params["product_id"] = args.product_id
    elif args.action not in {"trending", "feed_categories"}:
        params["keyword"] = args.keyword
    out = call_xhs(args.action, params, key)
    items = out.get("items") or out.get("data", {}).get("items") or []
    print(json.dumps({"action": args.action, "top_keys": list(out.keys())[:8], "items_count": len(items)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
