# タスクの完了（`POST /bff/tasks/{id}/complete`）

この文書は、BFF のエンドポイント `POST /bff/tasks/{id}/complete`（タスクの完了）の処理内容を説明する。BFF は、タスクを完了にして、完了後の詳細を返す。

- IF: [`POST /bff/tasks/{id}/complete`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#post-bfftasksidcomplete)
- 処理の流れの図: [全体像の「タスクの完了」](README.md#タスクの完了)
- 認可 API に渡す値: [認可 API への問い合わせ](authz-decision-call.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 処理内容

- タスクは、認可 API への問い合わせより先に、API の `GET /api/tasks/{id}` で取得する。登録者の ID を知るためである
- 認可 API が拒否したときは 403 を返し、API の完了は呼ばない。タスクの詳細取得と違い、404 にはしない
- 既に完了しているタスクでは、API の `POST /api/tasks/{id}/completion` が何も変更せずに今のタスクを返す（冪等。[API のタスクの完了](../api/task-completion.md)）。そのため、BFF は完了済みかどうかを区別しない
- レスポンスは、API が返したタスクを、タスクの詳細取得と同じ形式にしたものである。補足情報も、同じ条件で追加する（[タスクの詳細取得の「補足情報の縮退」](task-detail.md#補足情報の縮退)）
- 完了日時が入っているので、レスポンスの `canComplete` は false になる（[タスクの詳細取得の「`canComplete` の値」](task-detail.md#cancomplete-の値)）
- エラーレスポンスの形式は、[エラーレスポンス](error-responses.md) にある

## テスト

- 単体テスト（`web/bff/src/test/` の `TaskViewServiceTest`）: 拒否された完了では API を呼ばないことと、無いタスクの完了が 404 になることを確かめる
- Playwright: 完了の操作を確かめる。確認内容は、[タスク詳細の画面の「テスト」](screen-task-detail.md#テスト) にある
