# ADR 0002: 既存 Flask・ngrok による REGZA ゲートウェイ

- 日付: 2026-12-01
- 状態: 採用

## 背景

AWS Lambda から自宅 LAN の REGZA を直接操作できない。既存 LINE Bot が Raspberry Pi / Flask / ngrok で稼働している。REGZA API の過去調査で独立 ON/OFF キーが確認されている。

## 判断

- 既存の Pi、Flask、ngrok を再利用し、Blueprint で REGZA 制御を分離する。MQTT 等の新規中継基盤は今回は採用しない。
- ngrok の割り当て済み固定 Dev Domain を使用し、再起動による URL 変更を防ぐ。LINE Webhook も移行する。
- LWA の Client ID・ユーザー ID 検証、ゲートウェイ共有トークン認証、REGZA Digest 認証を組み合わせる。HTTP リダイレクトは禁止する。
- 電源トグルではなく検証済みの独立 ON/OFF キーを利用する。
- 実状態取得ができないため、REGZA API の受付結果を Alexa 成功応答の根拠とする。状態取得・自発通知は提供しない。

## 理由と影響

既存資産を再利用し、構築工数と運用対象を減らす。固定 URL で設定変更を減らす。一方、LINE Bot とゲートウェイが同一プロセスに依存し、再起動時は両機能が一時停止する。ngrok・LWA・AWS の可用性や契約条件にも依存する。共有トークンの保護・更新が必要。既存 Flask の静的ファイル公開を停止した。詳細は security.md を参照。

## 確認結果

ローカルおよび ngrok 経由の制御、固定ドメイン移行、認証異常系、Alexa 音声による実機 ON/OFF に成功した。実状態取得、限定ベータ期限後の運用、ログの網羅性は未解決。
