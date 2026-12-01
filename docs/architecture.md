# システム構成

## v0.2.0（2026-12-01 JST）

```mermaid
flowchart TD
    E[Echo Dot] --> A[Alexa Smart Home Skill v3]
    A -->|OAuth access token| L[AWS Lambda / us-west-2]
    L -->|tokeninfo| W[Login with Amazon]
    L -->|HTTPS / Bearer Token| N[ngrok 固定 Dev Domain]
    N --> F[既存 Flask / Raspberry Pi 4]
    F --> B[regza_gateway.py / Blueprint]
    B --> C[regza_control.py]
    C -->|HTTP Digest| R[REGZA 55Z700X]
    F --> X[既存 LINE Bot]
```

テレビ API の直接インターネット公開は行わない。既存 Raspberry Pi・Flask・ngrok を再利用する。MQTT は候補だったが今回は採用しない。

## コンポーネント

| コンポーネント | 責務 |
|---|---|
| lambda/lambda_function.py | Discovery、PowerController、LWA 認証・認可、ゲートウェイ呼び出し、Alexa 応答 |
| gateway/regza_gateway.py | POST /regza/control、共有トークン認証、操作許可リスト、HTTP エラー応答 |
| gateway/regza_control.py | REGZA HTTP Digest 認証、検証済みキー送信、受付結果判定 |
| gateway/regza_remote_keys.py | 既存 API 調査のキー定義 |
| 既存 line_bot.py | Flask ホスト、Blueprint 登録。別プロジェクト管理 |

## 認証と制御

1. Lambda は LWA tokeninfo の応答から Client ID (`aud`)、有効期限情報 (`exp`)、ユーザー ID を検証する。
2. 許可ユーザー ID と一致しない場合は処理を中断する。
3. Lambda は HTTPS で共有 Bearer Token と操作名をゲートウェイへ送信する。HTTP リダイレクトは禁止する。
4. Flask はトークンを `hmac.compare_digest` で比較し、許可された操作のみ実行する。
5. REGZA へ HTTP Digest 認証付き GET `/remote/remote.htm?key=...` を送信する。HTTP 200 かつ本文 `0` を受付成功とする。

## インターフェース

`POST /regza/control`、Content-Type: application/json、Authorization: Bearer TOKEN。

要求: `{"action":"power_on"}` または `{"action":"power_off"}`。
成功: HTTP 200、`{"status":"ok","action":"power_on"}`（OFF の場合は power_off）。

| HTTP | 意味 |
|---|---|
| 400 | 不正な要求・未対応操作 |
| 401 | ゲートウェイ認証失敗 |
| 502 | REGZA 通信・受付失敗 |
| 504 | REGZA 通信タイムアウト |

ON は `40BF7E`、OFF は `40BF7F`。トグル `40BF12` は使用しない。同じ状態への指示で状態が反転しないことを実機確認済み。

Alexa の endpointId は `regza-55z700x`、friendlyName は `テレビ`。PowerController は retrievable/proactivelyReported ともに false。成功時の powerState は指示した状態であり、実測値ではない。

## 課題

- 実際の電源状態取得。
- Alexa 限定ベータ期限後の継続運用。
- Alexa 応答期限を含む遅延・障害時挙動の追加検証。
- 音量・チャンネル等の追加インターフェース設計。
