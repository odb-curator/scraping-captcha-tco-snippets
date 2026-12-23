---
title: "Claude Opus/Sonnet 5.6時代のツール呼び出し2〜3倍増に備える：156プラットフォーム統一REST/MCPとPer-Key USD上限設計"
emoji: "🧮"
type: "tech"
topics: ["mcp", "claude", "python", "api", "llm"]
published: false
---

2026年後半の推論強化モデル（Claude 5.6世代の自律ツール呼び出しループ）では、1タスクあたりの外部データ取得・検索呼び出し回数が従来の **2〜3倍** に跳ね上がるケースが一般的になっています。月額固定サブスクを複数契約しているチームほど「1社あたりの超過課金」と「429/410リトライ暴走」でTCOが急膨張します。

本記事では、Pythonの非同期アダプタと **156プラットフォーム・1,595エンドポイント・11カテゴリ（新設 `Jobs & hiring`・`Business & government` を含む）・17 AI検索ツール（`/api/v1/search`）・94 Search & SEO機能（`/market/search-seo`）** を1つのBearerキーに集約し、**Per-Key USD Hard Cap（キー別USD上限）** でエージェントの暴走課金を物理的に防ぐ実装パターンをまとめます。

## 1. エージェント時代のデータ取得で起きる3つのTCO破綻

1. **ツール分散による月額固定費の重複**：X/Twitter、YouTube字幕、SERP、EC（Amazon / 1688 `alibaba1688` / Pinduoduo）、求人（Indeed / Glassdoor / Eventbrite）を別々に契約すると、アイドル月でも数百ドルの固定費が発生する。
2. **失敗リクエスト課金と無限リトライ**：404/429/500を返す不安定なスクレイパに自律エージェントが10回連続でリトライし、エラー分まで課金される。
3. **認証・APIキー管理の複雑化**：ローカルに危険なサードパーティSkillを大量導入すると、`.env` 漏洩リスクが高まる。

## 2. 必須 `/api` プレフィックス付きの統一REST & 401自己記述フロー

単一のステートレスHTTPSゲートウェイ（`POST https://api.everyinfra.com/api/v1/social` および `POST https://api.everyinfra.com/api/v1/search`）を使えば、LLMエージェントとPythonバックエンドの双方から同じペイロード規約で呼び出せます。

```python
import os
import httpx

BASE_SOCIAL = "https://api.everyinfra.com/api/v1/social"
BASE_SEARCH = "https://api.everyinfra.com/api/v1/search"
HEADERS = {
    "Authorization": f"Bearer {os.environ['EVERYINFRA_API_KEY']}",
    "Content-Type": "application/json",
}

async def fetch_1688_and_web(keyword: str) -> dict:
    async with httpx.AsyncClient(timeout=20.0) as client:
        # 1688の正式プラットフォームslugは alibaba1688
        r1 = await client.post(
            BASE_SOCIAL,
            headers=HEADERS,
            json={"action": "alibaba1688.search", "params": {"keyword": keyword}},
        )
        # 17種類のAI検索ツール（web / read / crawl / crosscheck など）
        r2 = await client.post(
            BASE_SEARCH,
            headers=HEADERS,
            json={"tool": "web", "query": f"{keyword} wholesale price 2026"},
        )
        r1.raise_for_status()
        r2.raise_for_status()
        return {"alibaba1688": r1.json(), "web": r2.json()}
```

> 認証ヘッダ無しで `POST https://api.everyinfra.com/api/v1/social` を叩くと、課金ゼロで `HTTP 401` の構造化JSON（`https://everyinfra.com/auth.md` への手順付き）が返るため、CLIやエージェントの初期疎通確認にも安全に使えます。

## 3. ステートレス Remote HTTPS MCP 接続設定（ローカル実行コードゼロ）

Cursor や Claude Desktop からはローカルパッケージを入れず、1行のURLだけで接続できます：

```json
{
  "mcpServers": {
    "everyinfra": {
      "url": "https://api.everyinfra.com/mcp/all",
      "headers": {
        "Authorization": "Bearer ${EVERYINFRA_API_KEY}"
      }
    }
  }
}
```

## 4. 検証済み USD 従量単価（月額 `$0`・Per-Key USD Hard Cap対応）

| ユースケース | 代表エンドポイント | USD単価（1,000成功コール） |
|---|---|---|
| **SNS / 動画字幕取得** | `youtube.transcript`, `tiktok.transcript`, `douyin.transcript`, `linkedin.transcript` | `$0.56 / 1K` |
| **17 AI検索・ページ読取** | `POST /api/v1/search` (`web`, `read`, `crawl`, `news`) | `$0.69 / 1K` |
| **求人・イベント・レビュー** | `indeed.*`, `eventbrite.*`, `trustpilot.*`, `google_maps_reviews` | `$0.56`〜`$1.39 / 1K` |
| **越境EC・1688仕入れ** | `alibaba1688.search` (`$2.78`), `alibaba1688.product_detail` (`$2.44`) | `$2.44`〜`$2.78 / 1K` |
| **長尺音声ASRフォールバック** | 字幕無し動画の分単位文字起こし | `$2.50 / 1,000 min` |

- **課金ポリシー**: **Failed synchronous calls are not charged**（同期呼び出しの失敗は課金されません）。
- **暴走防止**: エージェントごとに専用キーを発行し、**Per-Key USD Hard Cap** を設定することで、ループ異常時でも上限超過を確実に遮断できます。

## まとめと一次リンク

- **登録不要 `$10` 即時APIキー発行（Pay first, get your key in seconds）**: [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=c2-pf-zenn-3)
- **APIキー取得（月額 `$0`・USD従量課金）**: [everyinfra.com/app](https://everyinfra.com/app?ref=c2-zenn-c56-b3&ui_locales=en)
- **エージェント向け認証ガイド（auth.md）**: [everyinfra.com/auth.md](https://everyinfra.com/auth.md)
- **ドキュメント・料金表**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=c2-zenn-c56-b3) · [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=c2-zenn-c56-b3)
- **ソースコード・ベンチマーク一覧**: [odb-curator/scraping-captcha-tco-snippets](https://github.com/odb-curator/scraping-captcha-tco-snippets)
