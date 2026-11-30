# REGZA Alexa Controller

REGZA 55Z700X を Alexa から既存の HTTP API で操作する個人開発プロジェクト。メーカー非公式。

## 現状 (v0.1.0)
AWS Lambda 上で Discovery / TurnOn / TurnOff の模擬応答を実装。2026-12-01 JST に AWS コンソールで3項目の単体テスト成功。実機への接続、トークン検証、状態取得、Alexa 結合試験は未実装・未確認。実機制御には使用しない。

- [構成](docs/architecture.md)
- [セットアップ](docs/setup.md)
- [設計判断](docs/adr/0001-smart-home-skill.md)
- [プライバシーポリシー](docs/privacy.html)

## ローカルテスト
Python 3.12 を推奨。リポジトリルートから `python -m unittest discover -s tests -v` を実行する。依存ライブラリ不要。

## 次の作業
プライバシーポリシー公開・検証、OAuth トークン検証、許可ユーザー制限、限定ベータテスト、実機接続。公開審査には未提出。認証情報・実際のアカウント ID・自宅 LAN 情報はコミットしない。
