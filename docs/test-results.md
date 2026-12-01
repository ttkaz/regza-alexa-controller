# 試験結果

2026-12-01 JST。会話中の実行ログと利用者による実機確認に基づく。網羅的な製品検証ではない。

## v0.1.0

AWS コンソールのスタブ試験: Discovery 2.14 ms、TurnOn 23.05 ms、TurnOff 29.71 ms、すべて成功。限定ベータで音声指示が Lambda まで到達。実機は未接続だった。

## v0.2.0 実機・結合試験

| 項目 | 結果 |
|---|---|
| REGZA 直接 ON/OFF、同一状態維持 | 合格（利用者確認） |
| Flask ローカル認証なし | 401 |
| Flask ローカル ON/OFF | 200・実機動作 |
| Flask 未対応操作 | 400 |
| ngrok 経由認証・ON/OFF | 合格 |
| 固定ドメイン移行・再起動 | 合格 |
| LINE Webhook 移行時の回帰 | 合格 |
| Alexa 実機 ON/OFF | 合格 |
| リダイレクト禁止・名称変更後の音声 ON/OFF | 合格 |
| 静的ファイル公開停止後の外部 GET（8パス） | 404 |
| 同修正後のゲートウェイ認証なし | 401 |
| 静的公開停止後の LINE Bot 最終回帰 | 未確認 |

Lambda の実機制御時の報告値: ON 958.59 ms、OFF 542.48 ms。音声認識・テレビ本体起動時間は含まない。LWA 検証のみの試験は 593.39 ms。いずれも少数回の測定で性能保証ではない。

## 異常系

| 項目 | 方法 | 結果 |
|---|---|---|
| トークンなし | AWS テストイベント | LWA authentication rejected、2.06 ms |
| 不正トークン | AWS テストイベント | LWA HTTP error: 400、636.64 ms |
| Client ID 不一致 | 環境変数一時変更・音声指示 | 合格・実機無反応 |
| 許可ユーザー ID 不一致 | 同上 | 合格・実機無反応 |
| 不正 endpointId | モック単体試験 | NO_SUCH_ENDPOINT、操作なし |
| ゲートウェイトークン不一致 | 環境変数一時変更・音声指示 | 利用者確認で合格 |
| ゲートウェイ接続失敗 | 同上（予約済み無効ドメイン） | 利用者確認で合格 |
| 未対応指示 | モック単体試験 | INVALID_DIRECTIVE、操作なし |
| 正常設定復旧後 ON/OFF | 音声指示 | 合格 |

トークンなし・不正トークンの AWS 試験では提示ログで処理中断を確認したが、応答 JSON と実機無反応の直接記録はない。環境変数変更試験後は正常値に復旧し音声操作に成功した。

## 自動単体試験

`python -m unittest discover -s tests -v`

実行結果: `Ran 11 tests in 0.035s` / `OK`。

| テスト | 対象 |
|---|---|
| test_discover | endpointId・名称・操作なし |
| test_power_on / test_power_off | 応答・操作名 |
| test_missing_token / test_invalid_token | 認証エラー応答・操作なし |
| test_unauthorized_user | 認可エラー応答・操作なし |
| test_invalid_endpoint | 不正 endpointId・操作なし |
| test_unsupported_directive | 未対応指示・操作なし |
| test_gateway_failure / test_gateway_exception | 通信失敗応答 |
| test_redirect_blocked | 301/302/303/307/308 の禁止ハンドラ |

認証・転送関数はモック化しており、LWA API 自体の検証ではない。リダイレクト試験はハンドラの戻り値検証であり、実 HTTP サーバーを使った追随禁止の結合試験は未実施。
