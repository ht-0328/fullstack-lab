# Keycloak への接続の設定

この文書は、認証 API が Keycloak に接続するための設定を説明する。認証 API は、この設定で、Keycloak の Admin API とトークンエンドポイントの両方を呼ぶ。

- 認証 API 全体の設計: [認証 API の全体像](README.md)

## 設定の項目

- 設定の値は、`auth/src/main/resources/application.yml` の `auth.keycloak` にある
- タイムアウトの既定値は、`auth/src/main/kotlin/com/example/fullstacklab/auth/keycloak/KeycloakProperties.kt` にある

| 項目 | 内容 |
|---|---|
| 接続先 | 環境変数 `KEYCLOAK_BASE_URL`（必須）。コンテナ間の URL（集約リポジトリの `compose.yaml` では `http://keycloak:8080`）を設定する |
| realm | 環境変数 `KEYCLOAK_REALM`。既定値は `customer` |
| クライアントの ID | 環境変数 `AUTH_API_CLIENT_ID`。既定値は `auth-api` |
| クライアントシークレット | 環境変数 `AUTH_API_CLIENT_SECRET`（必須）。値はリポジトリに置かない |
| タイムアウト | 接続 2 秒、読み取り 5 秒 |
| 失敗時の動作 | 認証 API は再試行しない。エラーへの変換は [エラーレスポンス](error-responses.md) にある |

- クライアント `auth-api` の定義は、[realm `customer` の定義](keycloak-realm-customer.md) にある
- `AUTH_API_CLIENT_SECRET` を Keycloak の側に渡す方法は、[realm `customer` の定義の「環境変数で置き換える値」](keycloak-realm-customer.md#環境変数で置き換える値) にある
