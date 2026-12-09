# パスワードの変更（`PUT /auth/v1/customers/{id}/password`）

この文書は、認証 API のエンドポイント `PUT /auth/v1/customers/{id}/password`（パスワードの変更）の処理内容と、現在のパスワードの確認を説明する。

- IF: [`PUT /auth/v1/customers/{id}/password`](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/Apis/CustomersApi/#put-authv1customersidpassword)
- 処理の流れの図: [全体像の「パスワードの変更」](README.md#パスワードの変更)
- 認証 API 全体の設計: [認証 API の全体像](README.md)

## 処理内容

- 入力の検証: 入力の制約（必須かどうか、文字数）は、仕様にある。検証するのは、仕様から生成したコードである
- 入力が制約に違反しているリクエストには、Keycloak を呼ばずに 400 を返す
- Admin API のパスワードの再設定（`reset-password`）は、現在のパスワードを確かめない。そのため、認証 API が、変更する前に現在のパスワードを確認する
- 現在のパスワードの確認では、`newPassword` を Keycloak に送らない
- `reset-password` では、`newPassword` を一時的でないパスワードとして設定する
- Admin API を呼ぶためのトークンは、[Admin API 用のトークン](keycloak-admin-token.md) にある
- 接続先とタイムアウトは、[Keycloak への接続の設定](keycloak-connection.md) にある

## 現在のパスワードの確認

- 現在のパスワードが正しいかどうかは、そのパスワードでトークンを取得できるかどうかで確かめる
- 使うフローは、Direct Access Grants である
- リクエストの送信先は、Keycloak のトークンエンドポイントである
- 送る値は、`grant_type=password`、クライアント `auth-api`（[realm `customer` の定義](keycloak-realm-customer.md)）の ID とクライアントシークレット、Admin API で取得した Keycloak のユーザーのユーザー名、現在のパスワードである
- 確認で取得したトークンは、確認にだけ使って破棄する

次の表は、トークンエンドポイントの 2xx と 4xx のレスポンスごとの、認証 API の動作である。5xx、接続の失敗、タイムアウトで返すエラーは、[エラーレスポンス](error-responses.md) にある。

| Keycloak のレスポンス | 認証 API の動作 |
|---|---|
| 2xx | 現在のパスワードが正しいとみなす |
| 400 か 401 で、本文に `invalid_grant` がある | 現在のパスワードが違うとみなし、403 を返す |
| `invalid_grant` の無い 400 | Keycloak が入力を拒否したものとして、400 を返す（[エラーレスポンス](error-responses.md)） |
| そのほかの 4xx（`invalid_grant` の無い 401 を含む） | 想定外のレスポンスとして、502 を返す |

## ログ

- パスワードの変更と、現在のパスワードの不一致を、Keycloak のユーザーの ID とリクエストの ID でログに記録する
- ログに出さない値は、[エラーレスポンスの「ログ」](error-responses.md#ログ) にある

## テスト

- 単体テスト: 現在のパスワードが違えば、`reset-password` を呼ばないことを確かめる
- 単体テスト: 現在のパスワードの確認に、新しいパスワードを送らないことを確かめる
- API テスト: 現在のパスワードが違うと 403 になることと、正しいと 204 になることを確かめる
- API テスト: 変更後は、新しいパスワードで Keycloak からトークンを取得でき、古いパスワードでは取得できないことを確かめる
- API テスト: 無い ID が 404 になることを確かめる
