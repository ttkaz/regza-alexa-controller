# システム構成

## 目標
Echo Dot → Alexa Smart Home Skill (v3) → AWS Lambda (us-west-2) → 自宅内制御エージェント → REGZA HTTP API。
認証には Login with Amazon を利用する。クラウドから自宅への経路は未決定。既存 Raspberry Pi の利用、外向き接続による MQTT などを候補とする。テレビ API の直接インターネット公開は行わない。

## 現在
Lambda は Discovery と PowerController の模擬応答のみ。状態は保持せず、実際の電源操作成功を示すものではない。認証・認可は未実装。OAuth の設定は済んでいるが認証成功は未確認。

## 課題
- LWA トークンの検証、対象アプリ・許可ユーザーの確認、失敗時の適切な Alexa エラー応答。
- Alexa の実際の Discovery / ON / OFF 要求と応答仕様の検証。
- 電源状態を取得できない場合のトグル制御。状態確認方法を検証し、ON/OFF の冪等性を確保する。
- 既存アカウントの Echo Dot から限定ベータで使えるかの確認。
