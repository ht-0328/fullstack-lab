# エラーレスポンス

この文書は、BFF のエラーレスポンスの形式と、仕様に書いていない動作（`detail` の文言、ログ、API と認証 API のエラーの変換）、入力の検証を説明する。

- ステータスコードと、それを返す条件: [BFF の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/) の各エンドポイントの「レスポンス」にある
- エンドポイントごとの処理内容: [BFF のエンドポイントの処理内容](endpoints.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 形式

- 401 を除くエラーは、Problem Details（`application/problem+json`）で返す
- 401 だけは、Problem Details ではない。本文は空で、レスポンスに `WWW-Authenticate` ヘッダーが付く
- 401 を返す条件は、[JWT の検証](jwt-verification.md) にある

## ステータスコードごとの動作

次の表は、仕様に書いていない動作である。502 と 503 は仕様に定義していないので、返す条件もこの表に書く。

| ステータスコード | 動作 |
|---|---|
| 403 | 認可 API が操作を拒否したときの `detail` は、`この操作は許可されていません` である。拒否の理由は、ログにだけ出す |
| 502 | API または認証 API が 5xx を返した、レスポンスを返さない、または接続できないときに返す。`detail` は `upstream api error` で、API と認証 API のエラーの内容は画面に出さない |
| 503 | 認可 API から可否を受け取れないときに返す。`detail` は `authorization service unavailable` である |
| API または認証 API と同じ 4xx | API または認証 API が 4xx を返したときは、ステータスコードと本文をそのまま返す。例: 認証 API の 409（メールアドレスが登録済み）と 403（現在のパスワードが違う） |

- 503 を返す条件の詳細は、[認可 API への問い合わせの「可否を受け取れない場合の動作」](authz-decision-call.md#可否を受け取れない場合の動作) にある
- 期限日の補足情報の取得（API の `due-date-info`）の失敗だけは、動作が違う。BFF はエラーを返さない。[タスクの詳細取得の「補足情報の縮退」](task-detail.md#補足情報の縮退) にある
- タスクの詳細取得だけは、認可 API が閲覧を拒否したときも 404 を返す。理由は、[タスクの詳細取得（`GET /bff/tasks/{id}`）](task-detail.md) にある

## 入力の検証

- 入力の制約は、仕様の [bff.yaml](../../../web/openapi/bff.yaml) にある
- 検証するのは、仕様から生成したコントローラーのインターフェースと DTO である。生成したコードは、`web/bff/src/generated` にある
- 入力が制約に違反しているときは、認可 API、API、認証 API のどれも呼ばずに 400 を返す
