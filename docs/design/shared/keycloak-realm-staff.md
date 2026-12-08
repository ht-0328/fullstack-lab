# Keycloak の realm `staff` の定義

この文書は、社員のログインに使う Keycloak の realm `staff` の定義を説明する。定義は、集約リポジトリの `keycloak/import/staff-realm.json` にある（[仮定 14](../../architecture/README.md#仮定)）。

- 役割: ローカルで動かせない Okta の代わりである
- グループとクレーム: 社員のロールを IdP のグループの名前で受け取るという仮定（[仮定 5](../../architecture/README.md#仮定)）に合わせて、グループの名前をクレームで出す
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## realm 全体の設定

| 設定 | 値 | 説明 |
|---|---|---|
| `registrationAllowed` | `false` | Keycloak のログイン画面からは登録させない |
| `accessTokenLifespan` | `300` | アクセストークンの期限は 300 秒 |
| `sslRequired` | `none` | HTTP での接続を許す |
| グループ | `task-viewer`、`task-admin` | 社員のロールの名前。認可 API の設定のロールの名前と同じにする（[認可 API の設定](../authz/settings.md)） |

## クライアント

realm に定義したクライアントは `fullstack-lab-staff` の 1 つで、クライアントシークレットを持つ。

| 項目 | 内容 |
|---|---|
| 利用元 | 社員用の前段 `oauth2-proxy-staff`（[前段（oauth2-proxy）](oauth2-proxy.md)） |
| 有効なフロー | 認可コードフロー（PKCE は S256）だけ。Direct Access Grants（ユーザー名とパスワードを直接送ってトークンを取得するフロー）は無効 |
| ログイン後のリダイレクト先 | `${STAFF_APP_URL}/oauth2/callback` |
| ログアウト後のリダイレクト先 | `${STAFF_APP_URL}/*` |

### アクセストークンのクレーム

| クレーム | 内容 | 用途 |
|---|---|---|
| `aud` | `fullstack-lab-staff` | BFF が宛先として確かめる（[JWT の検証](../web/jwt-verification.md)） |
| `groups` | Keycloak のユーザーが入っているグループの名前の配列。パスの `/` は付けない | BFF がロールとして読む（[CurrentUser](../web/current-user.md)）。Okta がグループをこの名前のクレームで出すという仮定に合わせている |

## テスト用の Keycloak のユーザー

| ユーザー名 | グループ |
|---|---|
| `carol` | `task-viewer` |
| `dave` | `task-admin` |

## 環境変数

定義のファイルの `${名前}` は、Keycloak がインポートのときに、次の環境変数の値に置き換える。仕組みは、[Keycloak のコンテナ](keycloak-container.md) の「定義のファイルの環境変数」にある。

| 環境変数 | 用途 |
|---|---|
| `STAFF_APP_URL` | `fullstack-lab-staff` の、ログイン後とログアウト後のリダイレクト先の URL |
| `STAFF_CLIENT_SECRET` | `fullstack-lab-staff` のクライアントシークレット |
| `LOCAL_TEST_USER_PASSWORD` | テスト用の Keycloak のユーザーのパスワード |

## 確認方法

`groups` クレームからロールを取得できることは、[スモークテスト](smoke-test.md) の「ログイン」のまとまりで確かめる。
