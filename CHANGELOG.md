# Changelog

## v0.3.0 — 2026-12-02（リリース候補）

- StepSpeaker による相対音量調整、既定±2、キー間隔100ms。明示的な±10も±2になる制約あり。
- ToggleController による字幕循環操作、別名「文字表示」「字幕切り替え」、定型アクションによる発話補完。
- ChannelController による番号1〜12・上下操作。
- dev.4 の単体41項目、Gateway 9項目、音声9項目合格。
- AWS CLI デプロイ手順と運用課題の整理。
- 録画開始は対象外、ミュートは保留。タグ・正式版の再デプロイは未実施。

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
