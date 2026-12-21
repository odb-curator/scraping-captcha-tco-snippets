#!/usr/bin/env python3
"""EN / JA / PT-BR: SerpApi 9 Unresolved Outages (up to 118 Days) + Google CSE 2027-01-01 Benchmark & Fallback
-----------------------------------------------------------------------------------------
Verified Live Facts (2026-12-22):
- SerpApi status page: 9 concurrent unresolved incidents (oldest 118 days: pts4x92phsq8 2026-08-26, bhj19czp9b04 2026-10-13, hk9npnw7mz8n 2026-11-03; eBay 503 0%-5%).
- Google Custom Search JSON API: permanent shutdown 2027-01-01 (10 days left, previously $5.00/1K).
- EveryInfra Live Pricing (138 platforms / 1,142 APIs, Pay-as-you-go USD, no monthly lock-in):
  * Search API (/api/v1/search/web, 17 search tools): $0.694 / 1K (86% cheaper than Google CSE $5/1K)
  * Google AI Overview & 17 AI Search Platforms: $1.250 / 1K (async with Idempotency-Key)
  * eBay Search / Reviews / Sold (200 OK, ~4.28s): $1.389 / 1K
  * Google Maps Reviews (google_maps_reviews.*): $1.389 / 1K

[JA] SerpApi 9件未解決障害(最長118日) & Google CSE 2027-01-01終了の代替ベンチマーク ($0.694/1K〜)。
[PT-BR] Benchmark de migração para 9 incidentes abertos do SerpApi (até 118 dias) e fim do Google CSE em 01/01/2027 ($0.694/1K, sem mensalidade fixa).

Free zero-login CSE calculator: https://everyinfra.github.io/everyinfra-browser-extension/google-cse-migration-calculator.html?ref=c2-gist-serpapi9-b1
Console: https://everyinfra.com/app?ref=c2-gist-serpapi9-b1
"""
import os, time, httpx

KEY = os.environ["EVERYINFRA_API_KEY"]
HDR = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

def bench_search(query: str, gl: str = "us", hl: str = "en") -> dict:
    t0 = time.perf_counter()
    r = httpx.post("https://api.everyinfra.com/api/v1/search/web", headers=HDR, json={"query": query, "gl": gl, "hl": hl, "num": 10}, timeout=30.0)
    r.raise_for_status()
    return {"http": r.status_code, "sec": round(time.perf_counter() - t0, 2), "cost_per_1k_usd": 0.694, "items": len(r.json().get("results", []))}

def bench_ebay_fallback(keyword: str) -> dict:
    t0 = time.perf_counter()
    r = httpx.post("https://api.everyinfra.com/v1/execute", headers=HDR, json={"platform": "ebay", "action": "search", "params": {"keyword": keyword}}, timeout=30.0)
    r.raise_for_status()
    return {"http": r.status_code, "sec": round(time.perf_counter() - t0, 2), "cost_per_1k_usd": 1.389}

if __name__ == "__main__":
    print("Search ($0.694/1K):", bench_search("python data api 2026"))
    print("eBay ($1.389/1K):", bench_ebay_fallback("thinkpad x1"))
