# チャンネル制御（v0.3.0-dev.4）

- 状態: 採用。Alexa 結合試験は合格（2026-12-02、利用者確認）。
- 2026-12-02 の実機試験で数字キー 1〜12、地デジ、BS の切り替えを確認。CS は契約確認画面への遷移を確認し、番組視聴は未確認。これらのキーを確認済みに移動する。
- Alexa.ChannelController の ChangeChannel は channel.number が文字列の 1〜12 の場合のみ許可する。SkipChannels は整数の -1 / +1 のみ許可する（bool は不可）。
- Gateway action は channel_1〜channel_12、channel_up、channel_down。単一キー送信のみ許可し、steps は 1 に限定する。認証と認可、既存電源・音量・字幕処理は維持する。
- 数字キーは現在の放送波のリモコンプリセットとして扱う。地デジへの自動切り替え、放送局名指定、BS/CS の三桁番号指定、放送波切り替えの Alexa 公開は対象外。
- 実際のチャンネル状態は取得できないため、Alexa 応答で未測定の channel プロパティを報告しない。公式仕様は変更後のプロパティを応答に含めることを求めるため、公開認定向け仕様適合は未確認。試験した音声操作は成功。キー受付成功と実機状態は区別する。
- 公式仕様: https://developer.amazon.com/ja-JP/docs/alexa/device-apis/ja-alexa-channelcontroller.html
- Lambda 単体試験: 既存29項目と追加12項目、計41項目合格（モック使用）。数字キー全12個、上下、無効な番号・型・ペイロード、局名のみ、無効な endpoint、認可失敗、Gateway 失敗・例外を確認。Gateway は構文確認済み。作業環境に Flask がないため HTTP 結合試験は未実施。
- 次の確認: Raspberry Pi へのキー定義・Gateway デプロイ、ローカル HTTP 試験、既存 LINE Bot の回帰試験、Lambda デプロイ、デバイス再検出、Alexa 音声試験。

- 後続試験: Gateway 9/9、Alexa 9/9 合格。詳細は ../test-results.md。
