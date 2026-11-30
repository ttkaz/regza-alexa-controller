# 環境構築手順

## 設定済み（2026-12-01 JST 時点、会話・実画面で確認）
1. Alexa Developer Console で REGZA Controller、日本語（日本）、スマートホーム、独自のプロビジョニングを選択。
2. AWS Lambda を米国西部（オレゴン、us-west-2）で作成。関数名 regza-controller、Python 3.12、基本実行ロール、VPC・Function URL なし。
3. Alexa トリガーを追加し、対象のスキル ID を指定。
4. Alexa スマートホーム設定で v3、デフォルト・極東のエンドポイントに Lambda ARN を登録。
5. lambda/lambda_function.py をデプロイ。tests の3種類の JSON を個別にテストイベントとして実行。Discovery / TurnOn / TurnOff は成功（2.14 / 23.05 / 29.71 ms）。
6. Login with Amazon で REGZA Controller セキュリティプロファイルを作成。現時点ではプライバシー URL は仮 URL。
7. アカウントリンク: Auth Code Grant、PKCE OFF、認証 URI https://www.amazon.com/ap/oa 、トークン URI https://api.amazon.com/auth/o2/token 、HTTP Basic、scope profile:user_id。Client ID/Secret はコンソールから設定し、リポジトリには保存しない。
8. Alexa のリダイレクト URL 3件を LWA の Allowed Return URLs に登録。
9. 公開タブで説明・サンプル発話・Smart Home カテゴリー・アイコン（108/512 px）を登録。プライバシーとコンプライアンスの回答を保存。審査用資格情報は実物でない仮入力であり正式審査には使用不可。個人情報の回答は今後の認証実装に合わせて見直す。
10. 公開範囲 → 保存して続行 → 検証でプライバシーポリシー URL 未入力が唯一の指摘として表示された。

## 次の手順
- GitHub Pages を main /docs で有効化し、privacy.html をブラウザで開いて確認する。
- Alexa の日本語スキルプレビューと LWA の仮 URL を実際のプライバシーポリシー URL に差し替える。
- 個人情報の取り扱いと認証コードを整合させ、トークン検証と許可ユーザー制限を実装してから限定ベータを開始する。一般公開・正式審査は行わない。
- 既存アカウントをテスターとして招待し、認証と Echo Dot からの指示を確認する（未検証）。
- AWS の請求状況と予算アラートも確認する。

## アカウント関連の経緯
従来の Amazon.co.jp は正常だったが Amazon.com と開発者コンソールではロック画面。OTP 入力後も解除されず。日本のサポートでは対応不可との回答。旧公式案内は404で現行の根拠にできなかった。別の開発用アカウントで本人確認後、コンソールに入れた。既存 Echo Dot のアカウントは変更していない。既存ロックの原因や別アカウント利用の規約上の扱いは未確認。
