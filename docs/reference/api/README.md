# fullstack-lab Task API

タスクを管理する API。タスクの登録、一覧取得、詳細取得、完了と、期限日の補足情報（営業日かどうかと祝日の名前）の取得を提供する。認証と認可は行わない。fullstack-lab では、BFF が認証と認可を済ませてから呼ぶ。

- バージョン: 1.1.1
- 仕様: `api/openapi/api.yaml`
- 接続先: `http://api:8080`
- この文書は、仕様から `./scripts/generate.sh` で生成したものである。手では直さない

## エンドポイント

| エンドポイント | 機能 |
|---|---|
| [`POST /api/tasks/{id}/completion`](Apis/TasksApi.md#completeTask) | タスクの完了 |
| [`POST /api/tasks`](Apis/TasksApi.md#createTask) | タスクの登録 |
| [`GET /api/tasks/{id}`](Apis/TasksApi.md#getTask) | タスクの詳細取得 |
| [`GET /api/tasks/{id}/due-date-info`](Apis/TasksApi.md#getTaskDueDateInfo) | 期限日の補足情報の取得 |
| [`GET /api/tasks`](Apis/TasksApi.md#listTasks) | タスクの一覧取得 |


## モデル

リクエストとレスポンスの本文の定義。

- [CreateTaskRequest](Models/CreateTaskRequest.md): タスクを登録するリクエストの本文。
- [DueDateInfo](Models/DueDateInfo.md): タスクの期限日の補足情報。外部サービス（カレンダー API）から取得した内容を返す。
- [ProblemDetail](Models/ProblemDetail.md): エラーの内容。RFC 9457 の Problem Details 形式（application/problem+json）で返す。
- [Task](Models/Task.md): タスク。登録、一覧取得、詳細取得、完了のレスポンスで返す。

