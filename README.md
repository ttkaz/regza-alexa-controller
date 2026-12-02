# REGZA Alexa Controller

REGZA 55Z700X を Alexa から既存の HTTP API で操作する個人開発プロジェクト。メーカー非公式。

## 現状 (v0.3.0)

2026-12-01 JST に Echo Dot から「テレビをつけて」「テレビを消して」で実機制御に成功。赤外線は使用しない。LWA トークン検証、許可ユーザー制限、ゲートウェイ認証を実装済み。限定ベータで運用中。正式審査・一般公開は未実施。

対応機能: Discovery、電源 ON/OFF、相対音量調整（既定±2）、字幕循環切り替え、チャンネル番号1〜12・上下。数字キーは現在の放送波に作用する。録画開始はタイムシフト利用のため対象外、ミュートは保留。実状態取得は未対応で、成功応答は REGZA API のコマンド受付を示す。2026-12-02 に dev.4 の音声・Gateway 各9項目合格。

- [構成](docs/architecture.md)
- [セットアップ](docs/setup.md)
- [設計判断 0001](docs/adr/0001-smart-home-skill.md)
- [設計判断 0002](docs/adr/0002-regza-gateway.md)
- [試験結果](docs/test-results.md)
- [セキュリティ](docs/security.md)
- [変更履歴](CHANGELOG.md)
- [プライバシーポリシー](docs/privacy.html)

## ローカルテスト

Python 3.12 推奨。リポジトリルートから `python -m unittest discover -s tests -v` を実行する。Lambda 単体試験は標準ライブラリのみで動作し、外部通信・実機操作をモック化する。dev.4 で41項目合格。

ゲートウェイの実機試験には Raspberry Pi、REGZA、requests、既存の認証設定が必要。単体試験とは分離する。

## 次の作業

テレビ操作の機能開発は一区切りとし、保守運用へ移行する。[運用・残課題](docs/operations.md)を参照。電源状態取得、限定ベータ期限（2027-03-01）への対応、プライバシー記述との整合性確認、セキュリティ残課題は別途管理する。認証情報・実際のアカウント ID・自宅 LAN 情報・公開ゲートウェイの実 URL はコミットしない。
