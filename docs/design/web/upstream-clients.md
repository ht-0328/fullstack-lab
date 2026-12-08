# API、認可 API、認証 API の呼び出し

この文書は、BFF が API、認可 API、認証 API を呼ぶクライアントと、接続先、タイムアウト、リクエストヘッダーを説明する。

- クライアント: 各リポジトリが契約から生成して publish した、クライアントのライブラリで呼ぶ。呼び出し先のソースは参照しない（[仮定 10](../../architecture/README.md#仮定)）
- 成果物として配布する方針と理由: [ADR-0002 領域間のクライアントは成果物（Maven）として配布し、ソースを共有しない](../../adr/ADR-0002-distribute-clients-as-artifacts.md)
- 配布の仕組み: [生成クライアントの publish と取得](../shared/client-distribution.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## クライアント、接続先、タイムアウト

| 呼び出し先 | クライアントとバージョン | 接続先の環境変数 | タイムアウト |
|---|---|---|---|
| API | `api-client` 1.1.1（`apiClientVersion`） | `API_BASE_URL` | 接続 2 秒、読み取り 5 秒 |
| 認可 API | `authz-client` 1.0.1（`authzClientVersion`） | `AUTHZ_BASE_URL` | 接続 1 秒、読み取り 2 秒 |
| 認証 API | `auth-client` 1.0.1（`authClientVersion`） | `AUTH_API_BASE_URL` | 接続 2 秒、読み取り 5 秒 |

- クライアントのバージョンは、`web/bff/gradle.properties` にある。呼び出し先の契約が変わったら、ここを上げる
- タイムアウトの既定値は、`web/bff/src/main/kotlin/com/example/fullstacklab/bff/` の `task/ApiClientConfig.kt`、`authz/AuthzClient.kt`、`account/AccountService.kt` にある
- BFF は、どの呼び出しも再試行しない
- 呼び出し先が失敗したときに BFF が返すエラーは、[エラーレスポンス](error-responses.md) にある

## リクエストヘッダー

BFF は、受け取った JWT を呼び出し先に渡さない。次の表は、BFF が呼び出し先に渡すヘッダーである。

| ヘッダー | 渡す先 | 内容 |
|---|---|---|
| `X-Request-Id` | API、認可 API、認証 API のすべての呼び出し | BFF が受け取った `X-Request-Id` の値（[BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md)）。サービスをまたいで、同じ ID でログを追える |
| `X-User-Id`、`X-User-Name` | API の `POST /api/tasks` だけ | 登録者の ID と名前。値の出所は、[エンドポイントの処理内容の「タスクの登録」](endpoints.md#タスクの登録post-bfftasks) にある |

## テスト

- BFF の単体テストは、publish されたクライアントをそのまま使う。HTTP のレスポンスだけを `MockRestServiceServer` で差し替えて、BFF の処理を確かめる
- 確認内容は、各エンドポイントの文書の「テスト」にある（[BFF のエンドポイントの処理内容](endpoints.md)）
- 単体テストは、`web/bff/Dockerfile` の `test` ステージで実行する。このステージは、先に生成コードの検査を通す（[生成コードの検査（`check-generated`）](../shared/check-generated.md)）

## 関連

- API のエンドポイントごとの処理: [API の全体像](../api/README.md)
- 認可 API: [認可 API の全体像](../authz/README.md)
- 認証 API: [認証 API の全体像](../auth/README.md)
