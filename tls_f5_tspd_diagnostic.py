#!/usr/bin/env python3
"""2026 WAF / Anti-Bot Diagnostic Probe (curl_cffi JA3/JA4 + F5 TSPD + Yandex SmartCaptcha + Turnstile)
Guide (RU): https://everyinfra.com/ru/captcha?ref=c2-ru-g1-b2&utm_source=gist&utm_medium=opensource&utm_campaign=c2-ru-g1-b2
Live 1-Tap JSON Tester (1.1s, RU/FA): https://t.me/SocialJsonBot?start=c2-ru-g1-b2

Install:
    pip install curl_cffi httpx
"""
from __future__ import annotations

import os
import httpx
from curl_cffi import requests as cffi_requests


def diagnose_waf(url: str, sticky_proxy: str | None = None) -> dict:
    """Distinguish pure TLS/JA4 403 blocks from F5 TSPD, DataDome, Turnstile, and Yandex SmartCaptcha."""
    proxies = {"https": sticky_proxy, "http": sticky_proxy} if sticky_proxy else None
    with httpx.Client(proxy=sticky_proxy, http2=True, timeout=15) as std_client:
        std_resp = std_client.get(url, headers={"User-Agent": "Mozilla/5.0 Chrome/131.0.0.0"})

    chrome_resp = cffi_requests.get(url, impersonate="chrome131", proxies=proxies, timeout=20)
    headers_low = {k.lower(): v for k, v in chrome_resp.headers.items()}
    cookies = {c.name: c.value[:16] for c in chrome_resp.cookies}
    body_low = chrome_resp.text[:8000].lower()

    signals: list[str] = []
    if "/tspd/" in body_low or any(k.startswith("TS01") or k.startswith("TS") for k in cookies):
        signals.append("f5_tspd")
    if "smartcaptcha" in body_low or "yandexcloud.net" in body_low:
        signals.append("yandex_smartcaptcha")
    if "x-datadome" in headers_low or "captcha-delivery.com" in body_low:
        signals.append("datadome_ip_banned" if "t=bv" in body_low else "datadome")
    if "cf-turnstile" in body_low:
        signals.append("turnstile")
    elif "__cf_chl" in body_low or "just a moment" in body_low:
        signals.append("cloudflare_challenge")

    return {
        "httpx_openssl_status": std_resp.status_code,
        "curl_cffi_chrome131_status": chrome_resp.status_code,
        "signals": signals or ["clean_or_custom_js"],
        "ts_cookies": [k for k in cookies if k.startswith("TS")],
    }


def solve_ip_bound_challenge(challenge_type: str, target_url: str, sticky_proxy: str, user_agent: str) -> str:
    """Solve f5_tspd ($3.75/1k) or cloudflare_challenge ($1.81/1k) bound strictly to your sticky proxy IP.
    No KYC · Start from $10 USDT (TRC20/BSC/Polygon/ETH) · Failed solves = $0.
    """
    api_key = os.environ["EVERYINFRA_API_KEY"]
    resp = httpx.post(
        "https://api.everyinfra.com/api/v1/captcha",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "type": challenge_type,
            "website_url": target_url,
            "proxy": sticky_proxy,
            "user_agent": user_agent,
        },
        timeout=90,
    )
    resp.raise_for_status()
    return resp.json()["cookie"]


if __name__ == "__main__":
    print(diagnose_waf("https://example.com/"))
