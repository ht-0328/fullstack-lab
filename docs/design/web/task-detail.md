# タスクの詳細取得（`GET /bff/tasks/{id}`）

この文書は、BFF のエンドポイント `GET /bff/tasks/{id}`（タスクの詳細取得）の処理内容を説明する。BFF は、タスクに、期限日の補足情報と `canComplete` を追加して返す。

- IF: [`GET /bff/tasks/{id}`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#get-bfftasksid)
- 処理の流れの図: [全体像の「タスクの詳細取得」](README.md#タスクの詳細取得)
- 認可 API に渡す値: [認可 API への問い合わせ](authz-decision-call.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 処理内容

- タスクの取得（[API のタスクの詳細取得](../api/endpoints.md)）は、認可 API への問い合わせより先に行う。登録者の ID が分からないと、認可 API に問い合わせられないためである
- 認可 API が拒否したときは、403 ではなく 404 を返す。タスクが無いときと同じレスポンスにして、その ID のタスクがあることを知らせないためである
- 補足情報は、節「補足情報の縮退」の条件で追加する
- `canComplete` は、節「`canComplete` の値」の条件で追加する
- エラーレスポンスの形式は、[エラーレスポンス](error-responses.md) にある

## 補足情報の縮退

- 補足情報は、API の `GET /api/tasks/{id}/due-date-info` で取得する（[API の期限日の補足情報](../api/due-date-info.md)）
- 補足情報を取得できなくても、BFF は詳細取得をエラーにしない。補足情報だけを空にして返す（縮退）
- 取得の結果は、`dueDateInfoStatus` で返す

| `dueDateInfoStatus` | 条件 | `dueDateInfo` |
|---|---|---|
| `NO_DUE_DATE` | タスクに期限日が無い。BFF は API の `due-date-info` を呼ばない | 空 |
| `AVAILABLE` | API の `GET /api/tasks/{id}/due-date-info` が 200 を返した | API が返した値 |
| `UNAVAILABLE` | `due-date-info` の呼び出しが失敗した。API の 502、ほかの 4xx と 5xx、タイムアウト、接続の失敗を区別しない | 空 |

- `UNAVAILABLE` のとき、BFF は `WARN` のログにタスクの ID と理由を出す

### API が 502 を返した場合の動作

- API は、外部サービスから補足情報を取得できないときに 502 を返す
- BFF は、この 502 を画面に返さない。`dueDateInfoStatus` を `UNAVAILABLE` にして、詳細を 200 で返す
- 補足情報以外の呼び出し（例: `GET /api/tasks/{id}`）で API が 5xx を返したときは、BFF は 502 を返す

## `canComplete` の値

- `canComplete` は、画面が「完了にする」のボタンを表示するかどうかを決めるための値である。操作を止める役割は持たない（[認可 API への問い合わせの「画面の出し分け用の値の問い合わせ」](authz-decision-call.md#画面の出し分け用の値の問い合わせ)）
- BFF は、この値を `GET /bff/tasks/{id}` と `POST /bff/tasks/{id}/complete` のレスポンスで返す
- タスクに完了日時が入っていれば、BFF は認可 API に問い合わせずに false にする
- 未完了なら、タスクの登録者の ID を対象の所有者として `task:complete` を問い合わせた結果にする
- 認可 API への問い合わせは、未完了のタスクで 2 回（`task:read` と `task:complete`）、完了済みのタスクで 1 回（`task:read`）である
- 認可 API から可否を受け取れないときは、503 を返す（[認可 API への問い合わせの「可否を受け取れない場合の動作」](authz-decision-call.md#可否を受け取れない場合の動作)）

## テスト

- 単体テスト（`web/bff/src/test/` の `TaskViewServiceTest`）: 次の内容を確かめる
  - 他人のタスクの詳細取得は、404 になる
  - 詳細に補足情報を追加する。取得できないときは `UNAVAILABLE` にする。期限日が無ければ、API の `due-date-info` を呼ばない
  - `canComplete` は、認可 API の結果に従う。完了済みでは、問い合わせずに false になる
- Playwright: 詳細の表示、補足情報の縮退、利用者の種別とロールごとの出し分けを確かめる。確認内容は、[タスク詳細の画面の「テスト」](screen-task-detail.md#テスト) にある
