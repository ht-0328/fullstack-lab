# API のエンドポイントの処理内容

この文書は、API のエンドポイントごとの処理内容とテストと、エラーレスポンスの形式を説明する。

- IF（リクエスト、レスポンス、ステータスコードと条件）: [API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/api/) にある。仕様から生成した文書で、この文書には書き写さない
- API 全体の設計: [API の全体像](README.md)

## タスクの一覧取得（`GET /api/tasks`）

- IF: [`GET /api/tasks`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#get-apitasks)
- 処理内容: [`tasks` テーブル](tasks-table.md) のタスクを、ID の大きい順（新しい順）に返す。クエリパラメーターの `ownerId` があれば、登録者の ID（`created_by`）が一致するタスクだけにする
- テスト: API テストで、登録したタスクが一覧に出ることと、`ownerId` で絞り込むと他の利用者のタスクが出ないことを確かめる

## タスクの登録（`POST /api/tasks`）

- IF: [`POST /api/tasks`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#post-apitasks)
- 入力の検証: 入力の制約（必須かどうか、文字数、日付の形式）は、仕様にある。検証するのは、仕様から生成したコードである
- 処理内容: ヘッダー `X-User-Id` と `X-User-Name`（[呼び出し元とリクエストヘッダー](callers-and-headers.md)）の値を登録者として、[`tasks` テーブル](tasks-table.md) に 1 行追加する
- テスト: API テストで、登録できることと、入力が制約に違反しているときとヘッダーが無いときに 400 になることを確かめる

## タスクの詳細取得（`GET /api/tasks/{id}`）

- IF: [`GET /api/tasks/{id}`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#get-apitasksid)
- 処理内容: ID で、[`tasks` テーブル](tasks-table.md) からタスクを 1 件取得する
- テスト: API テストで、登録したタスクを取得できることと、無い ID が 404 になることを確かめる

## 期限日の補足情報の取得（`GET /api/tasks/{id}/due-date-info`）

- IF: [`GET /api/tasks/{id}/due-date-info`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#get-apitasksiddue-date-info)
- 処理内容とテスト: [期限日の補足情報](due-date-info.md) にある。外部サービスを呼び出すので、設定とエラー時の動作を、別の文書に分けている

## タスクの完了（`POST /api/tasks/{id}/completion`）

- IF: [`POST /api/tasks/{id}/completion`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#post-apitasksidcompletion)
- 処理内容とテスト: [タスクの完了](task-completion.md) にある。何回呼んでも結果が同じになる作りの理由を、別の文書に分けている

## エラーレスポンスの形式

- どのエラーも、Problem Details（`application/problem+json`）で返す
- ステータスコードと、それを返す条件は、IF の文書の各エンドポイントの「レスポンス」にある
