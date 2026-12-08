# Keycloak の realm `customer` の定義

この文書は、認証 API が使う Keycloak の realm `customer` の定義を説明する。realm `customer` は、一般利用者の Keycloak のユーザーとクライアントをまとめる。

- 定義のファイル: `auth/keycloak/import/customer-realm.json`。Keycloak は、起動時にこのファイルを取り込む
- 定義の置き場所: `auth` リポジトリに置く。学習用に置いた仮定である（[仮定 14](../../architecture/README.md#仮定)）
- 認証 API 全体の設計: [認証 API の全体像](README.md)

## realm 全体の設定

| 設定 | 値 | 説明 |
|---|---|---|
| `registrationAllowed` | `false` | Keycloak のログイン画面からは登録させない。このアプリでは、登録は認証 API だけが行う |
| `accessTokenLifespan` | `300` | アクセストークンの期限は 300 秒 |
| `sslRequired` | `none` | HTTP での接続を許す |
| realm ロール | `customer` | 一般利用者を示すロール。認証 API が、アカウントの登録で付与する |

## クライアント

どちらも、クライアントシークレットを持つクライアントである。

| クライアント | 役割 | 有効にしたフロー |
|---|---|---|
| `fullstack-lab-customer` | 前段が、一般利用者のログインに使う。認証 API は使わない。発行するアクセストークンの `aud`（トークンの宛先）に、`fullstack-lab-customer` を設定する | 認可コードフローだけ。PKCE は S256 を使う。Direct Access Grants は無効 |
| `auth-api` | 認証 API だけが使う。Admin API 用のトークンの取得と、現在のパスワードの確認に使う | サービスアカウントと Direct Access Grants。認可コードフローは無効 |

`auth-api` の用途は、[Admin API 用のトークン](keycloak-admin-token.md) と、[パスワードの変更の「現在のパスワードの確認」](password-change.md#現在のパスワードの確認) にある。

## `auth-api` のサービスアカウントのロール

どれも、`realm-management` のロールである。

| ロール | 用途 |
|---|---|
| `manage-users` | Keycloak のユーザーの作成、削除、ロールの付与、パスワードの再設定 |
| `view-users` | Keycloak のユーザーの参照 |
| `view-realm` | realm ロール `customer` の定義の取得 |

## テスト用の Keycloak のユーザー

- realm には、テスト用の Keycloak のユーザー `alice` と `bob` を定義している
- どちらも、realm ロール `customer` を持つ

## 環境変数で置き換える値

- 定義のファイルには、環境ごとに変わる値と秘密の値を書かず、`${名前}` の形式で書く
- Keycloak は、ファイルを取り込むときに、同じ名前の環境変数の値に置き換える

| 環境変数 | 置き換え先 |
|---|---|
| `CUSTOMER_APP_URL` | `fullstack-lab-customer` の、ログイン後とログアウト後の戻り先の URL |
| `CUSTOMER_CLIENT_SECRET` | `fullstack-lab-customer` のクライアントシークレット |
| `AUTH_API_CLIENT_SECRET` | `auth-api` のクライアントシークレット。認証 API に渡す同名の環境変数と同じ値にする |
| `LOCAL_TEST_USER_PASSWORD` | テスト用の Keycloak のユーザーのパスワード |

認証 API の側の環境変数は、[Keycloak への接続の設定](keycloak-connection.md) にある。

## 個人情報

- 一般利用者のメールアドレス、姓、名、パスワードは、この realm が保持する
- アプリの DB の `tasks` テーブルに保存する個人情報は、登録者の ID と名前だけである（[`tasks` テーブルの「個人情報」](../api/tasks-table.md#個人情報)）
- `tasks` テーブルの登録者の名前は、BFF が渡す利用者の表示名である（[API の呼び出し元とリクエストヘッダー](../api/callers-and-headers.md)）
