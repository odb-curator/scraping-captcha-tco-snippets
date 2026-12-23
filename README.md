![Open Data Benchmarks RU/FA/JA/KO Python Templates](https://raw.githubusercontent.com/odb-curator/scraping-captcha-tco-snippets/main/assets/covers_v1_light/c2_v1_odb_multilingual_banner_1280x640.jpg)

# Scraping, Anti-429 & Remote MCP Snippets (2026 · RU / FA / JA / KO / EN)

Lightweight, copy-paste Python utilities and real-world USD TCO benchmarks for developers building data pipelines, Telegram bots, and AI RAG / MCP workflows across **156 platforms, 1,595 capabilities, and 11 categories (including `Jobs & hiring` and `Business & government`)** plus **17 AI Search tools (`/api/v1/search`)** and **94 Search & SEO capabilities (`/market/search-seo`)** — `$0/mo` subscription, USD pay-as-you-go (card or USDT, no KYC), Per-Key USD Hard Cap, and **Failed synchronous calls are not charged**.

- **⚡ No Signup Required — Pay `$10` (Local RU Cards / USDT / Card) & Get API Key in Seconds** → **[RU /ru/prepaid](https://everyinfra.com/ru/prepaid?ref=c2-pf-gh-snip-ru)** · **[EN /en/prepaid](https://everyinfra.com/en/prepaid?ref=c2-pf-gh-snip-en)** · **[auth.md](https://everyinfra.com/auth.md)**
- **Get an API key (`$0/mo`, Pay-as-you-go USD)** → **[everyinfra.com/app](https://everyinfra.com/app?ref=c2-gh-snippets-b1&ui_locales=en)**
- **Self-describing Agent / CLI Auth Guide** → **[everyinfra.com/auth.md](https://everyinfra.com/auth.md)**
- **Remote HTTPS MCP Endpoint (Zero Local Skill Install)** → `https://api.everyinfra.com/mcp/all`
- **Live 5s JSON Preview Bot (RU / FA / EN)** → **[@SocialJsonBot](https://t.me/SocialJsonBot?start=c2-ru-g3-b2)**

## Direct REST Quickstart (Mandatory `/api` Prefix · 401 Self-Describing Flywheel)

```bash
# Social, E-commerce (1688 real slug: alibaba1688), Jobs (Indeed/Eventbrite)
curl -X POST https://api.everyinfra.com/api/v1/social \
  -H "Authorization: Bearer $EVERYINFRA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"action":"alibaba1688.search","params":{"keyword":"mini thermal printer"}}'

# 17 AI Search & Page-Read Tools
curl -X POST https://api.everyinfra.com/api/v1/search \
  -H "Authorization: Bearer $EVERYINFRA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"tool":"web","query":"google cse 2027 migration api"}'
```

> Calling `POST https://api.everyinfra.com/api/v1/social` without an `Authorization` header returns a structured `HTTP 401` JSON with `next_steps` and `https://everyinfra.com/auth.md` (nothing charged).

## Companion Production Template Repositories

- **Russian Sourcing & Anti-429 Template (`Pinduoduo` + `alibaba1688` + `n8n`)**: [`odb-curator/ru-anti-429-sourcing-template`](https://github.com/odb-curator/ru-anti-429-sourcing-template)
- **Persian RTL Telegram Bot Template (`aiogram` v3 + `n8n` + SQLite 4h cache)**: [`odb-curator/fa-telegram-bot-no-kyc-template`](https://github.com/odb-curator/fa-telegram-bot-no-kyc-template)

## Included Files

| File | Purpose | Direct Live Test |
|---|---|---|
| [`tls_f5_tspd_diagnostic.py`](./tls_f5_tspd_diagnostic.py) | Diagnose OpenSSL vs `curl_cffi` TLS/JA4 403s, F5 TSPD, DataDome & Turnstile (`pip install curl_cffi httpx`) | [@SocialJsonBot (c2-ru-g1-b2)](https://t.me/SocialJsonBot?start=c2-ru-g1-b2) |
| [`no_cookie_bot_gateway.py`](./no_cookie_bot_gateway.py) | Stateless social & YouTube extractor with 4-hour SQLite dedup cache (replaces banned `yt-dlp` / `instaloader` / Telethon cookies) | [@SocialJsonBot (c2-fa-g2-b2)](https://t.me/SocialJsonBot?start=c2-fa-g2-b2) |
| [`scraping_api_usd_tco_2026.md`](./scraping_api_usd_tco_2026.md) | 2026 Scraping, Search & Remote MCP USD/1k TCO comparison + Cursor / Claude Desktop HTTP MCP config | [@SocialJsonBot (c2-ru-g3-b2)](https://t.me/SocialJsonBot?start=c2-ru-g3-b2) |
| [`youtube_tiktok_transcript_no429.py`](./youtube_tiktok_transcript_no429.py) | Zero-429 multi-platform transcript extractor (`$0.56/1K`, ASR fallback `$2.50/1,000 min`) | [YouTube Transcript Free Tool](https://everyinfra.com/en/free-tools/youtube-transcript?ref=c2-gh-snippets-b1) |
| [`xiaohongshu_rednote_trend_probe.py`](./xiaohongshu_rednote_trend_probe.py) | Xiaohongshu / RedNote structured JSON trend & note monitor (`21` live sync actions) | [Xiaohongshu API](https://everyinfra.com/en/xiaohongshu-api?ref=c2-gh-snippets-b1) |

## Quickstart (30 Seconds)

```bash
pip install curl_cffi httpx
python3 tls_f5_tspd_diagnostic.py
```

## Full Guides, Web Portal & Bilingual Hubs

- **DR 96 Multilingual Web Portal (157+ Guides · RU / FA / JA / KO / ES / PT-BR / AR / DE / VI / ID)**: https://odb-curator.github.io/scraping-captcha-tco-snippets/ ([RU Hub](https://odb-curator.github.io/scraping-captcha-tco-snippets/ru.html) · [FA RTL Hub](https://odb-curator.github.io/scraping-captcha-tco-snippets/fa.html) · [Wave 17 Eventbrite+Indeed+CSE 9d](https://odb-curator.github.io/scraping-captcha-tco-snippets/wave17-eventbrite-indeed-cse9d-2026.html))
- **Русский каталог (Telegra.ph Instant View)**: [Открыть RU Hub](https://telegra.ph/Karta-parsinga-obhoda-kapch-i-Remote-MCP-Server-v-2026-na-russkom-gid-po-121-platforme-ot-0561k-besplatnyj-LLM-shlyuz-i-zhivoj-t-12-17)
- **دایرکتوری جامع فارسی (Telegra.ph Instant View)**: [مشاهده FA Hub](https://telegra.ph/دایرکتوری-جامع-وب-اسکرپینگ-ربات-تلگرام-دور-زدن-کلودفلر-و-پرداخت-تتر-بدون-KYC-نسخه-۲۰۲۶-12-17)
- **Russian / Persian Cheatsheets (Rentry.co)**: https://rentry.co/ru-scraping-api-2026 · https://rentry.co/fa-scraping-api-2026
- **Docs & Pricing**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=c2-gh-snippets-b1) · [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=c2-gh-snippets-b1) · [everyinfra.com/auth.md](https://everyinfra.com/auth.md)

## License

MIT
