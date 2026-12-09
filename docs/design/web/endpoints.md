# BFF のエンドポイントの処理内容

この文書は、BFF のエンドポイントごとの処理内容とテストを説明する。

- IF（リクエスト、レスポンス、ステータスコードと条件）: [BFF の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/) にある。仕様から生成した文書で、この文書には書き写さない
- エラーレスポンスの形式と、入力の検証: [エラーレスポンス](error-responses.md)
- 認可 API に問い合わせる操作と、対象の所有者の ID: [認可 API への問い合わせ](authz-decision-call.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 利用者情報の取得（`GET /bff/me`）

- IF: [`GET /bff/me`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/MeApi/#get-bffme)
- 処理の流れの図: [全体像の「利用者情報の取得」](README.md#利用者情報の取得)
- 処理内容: `CurrentUser`（[CurrentUser](current-user.md)）の値に、`capabilities` を追加して返す。API と認証 API は呼ばない
- `capabilities.canCreateTask`: 自分の ID を対象の所有者として、認可 API に `task:create` を問い合わせた結果
- `capabilities.canChangePassword`: 自分の ID を対象の所有者として、認可 API に `account:change-password` を問い合わせた結果
- `capabilities` は、画面がボタンやリンクを表示するかどうかを決めるための値である。操作を止める役割は持たない（[認可 API への問い合わせの「画面の出し分け用の値の問い合わせ」](authz-decision-call.md#画面の出し分け用の値の問い合わせ)）
- 認可 API から可否を受け取れないときは、503 を返す（[認可 API への問い合わせの「可否を受け取れない場合の動作」](authz-decision-call.md#可否を受け取れない場合の動作)）
- テスト: Playwright で、利用者の種別とロールごとの出し分けを確かめる。確認内容は、[共通のヘッダーの「テスト」](screen-header.md#テスト) と [タスク一覧の画面の「テスト」](screen-task-list.md#テスト) にある

## タスクの一覧取得（`GET /bff/tasks`）

- IF: [`GET /bff/tasks`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#get-bfftasks)
- 処理の流れの図: [全体像の「タスクの一覧取得」](README.md#タスクの一覧取得)
- 対象の範囲: API の `GET /api/tasks` のクエリパラメーター `ownerId` で決める。API の処理内容は、[API のタスクの一覧取得](../api/endpoints.md) にある
  - 一般利用者: 自分の ID を渡し、自分が登録したタスクだけを取得する
  - 社員: `ownerId` を付けず、全件を取得する
- レスポンス: API が返したタスクから、一覧に使う項目（[TaskSummaryView](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Models/TaskSummaryView/)）だけを返す
- 単体テスト（`web/bff/src/test/` の `TaskViewServiceTest`）: 一般利用者の一覧は自分のタスクに絞り、社員の一覧は絞らないことを確かめる
- Playwright: 一覧の表示を確かめる。確認内容は、[タスク一覧の画面の「テスト」](screen-task-list.md#テスト) にある

## タスクの登録（`POST /bff/tasks`）

- IF: [`POST /bff/tasks`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#post-bfftasks)
- 処理の流れの図: [全体像の「タスクの登録」](README.md#タスクの登録)
- 入力の検証: [エラーレスポンスの「入力の検証」](error-responses.md#入力の検証) にある
- 登録者: `CurrentUser`（[CurrentUser](current-user.md)）の `id` を `X-User-Id`、`name` を `X-User-Name` として、API の `POST /api/tasks` に渡す。API は、この 2 つを登録者として保存する（[API のタスクの登録](../api/endpoints.md)）
- レスポンス: API が返したタスクを、一覧用の形式（[TaskSummaryView](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Models/TaskSummaryView/)）にして返す
- 単体テスト（`web/bff/src/test/` の `TaskViewServiceTest`）: 拒否された登録では API を呼ばないことを確かめる
- Playwright: 登録の操作を確かめる。確認内容は、[タスク登録の画面の「テスト」](screen-task-new.md#テスト) にある

## タスクの詳細取得（`GET /bff/tasks/{id}`）

- IF: [`GET /bff/tasks/{id}`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#get-bfftasksid)
- 処理内容とテスト: [タスクの詳細取得（`GET /bff/tasks/{id}`）](task-detail.md) にある。補足情報の縮退と `canComplete` の値を、別の文書に分けている

## タスクの完了（`POST /bff/tasks/{id}/complete`）

- IF: [`POST /bff/tasks/{id}/complete`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/TasksApi/#post-bfftasksidcomplete)
- 処理内容とテスト: [タスクの完了（`POST /bff/tasks/{id}/complete`）](task-complete.md) にある。順序の理由と、認可 API が拒否した場合の動作を、別の文書に分けている

## 会員登録（`POST /bff/signup`）

- IF: [`POST /bff/signup`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/SignupApi/#post-bffsignup)
- 処理内容とテスト: [会員登録（`POST /bff/signup`）](signup.md) にある。JWT を要求しない理由と、登録のあとの動作を、別の文書に分けている

## パスワードの変更（`PUT /bff/me/password`）

- IF: [`PUT /bff/me/password`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/MeApi/#put-bffmepassword)
- 処理内容とテスト: [パスワードの変更（`PUT /bff/me/password`）](password-change.md) にある。拒否される利用者と、対象の利用者を決める処理を、別の文書に分けている
