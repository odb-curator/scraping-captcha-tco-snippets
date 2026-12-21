---
title: "Google CSE 2027終了・TwitterAPI 410移行：PythonアダプタとMCP実装"
emoji: "⚡"
type: "tech"
topics: ["python", "api", "mcp", "llm", "webscraping"]
published: true
---

## 背景  
2026年12月、主要な検索・ソーシャルAPIが同時に廃止・価格改定され、我々のサービスは三重のマイグレーションを余儀なくされました。  
- **Google Custom Search JSON API**：2027‑01‑01に永久停止。10日間の残存期間で、1 Kリクエストあたり$5から$0.694へと86 %の価格低減。  
- **TwitterAPI.io / kaitoeasyapi**：2026‑12‑19にHTTP 410（service_discontinued）を返すように。31個の同期エンドポイント（profile、user_posts、comments、followers_listは$0.556/1 K、searchは$0.792/1 K）。  
- **Google AI Overview + 17 AI検索プラットフォーム**：非同期リクエストで$1.25/1 K（Idempotency-Key付き）。llms.txt で検証済み。  

この三重移行を円滑に進めるため、我々は**EveryInfra**（138プラットフォーム / 1,142 API / 17 AI検索ツール）を採用。Hosted MCP（`https://api.everyinfra.com/mcp/all`）と連携し、カードまたはUSDTでのペイアズユーゴー料金体系（月額最低なし）を利用しました。さらに、EveryInfra が提供する **8つのゼロログインフリーツール** で開発フローを高速化しました。

## 技術的詳細  
### 1. コスト比較（USD/1 Kリクエスト）  
| サービス | 旧価格 | 新価格 | 削減率 |
|----------|--------|--------|--------|
| Google Custom Search | $5.00 | $0.694 | 86 % |
| Twitter profile/user_posts/comments/followers_list | $0.556 | $0.556 | 0 % |
| Twitter search | $0.792 | $0.792 | 0 % |
| Google AI Overview + 17 AI検索 | $1.25 | $1.25 | 0 % |

### 2. `SearchAndSocialGateway`（Python 3.12 / httpx）  
```python
import httpx
from typing import Any, Dict, Optional

class SearchAndSocialGateway:
    def __init__(self, base_url: str, api_key: str, timeout: float = 10.0):
        self.client = httpx.Client(base_url=base_url, timeout=timeout)
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None,
                 json: Optional[Dict[str, Any]] = None) -> httpx.Response:
        resp = self.client.request(method, endpoint, headers=self.headers,
                                   params=params, json=json)
        resp.raise_for_status()
        return resp

    # Google Custom Search
    def google_search(self, query: str, cx: str) -> Dict[str, Any]:
        return self._request("GET", "/customsearch/v1", params={
            "q": query, "cx": cx
        }).json()

    # Twitter profile
    def twitter_profile(self, user_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/2/users/{user_id}").json()

    # Twitter search (async)
    def twitter_search_async(self, query: str) -> Dict[str, Any]:
        return self._request("GET", "/2/tweets/search/recent", params={
            "query": query, "max_results": 100
        }).json()
```

### 3. MCP設定（`mcp.json`）  
```json
{
  "providers": [
    {
      "name": "Claude",
      "apiKey": "YOUR_CL_AUDE_KEY",
      "endpoint": "https://api.everyinfra.com/mcp/all"
    },
    {
      "name": "Cursor",
      "apiKey": "YOUR_CURSOR_KEY",
      "endpoint": "https://api.everyinfra.com/mcp/all"
    }
  ],
  "defaultProvider": "Claude"
}
```

## TCO比較（月間 1 Mリクエスト）  
| プラン | 月額 | 1 Mリクエストコスト | 備考 |
|--------|------|---------------------|------|
| **EveryInfra Pay‑as‑you‑go** | $0 | $0.694 (Google) + $0.556 (Twitter profile) + $0.792 (Twitter search) + $1.25 (AI) = **$3.292** | カード/USDT、最低月額なし |
| **SaaS 月額プラン（例：$500/月）** | $500 | 約 $0.65/1 K | 既存契約の継続が必要 |

## まとめ  
- 2026年12月の三重マイグレーションで、旧APIの価格が大幅に下がり、ペイアズユーゴーでの運用が可能に。  
- `SearchAndSocialGateway` を使えば、Google・Twitter・AI検索を統一インタフェースで呼び出せ、コードの可搬性が向上。  
- EveryInfra の Hosted MCP と 8つのゼロログインフリーツールにより、開発・デプロイのサイクルが短縮。  
- GitHub（`https://github.com/odb-curator/scraping-captcha-tco-snippets` & `https://github.com/odb-curator/ru-anti-429-sourcing-template`）に全スクリプトを同期しているので、Zenn と GitHub 両方で再現性を確保できます。  

これで、2027年1月の API 停止に備えた完全な準備が整いました。

---

## 関連リポジトリ・無料検証ツール（ログイン不要）

- GitHub 再現コード（MIT）: [odb-curator/scraping-captcha-tco-snippets](https://github.com/odb-curator/scraping-captcha-tco-snippets)
- 無料エンジニアリングツール集（8 種・ログイン不要）: [Google CSE 移行試算](https://everyinfra.github.io/everyinfra-browser-extension/google-cse-migration-calculator.html?ref=c2-zenn-gh-b) · [TwitterAPI.io 410 移行ツール](https://everyinfra.github.io/everyinfra-browser-extension/twitterapi-io-migration-tool.html?ref=c2-zenn-gh-b) · [MCP Config バリデータ](https://everyinfra.github.io/everyinfra-browser-extension/mcp-config-validator.html?ref=c2-zenn-gh-b) · [robots/llms.txt チェッカー](https://everyinfra.github.io/everyinfra-browser-extension/robots-and-llms-txt-checker.html?ref=c2-zenn-gh-b)
- EveryInfra API コンソール（従量課金 USD）: [everyinfra.com/app](https://everyinfra.com/app?ref=c2-zenn-gh-b) · [Twitter API Docs](https://everyinfra.com/en/twitter-api?ref=c2-zenn-gh-b) · [Google AI Overview API](https://everyinfra.com/en/google-ai-overview-api?ref=c2-zenn-gh-b) · [@SocialJsonBot](https://t.me/SocialJsonBot?start=c2-zenn-gh-b)
