# 環境構築手順

2026-12-01 JST 時点の実装・実画面に基づく記録。実際の秘密値、ドメイン、ID は記載しない。サービスの UI・仕様変更時は公式資料を再確認する。

## 1. Alexa / AWS / LWA

1. Alexa Developer Console で REGZA Controller、日本語（日本）、スマートホーム、独自のプロビジョニングを選択。
2. AWS Lambda を米国西部（オレゴン、us-west-2）で作成。関数名 regza-controller、Python 3.12、基本実行ロール、VPC・Function URL なし。タイムアウトは10秒を設定案とした（実設定値は要確認）。
3. Alexa トリガーを追加し、対象のスキル ID を指定。
4. Alexa スマートホーム設定で v3、デフォルト・極東のエンドポイントに Lambda ARN を登録。
5. Login with Amazon で REGZA Controller セキュリティプロファイルを作成。
6. アカウントリンク: Auth Code Grant、PKCE OFF、認証 URI `https://www.amazon.com/ap/oa`、トークン URI `https://api.amazon.com/auth/o2/token`、HTTP Basic、scope `profile:user_id`。Client ID/Secret はコンソールから設定する。
7. Alexa のリダイレクト URL 3件を LWA の Allowed Return URLs に登録。
8. GitHub Pages を main /docs で有効化し、privacy.html をブラウザで確認。Alexa のスキルプレビューと LWA のプライバシー URL に公開ページを設定する（LWA 側の最終設定は要確認）。
9. 公開タブで説明・サンプル発話・Smart Home カテゴリー・アイコン（108/512 px）、プライバシー・コンプライアンスを設定。審査用資格情報の仮入力は正式審査に使わない。
10. 検証後、限定ベータを開始し、既存 Echo Dot のアカウントをテスターとして招待する。アカウントリンクは開発用 LWA アカウントで成功した。一般公開・正式審査は行わない。

既存の限定ベータ期限は 2027-03-01。継続利用の方法は未確定。AWS 請求状況・予算アラートも確認する。

## 2. Raspberry Pi

既存 Ubuntu / Raspberry Pi 4 の `/home/ubuntu/app` と Python 3.12 仮想環境を利用。既存 Flask と requests を使用する。新規環境では必要な依存を既存アプリの手順に従って導入する。

`gateway/` の regza_control.py、regza_gateway.py、regza_remote_keys.py、test_regza_control.py をアプリディレクトリへ配置する。既存キー定義がある場合は差分を確認する。

既存の `~/.config/pinoko/secrets.toml` を利用する。実値はコミットしない。

```toml
[regza]
ip = "REGZA_LAN_IP"
user_id = "REGZA_USER_ID"
user_pw = "REGZA_PASSWORD"
rec_storage_id = "EXISTING_STORAGE_ID"

[regza_gateway]
token = "GENERATED_TOKEN"
```

既存 [regza] セクションを重複作成しない。REGZA のペアリング・録画用 ID は既存 API 調査環境で取得済みであり、新規取得手順は本書の対象外。

共有トークンは `python -c "import secrets; print(secrets.token_hex(32))"` で生成する。秘密ファイルは実行ユーザーだけが読める権限にする（例: chmod 600）。

既存 line_bot.py に追加する。

```python
from regza_gateway import create_regza_gateway

# 既存 secrets 読込後、Flask インスタンス生成時
app = Flask(__name__, static_folder=None)
app.register_blueprint(create_regza_gateway(
    config=secrets["regza"],
    token=secrets["regza_gateway"]["token"],
))
```

既存の app 生成行を置換し、二重生成しない。既存 Webhook 等は維持する。

```bash
cd /home/ubuntu/app
source .venv/bin/activate
python -m py_compile line_bot.py regza_control.py regza_gateway.py
sudo systemctl restart line-bot
sudo systemctl status line-bot --no-pager
```

既存 systemd サービスを利用する。新規サービス構築は未検証。5000番ポートの待受と LINE Bot の応答を確認する。

## 3. ngrok

実績バージョン 3.39.11。既存 systemd サービスは root で動作し、`/home/ubuntu/.config/ngrok/ngrok.yml` を使用する。無料アカウントの割り当て済み固定 Dev Domain を利用した。

既存設定をバックアップした上で、既存 `tunnels` 定義に domain と inspect を追加する（旧形式を維持）。

```yaml
tunnels:
  existing-tunnel:
    proto: http
    addr: 5000
    domain: YOUR-DEV-DOMAIN.ngrok-free.app
    inspect: false
```

既存の version、authtoken、トンネル名等は維持する。上記は設定全体ではない。

```bash
sudo ngrok config check --config /home/ubuntu/.config/ngrok/ngrok.yml
sudo systemctl restart ngrok
sudo systemctl status ngrok --no-pager
curl -s http://127.0.0.1:4040/api/tunnels | python -c 'import sys,json; [print(t["public_url"]) for t in json.load(sys.stdin)["tunnels"]]'
```

LINE Developers の Webhook URL を `https://YOUR-DEV-DOMAIN.ngrok-free.app/callback` に変更し、検証・実メッセージ応答を確認する。旧 URL を利用する他のクライアントがあれば更新する。

## 4. Lambda デプロイ

環境変数を設定する。

| キー | 内容 |
|---|---|
| REGZA_GATEWAY_URL | 固定ドメインの HTTPS URL + /regza/control |
| REGZA_GATEWAY_TOKEN | Raspberry Pi と同じ共有トークン |
| LWA_CLIENT_ID | LWA Client ID |
| LWA_ALLOWED_USER_ID | 許可する LWA ユーザー ID |

許可ユーザー ID は開発時に有効トークンの tokeninfo 応答から確認した。初回構築では実機転送を無効にした状態で、本人の要求を用いて確認する。アクセストークンはログに出さない。識別子の一時ログも確認後に削除する。現行コードは ID をログ出力しない。

`lambda/lambda_function.py` をデプロイする。登録済みデバイス名は Alexa アプリでも `テレビ` に変更する。endpointId は維持する。旧公式スキル等との名称重複に注意する。

## 5. 試験

- Windows のリポジトリルート: `python -m unittest discover -s tests -v`。
- Pi のアプリディレクトリ: `python test_regza_control.py on` / `off`（実機が動く）。
- ゲートウェイ: POST /regza/control に認証なしで 401、正しいトークンと power_on/off で 200、未対応操作で 400。認証値はローカル設定から取得する。
- ngrok 経由でも同じ結果を確認する。静的ファイルの GET は 404。
- Echo Dot: 「アレクサ、テレビつけて」「アレクサ、テレビ消して」。CloudWatch と実機動作を確認する。
- 既存 LINE Bot と他の Webhook の回帰試験を行う。

旧 v0.1.0 の3種類の AWS テスト JSON はスタブ用だった。現行コードでは有効な認証が必要で、正常系はモック単体試験または実際の Alexa から検証する。実トークンをテストイベントに保存しない。

## アカウント関連の経緯

従来の Amazon.co.jp は正常だったが Amazon.com と開発者コンソールではロック画面。OTP 入力後も解除されず。日本のサポートでは対応不可との回答。旧公式案内は404で現行の根拠にできなかった。別の開発用アカウントで本人確認後、コンソールに入れた。既存 Echo Dot のアカウントは変更していない。限定ベータ招待後、既存アカウントの LWA ログインではロックが発生したが開発用アカウントでリンクに成功した。既存ロックの原因や別アカウント利用の規約上の扱いは未確認。
