# Per-Platform Video Transcript API Troubleshooting & USD TCO Matrix (2026)

> Multilingual quick reference (**RU / FA / JA / VI / ID / ES / PT**) for fixing `HTTP 429 Too Many Requests` and `Sign in to confirm` when running `yt-dlp` or `youtube-transcript-api` inside cloud VPS / Docker / Cloud Run / AWS Lambda containers.

## 1. Live Per-Platform Transcript Matrix (Verified Public USD Rates, 2026-12-19)

| Platform | Live Action (`POST /api/v1/social`) | Existing Captions (per 1K req) | Captionless Long Video (ASR) | Monthly Minimum |
|---|---|---|---|---|
| **YouTube** (`youtube.transcript`) | `platform: "youtube", action: "transcript"` | **`$0.56 / 1K`** | **`$2.50 / 1,000 min`** (`$0.0025/min`) | `$0/mo` |
| **TikTok** (`tiktok.transcript`) | `platform: "tiktok", action: "transcript"` | **`$0.56 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **Douyin** (`douyin.transcript`) | `platform: "douyin", action: "transcript"` | **`$0.56 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **LinkedIn** (`linkedin.transcript`) | `platform: "linkedin", action: "transcript"` | **`$0.56 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **Bilibili** (`bilibili.subtitles`) | `platform: "bilibili", action: "subtitles"` | **`$0.79 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **Reddit** (`reddit.post_transcript`) | `platform: "reddit", action: "post_transcript"` | **`$0.79 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **X / Twitter** (`twitter.video_transcript`) | `platform: "twitter", action: "video_transcript"` | **`$0.96 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **Facebook** (`facebook.post_transcript`) | `platform: "facebook", action: "post_transcript"` | **`$0.96 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |
| **Youku** (`youku.transcript`, async) | `platform: "youku", action: "transcript"` | **`$2.78 / 1K`** | **`$2.50 / 1,000 min`** | `$0/mo` |

Compare against sending all 1,000 × 8-minute videos directly to Whisper API (`$0.006/min` = `$6.00 / 1,000 min` → **`$48.00`** + proxy bandwidth) or renting a dedicated GPU server (`$180–$450/mo`).

## 2. Runnable Scripts in This Repository

- [`youtube_tiktok_transcript_no429.py`](./youtube_tiktok_transcript_no429.py) — Python `asyncio` + SQLite dedup cache for all 8 sync transcript platforms
- [`bilibili_douyin_subtitles_cli.py`](./bilibili_douyin_subtitles_cli.py) — Cross-border Douyin & Bilibili timestamped Markdown exporter
- [`x_facebook_video_transcript_node.mjs`](./x_facebook_video_transcript_node.mjs) — Zero-dependency Node.js 20+ client for X Video, Facebook & Reddit transcripts

## 3. Regional Language Quick Notes

- **Русский (RU)**: Разделяйте поток на два шага — сначала забирайте готовые субтитры через профильный платформенный API (`$0.56/1K` YouTube/TikTok, `$0.79/1K` Bilibili, `$0.96/1K` X Video), а поминутный ASR (`$2.50 / 1 000 мин`) включайте только при пустой дорожке. [Прайс на русском](https://everyinfra.com/ru/pricing?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1)
- **日本語 (JA)**: Cloud Run や Lambda からの `yt-dlp` 429 対策として、YouTube 字幕（`$0.56/1K`）・Bilibili 字幕（`$0.79/1K`）・X 動画（`$0.96/1K`）のプラットフォーム別 API と、長尺無字幕のみ `$2.50 / 1,000分` の ASR を併用します。[日本語料金表](https://everyinfra.com/ja/pricing?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1)
- **Tiếng Việt (VI)**: Gọi thẳng API theo từng nền tảng (`youtube.transcript`, `douyin.transcript` `$0.56/1K`, `bilibili.subtitles` `$0.79/1K`) thay vì tải MP4 trên VPS; chỉ video dài không có phụ đề mới tính `$2.50 / 1.000 phút`. [Bảng giá USD](https://everyinfra.com/en/pricing?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1)
- **Bahasa Indonesia (ID)**: Pisahkan ekstraksi subtitle per platform (`$0.56/1K` YouTube/TikTok/Douyin, `$0.79/1K` Bilibili/Reddit) dari ASR video panjang tanpa subtitle (`$2.50 / 1.000 menit`) tanpa langganan bulanan `$0/bulan`. [Test JSON di Telegram](https://t.me/SocialJsonBot?start=c2-gh-transcript-b1)
- **فارسی (FA)**: به‌جای پرداخت `$48` به Whisper و بلاک شدن آی‌پی VPS، ابتدا زیرنویس آماده هر پلتفرم (`$0.56/1K` یوتیوب و تیک‌تاک) را بگیرید و فقط ویدیوهای بلند بی‌زیرنویس را با `$2.50 / 1,000 min` پردازش کنید. [تست رایگان در تلگرام](https://t.me/SocialJsonBot?start=c2-gh-transcript-b1)
- **Español / Português (ES / PT)**: Tarifario directo en USD (`$0.56/1K` YouTube/TikTok, `$0.96/1K` X/Facebook, `$2.50 / 1,000 min` ASR) — [ES](https://everyinfra.com/es/pricing?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1) · [PT](https://everyinfra.com/pt/pricing?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1) · [@SocialJsonBot](https://t.me/SocialJsonBot?start=c2-gh-transcript-b1)

- **العربية (AR)**: استخدم واجهات كل منصة بشكل مستقل (`youtube.transcript` و `tiktok.transcript` بـ `$0.56/1K`، `twitter.video_transcript` بـ `$0.96/1K`) مع ASR للفيديو الطويل بدون ترجمة (`$2.50 / 1,000 min`). [وثائق YouTube API](https://everyinfra.com/en/youtube-api?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1) · [الوثائق](https://everyinfra.com/en/docs?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1)
- **한국어 (KO)**: 클라우드 VPS 429 차단을 피하려면 플랫폼별 API(`youtube.transcript`/`tiktok.transcript`/`douyin.transcript` `$0.56/1K`, `bilibili.subtitles` `$0.79/1K`, `twitter.video_transcript` `$0.96/1K`)와 무자막 장편 ASR(`$2.50 / 1,000분`)을 분리하세요. [YouTube API 문서](https://everyinfra.com/en/youtube-api?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1) · [전체 문서](https://everyinfra.com/en/docs?ref=c2-gh-transcript-b1&utm_source=github&utm_medium=repo_doc&utm_campaign=c2-gh-transcript-b1)
