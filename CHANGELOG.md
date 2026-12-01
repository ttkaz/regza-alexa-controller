# Changelog

## v0.2.0 — 2026-12-01（リリース準備中）

- Alexa の音声指示による REGZA 55Z700X の実機電源 ON/OFF。
- LWA トークン検証・Client ID 検証・許可ユーザー認可。
- Raspberry Pi の Flask Blueprint ゲートウェイと共有トークン認証。
- ngrok 固定 Dev Domain への移行、既存 LINE Webhook 更新。
- 独立 ON/OFF キーを使用した REGZA HTTP Digest 制御。
- Lambda HTTP リダイレクト禁止、デバイス名を「テレビ」に変更。
- 自動単体試験11項目へ拡充、実機・異常系試験結果記録。
- 付随対応: 既存 Flask の静的ファイル公開停止とアクセスログ調査。

未解決事項は docs/security.md、docs/test-results.md、docs/architecture.md に記録。タグ付け・最終回帰確認は未完了。

## v0.1.0 — 2026-12-01 JST の試験記録

- Alexa Smart Home Skill v3 と Lambda の Discovery / TurnOn / TurnOff スタブ。
- AWS コンソールで3項目成功。
- README、構成、セットアップ、ADR、プライバシーページの初期整備。
- 実機接続・トークン検証は当時未実装。
