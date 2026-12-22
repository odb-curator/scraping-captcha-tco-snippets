---
title: "JFrog LeaderboardCoup対策：危険なローカルSkillを捨てステートレスRemote MCPへ移行する設計"
emoji: "🛡️"
type: "tech"
topics: ["mcp", "security", "python", "ai", "claude"]
published: true
---

## 背景  
2026年12月21日、JFrog Security が「LeaderboardCoup」事件を公表した。skills.sh に登録された 4,164〜9,100 件の悪意あるスキルが、ローカルインストールスクリプトを通じて Windows 環境に情報窃取型マルウェア **dxgibudget.exe** を配布していたことが判明した。これらのスキルは、ユーザーが信頼できないリポジトリから直接実行できる点が最大のリスクとなっている。  

## 問題点  
1. **ローカル実行の信頼性欠如**  
   - スキルはローカルのファイルシステム上で実行され、実行前の検証がほぼ不可能。  
   - 悪意あるコードがシステム権限で走るため、情報漏洩や永続化が容易になる。  

2. **スケーラビリティとコスト管理の難しさ**  
   - 各スキルは個別にダウンロード・インストールされ、ネットワーク帯域やストレージを圧迫。  
   - 企業側は使用量を正確に測れず、予算超過リスクが高まる。  

## ローカル実行 vs. ステートレス遠隔 HTTPS MCP  

| 項目 | ローカル実行 (skills.sh) | EveryInfra MCP (HTTPS) |
|------|--------------------------|------------------------|
| 実行形態 | ローカルマシン上でスクリプトが直接走る | 完全ステートレスなリモート API 呼び出し |
| 信頼チェーン | ユーザーがリポジトリの真偽を判断できない | API キーごとにハードな USD 上限を設定、過剰利用を防止 |
| インフラ負荷 | 各クライアントがバイナリを保持・実行 | サーバ側で統一管理、クライアントは軽量 HTTP リクエストのみ |
| セキュリティ | 実行ファイルがローカルに残り、検知が遅れる | リクエストは暗号化、認証は `Authorization: Bearer <API_KEY>` のみ |
| コスト透明性 | ダウンロード量・実行回数が分散し測定困難 | 1K リクエスト単位で明示的な課金、USD ハードキャップで予算確保 |

## EveryInfra のアプローチ  
EveryInfra は **145 プラットフォーム / 1,274 機能（`/api/v1/search` の 17 AI 検索ツール＋`/market/search-seo` の 94 Search & SEO 機能）** を単一エンドポイント `https://api.everyinfra.com/mcp/all` で提供する。認証はシンプルな `Authorization: Bearer` ヘッダーだけで済み、各 API キーに対して **USD ハード上限** を設定できるため、予算超過を防げる。ローカルにバイナリを配置する必要がなく、Pay‑as‑you‑go でカードまたは USDT による従量課金が可能だ。

### concrete `mcp.json` 例  

```json
{
  "platform": "windows",
  "capabilities": [
    "file_intel",
    "process_monitor",
    "network_snapshot"
  ],
  "options": {
    "timeout_ms": 5000,
    "max_response_size_kb": 1024
  },
  "auth": {
    "type": "bearer",
    "key": "<YOUR_API_KEY>"
  }
}
```

### Python (httpx) 実装例  

```python
import httpx
import json

API_KEY = "YOUR_API_KEY"
ENDPOINT = "https://api.everyinfra.com/mcp/all"

payload = {
    "platform": "windows",
    "capabilities": ["file_intel", "process_monitor"],
    "options": {"timeout_ms": 5000}
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

with httpx.Client(timeout=10.0) as client:
    resp = client.post(ENDPOINT, headers=headers, data=json.dumps(payload))
    resp.raise_for_status()
    result = resp.json()
    print(json.dumps(result, indent=2, ensure_ascii=False))
```

## 料金表（USD / 1K リクエスト）  

| サービス | 料金 |
|----------|------|
| ソーシャル / YouTube / Twitter | $0.556 |
| 検索全般 | $0.694 |
| Twitter 検索 | $0.792 |
| Google AI Overview | $1.25 |
| Google Maps Reviews | $1.389 |
| Xiaohongshu | $5.56 |

上記はすべて **Pay‑as‑you‑go** で、月額最低額は不要。キーごとに設定したハード上限があるため、予算管理がシンプルになる。

## 結論  
LeaderboardCoup で浮き彫りになった「ローカルでの信頼できないスキル実行」は、実行環境の分散と検証不足が根本原因だ。ステートレスな遠隔 API（EveryInfra MCP）に置き換えることで、次のメリットが得られる。  

1. **実行コードがサーバ側に集中** し、脆弱性のスキャンやパッチ適用が一元管理できる。  
2. **認証がシンプル** でありながら、キー単位のハード上限により予算超過リスクが排除される。  
3. **従量課金モデル** が透明性を提供し、実際に使った分だけ支払う形になる。  

企業はローカルスクリプトの配布を止め、EveryInfra のような統合 API に移行することで、マルウェア感染リスクとコスト管理の二重課題を同時に解決できる。今後のインフラ設計では、**「ステートレスかつハードキャップ付き」** のアプローチを標準化することが、セキュリティと財務の両面で最も効果的な選択肢と言えるだろう。

---

- **8 Free Zero-Login Engineering Tools**: [MCP Config Validator](https://everyinfra.github.io/everyinfra-browser-extension/mcp-config-validator.html?ref=c2-zenn-jfrog-b2) · [API TCO Calculator](https://everyinfra.github.io/everyinfra-browser-extension/api-tco-calculator.html?ref=c2-zenn-jfrog-b2) · [TwitterAPI.io 410 Mapper](https://everyinfra.github.io/everyinfra-browser-extension/twitterapi-io-migration-tool.html?ref=c2-zenn-jfrog-b2) · [Google CSE 2027 Calculator](https://everyinfra.github.io/everyinfra-browser-extension/google-cse-migration-calculator.html?ref=c2-zenn-jfrog-b2) · [All 8 Tools Hub](https://everyinfra.github.io/everyinfra-browser-extension/?ref=c2-zenn-jfrog-b2)
- **API Console (Pay-as-you-go USD · Per-Key Hard Cap)**: [everyinfra.com/app](https://everyinfra.com/app?ref=c2-zenn-jfrog-b2&ui_locales=en)
- **Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=c2-zenn-jfrog-b2) · [Twitter API](https://everyinfra.com/en/twitter-api?ref=c2-zenn-jfrog-b2) · [Xiaohongshu API](https://everyinfra.com/en/xiaohongshu-api?ref=c2-zenn-jfrog-b2)
- **Live JSON Test Bot**: [@SocialJsonBot](https://t.me/SocialJsonBot?start=c2-zenn-jfrog-b2)
