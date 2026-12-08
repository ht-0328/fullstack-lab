# Admin API 用のトークン

この文書は、認証 API が Keycloak の Admin API を呼ぶためのトークンの取得と再利用を説明する。

- 認証 API 全体の設計: [認証 API の全体像](README.md)

## トークンの取得と再利用

- Admin API を呼ぶには、権限を持つトークンが必要である
- 認証 API は、Keycloak のクライアント `auth-api` のサービスアカウントで、トークンを取得する
- トークンエンドポイントは、このトークンの取得のほかに、[パスワードの変更](password-change.md) の現在のパスワードの確認にも使う
- サービスアカウントに付与したロールは、[realm `customer` の定義](keycloak-realm-customer.md) にある
- クライアントの ID とクライアントシークレットを認証 API に渡す設定は、[Keycloak への接続の設定](keycloak-connection.md) にある

次の図は、認証 API が Admin API を呼ぶたびに、トークンを取得するか再利用するかを決める分岐である。

```mermaid
flowchart TD
  start["認証 API が Admin API を呼ぼうとする"] --> has{"メモリにトークンがあるか"}
  has -->|"無い（起動後の最初の呼び出し）"| get["トークンエンドポイントに grant_type=client_credentials で求める"]
  has -->|"ある"| exp{"期限まで 30 秒以上あるか"}
  exp -->|"30 秒を切った"| get
  exp -->|"ある"| call["Authorization: Bearer ヘッダーに付けて Admin API を呼ぶ"]
  get --> keep["取得したトークンをメモリに保持する"]
  keep --> call
```

図に無い値と条件は、次のとおりである。

- トークンエンドポイントには、`grant_type=client_credentials` と合わせて、クライアントの ID とクライアントシークレットを送る
- 起動時にはトークンを取得しない。そのため、Keycloak が起動していなくても、認証 API は起動する（[稼働の確認](health.md)）
- トークンの期限は、トークンエンドポイントのレスポンスの `expires_in` で知る
- realm `customer` のアクセストークンの期限は、300 秒である（[realm `customer` の定義](keycloak-realm-customer.md)）
- 取得し直す境目の 30 秒という値は、`auth/src/main/kotlin/com/example/fullstacklab/auth/keycloak/KeycloakAdminClient.kt` にある

## テスト

- 単体テスト: トークンエンドポイントに、`grant_type=client_credentials` とクライアントシークレットを送ることを確かめる
- 単体テスト: アカウントの登録 1 回の中で、トークンの取得が 1 回だけで、続く Admin API の呼び出しが同じトークンを `Authorization: Bearer` ヘッダーに付けることを確かめる
