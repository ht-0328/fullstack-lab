# アカウントの参照（`GET /auth/v1/customers/{id}`）

この文書は、認証 API のエンドポイント `GET /auth/v1/customers/{id}`（アカウントの参照）の処理内容を説明する。

- IF: [`GET /auth/v1/customers/{id}`](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/Apis/CustomersApi/#get-authv1customersid)
- 処理の流れの図: [全体像の「アカウントの参照」](README.md#アカウントの参照)
- 認証 API 全体の設計: [認証 API の全体像](README.md)

## 処理内容

- Admin API で取得した Keycloak のユーザーの `id`、`email`、`lastName`、`firstName` を、レスポンスの `id`、`email`、`familyName`、`givenName` に設定する。ほかの項目は返さない
- Keycloak のユーザーに `email` が無ければ、`username` を `email` に設定する
- `lastName` か `firstName` が無ければ、対応する `familyName` か `givenName` に、空の文字列を設定する
- Admin API を呼ぶためのトークンは、[Admin API 用のトークン](keycloak-admin-token.md) にある
- 接続先とタイムアウトは、[Keycloak への接続の設定](keycloak-connection.md) にある
- Keycloak の失敗で返すエラーは、[エラーレスポンス](error-responses.md) にある

## テスト

- 単体テスト: Keycloak が 404 を返す ID を、アカウントが無いエラーにすることを確かめる
- API テスト: 登録したアカウントを ID で取得でき、登録した内容と同じであることを確かめる
- API テスト: 無い ID が 404 になることを確かめる
