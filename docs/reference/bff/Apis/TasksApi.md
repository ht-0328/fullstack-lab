# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`POST /bff/tasks/{id}/complete`](#completeTask) | タスクの完了 |
| [`POST /bff/tasks`](#createTask) | タスクの登録 |
| [`GET /bff/tasks/{id}`](#getTaskDetail) | タスクの詳細取得 |
| [`GET /bff/tasks`](#listTasks) | タスクの一覧取得 |


<a name="completeTask"></a>
## `POST /bff/tasks/{id}/complete`

タスクの完了

ID で指定したタスクを完了にし、完了後の詳細を返す。冪等であり、既に完了しているタスクは変更せずに返す。fullstack-lab では、タスクを登録した一般利用者本人と、ロール task-admin の社員に許可する。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | Long | 必須 | 対象のタスクの ID |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 指定した ID のタスクがあり、完了を許可されている（既に完了している場合を含む）。completedAt が入り、canComplete が false の詳細を返す | [TaskDetailView](../Models/TaskDetailView.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |
| 403 | 認可 API が拒否した（他人のタスク、task-viewer の社員） | [ProblemDetail](../Models/ProblemDetail.md) |
| 404 | 指定した ID のタスクが無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="createTask"></a>
## `POST /bff/tasks`

タスクの登録

タスクを 1 件登録し、登録したタスクを返す。ログイン中の利用者を登録者にする。fullstack-lab では、一般利用者と、ロール task-admin の社員に許可する。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `CreateTaskInput` | 本文 | [CreateTaskInput](../Models/CreateTaskInput.md) | 必須 | 登録するタスクの内容 |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 201 | タスクを登録できた。登録したタスクを返す | [TaskSummaryView](../Models/TaskSummaryView.md) |
| 400 | リクエストの本文が CreateTaskInput の制約を満たさない | [ProblemDetail](../Models/ProblemDetail.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |
| 403 | 認可 API が拒否した（task-viewer の社員など） | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="getTaskDetail"></a>
## `GET /bff/tasks/{id}`

タスクの詳細取得

ID で指定したタスクの詳細に、期限日の補足情報と canComplete を加えて返す。補足情報を取得できないときもエラーにせず、dueDateInfoStatus を UNAVAILABLE にして返す。fullstack-lab では、一般利用者には、自分が登録したタスクの閲覧だけを許可する。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | Long | 必須 | 対象のタスクの ID |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 指定した ID のタスクがあり、閲覧を許可されている。補足情報を取得できないときも 200 を返す | [TaskDetailView](../Models/TaskDetailView.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |
| 404 | 存在しない、または閲覧を許可されていない（区別しない） | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="listTasks"></a>
## `GET /bff/tasks`

タスクの一覧取得

タスクを新しい順（ID の大きい順）に返す。一般利用者には自分が登録したタスクだけを、社員にはすべてのタスクを返す。

### リクエスト
パラメータは無い。


### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 一覧を取得できた。該当するタスクが無いときは、空の配列を返す | [List](../Models/TaskSummaryView.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |
| 403 | 認可 API が拒否した（task-viewer も task-admin も持たない社員など） | [ProblemDetail](../Models/ProblemDetail.md) |

