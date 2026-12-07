# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`POST /api/tasks/{id}/completion`](#completeTask) | タスクの完了 |
| [`POST /api/tasks`](#createTask) | タスクの登録 |
| [`GET /api/tasks/{id}`](#getTask) | タスクの詳細取得 |
| [`GET /api/tasks/{id}/due-date-info`](#getTaskDueDateInfo) | 期限日の補足情報の取得 |
| [`GET /api/tasks`](#listTasks) | タスクの一覧取得 |


<a name="completeTask"></a>
## `POST /api/tasks/{id}/completion`

タスクの完了

ID で指定したタスクを完了にし、完了日時（completedAt）に現在の時刻を設定する。冪等であり、既に完了しているタスクは変更せずに返す（完了日時は最初の値のまま）。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | Long | 必須 | 対象のタスクの ID |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 指定した ID のタスクがある（既に完了している場合を含む）。完了日時（completedAt）が設定されたタスクを返す | [Task](../Models/Task.md) |
| 404 | 指定した ID のタスクが無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="createTask"></a>
## `POST /api/tasks`

タスクの登録

タスクを 1 件登録し、登録したタスクを返す。ヘッダー X-User-Id と X-User-Name の値を、登録者の ID と名前として保存する。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `X-User-Id` | ヘッダー | String | 必須 | 利用者の ID（fullstack-lab では、BFF が JWT の sub を渡す）。登録者の ID（createdBy）として保存する |
| `X-User-Name` | ヘッダー | String | 必須 | 利用者の表示名。登録者の名前（createdByName）として保存する |
| `CreateTaskRequest` | 本文 | [CreateTaskRequest](../Models/CreateTaskRequest.md) | 必須 | 登録するタスクの内容 |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 201 | タスクを登録できた。登録したタスクを返す | [Task](../Models/Task.md) |
| 400 | リクエストの本文が CreateTaskRequest の制約を満たさない。または、ヘッダー X-User-Id か X-User-Name が無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="getTask"></a>
## `GET /api/tasks/{id}`

タスクの詳細取得

ID で指定したタスクを 1 件返す。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | Long | 必須 | 対象のタスクの ID |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 指定した ID のタスクがある | [Task](../Models/Task.md) |
| 404 | 指定した ID のタスクが無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="getTaskDueDateInfo"></a>
## `GET /api/tasks/{id}/due-date-info`

期限日の補足情報の取得

ID で指定したタスクの期限日について、営業日かどうかと祝日の名前を返す。外部サービス（カレンダー API）に問い合わせて取得し、取得できないときは再試行せずに 502 を返す。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | Long | 必須 | 対象のタスクの ID |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | タスクに期限日があり、外部サービス（カレンダー API）から補足情報を取得できた | [DueDateInfo](../Models/DueDateInfo.md) |
| 404 | 指定した ID のタスクが無い。または、タスクに期限日が無い | [ProblemDetail](../Models/ProblemDetail.md) |
| 502 | 外部サービス（カレンダー API）から補足情報を取得できない。外部サービスのエラー、タイムアウト、接続の失敗を区別せず、どれも 502 になる | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="listTasks"></a>
## `GET /api/tasks`

タスクの一覧取得

タスクを新しい順（ID の大きい順）に返す。ownerId を指定すると、登録者の ID が一致するタスクだけを返す。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `ownerId` | クエリ | String | 任意 | 絞り込みに使う登録者の ID。省略すると、すべてのタスクを返す |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 一覧を取得できた。該当するタスクが無いときは、空の配列を返す | [List](../Models/Task.md) |

