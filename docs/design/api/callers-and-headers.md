# API の呼び出し元とリクエストヘッダー

この文書は、API の呼び出し元とリクエストヘッダーについて、次の 2 つを説明する。

- 呼び出し元: API を呼ぶのは誰か。API は、呼び出し元を確かめるか
- リクエストヘッダー: API が受け取るヘッダーに、呼び出し元が何を渡すか

API 全体の設計は、[API の全体像](README.md) にある。

## 呼び出し元

- API 自身は、呼び出し元を確かめない。認証も認可も行わない（[仮定 7](../../architecture/README.md#仮定)）
- このアプリでは、BFF だけが API を呼ぶ。BFF は、認証と認可を済ませてから呼ぶ
- 入口の Nginx は、API へ転送しない。`/api/` へのリクエストには 404 を返す（[入口（Nginx）のホストとパスの振り分け](../shared/nginx-routing.md)）

## リクエストヘッダー

ヘッダーの定義は、[API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#post-apitasks) にある。次の表は、このアプリで BFF が渡す値と、API での用途である。

| ヘッダー | BFF が渡す値 | API での用途 |
|---|---|---|
| `X-User-Id` | 利用者の ID（JWT の `sub`） | タスクの登録で、登録者の ID として保存する |
| `X-User-Name` | 利用者の表示名 | タスクの登録で、登録者の名前として保存する |
| `X-Request-Id` | 入口が付けたリクエストの ID | ログの各行に `requestId` として出す。BFF のログと同じ ID で追える |

- `X-User-Id` と `X-User-Name` を受け取るのは、タスクの登録（`POST /api/tasks`）だけである。`X-Request-Id` は、すべてのエンドポイントで受け取る
- `X-Request-Id` は、仕様には定義していない。そのため、IF の文書には出ない
