# fullstack-lab BFF

画面専用の API で、ログイン中の利用者の情報の取得、タスクの一覧取得、登録、詳細取得、完了、会員登録、パスワードの変更を提供する。会員登録を除くエンドポイントは、ヘッダー x-amzn-oidc-accesstoken の JWT を必要とし、BFF が検証する。fullstack-lab では、ブラウザ（入口の Nginx または ALB 経由）と Nuxt のサーバー（SSR）が呼び、ログインとセッションは前段（ローカルは oauth2-proxy、AWS は ALB）が担う。この仕様から、BFF のコントローラーのインターフェースと DTO（Kotlin）、画面の型（TypeScript）を生成する。

- バージョン: 1.2.1
- 仕様: `web/openapi/bff.yaml`
- 接続先: `http://localhost`
- この文書は、仕様から `./scripts/generate.sh` で生成したものである。手では直さない

## エンドポイント

| エンドポイント | 機能 |
|---|---|
| [`PUT /bff/me/password`](Apis/MeApi.md#changePassword) | パスワードの変更 |
| [`GET /bff/me`](Apis/MeApi.md#getMe) | 利用者情報の取得 |
| [`POST /bff/signup`](Apis/SignupApi.md#signup) | 会員登録 |
| [`POST /bff/tasks/{id}/complete`](Apis/TasksApi.md#completeTask) | タスクの完了 |
| [`POST /bff/tasks`](Apis/TasksApi.md#createTask) | タスクの登録 |
| [`GET /bff/tasks/{id}`](Apis/TasksApi.md#getTaskDetail) | タスクの詳細取得 |
| [`GET /bff/tasks`](Apis/TasksApi.md#listTasks) | タスクの一覧取得 |


## モデル

リクエストとレスポンスの本文の定義。

- [Capabilities](Models/Capabilities.md): 画面の出し分け用。操作の可否は、各エンドポイントが認可 API に問い合わせて判定する
- [ChangePasswordInput](Models/ChangePasswordInput.md): パスワードを変更するリクエストの本文
- [CreateTaskInput](Models/CreateTaskInput.md): タスクを登録するリクエストの本文
- [DueDateInfo](Models/DueDateInfo.md): タスクの期限日の補足情報（営業日かどうかと祝日の名前）。外部サービス（カレンダー API）から取得した内容を返す
- [DueDateInfoStatus](Models/DueDateInfoStatus.md): 期限日の補足情報の取得結果。AVAILABLE = 取得できた、NO_DUE_DATE = 期限日なし、UNAVAILABLE = 外部サービス障害で取得できなかった（縮退）
- [MeView](Models/MeView.md): ログイン中の利用者の情報。利用者情報の取得のレスポンスで返す
- [ProblemDetail](Models/ProblemDetail.md): エラーの内容。RFC 9457 の Problem Details 形式（application/problem+json）で返す
- [SignupInput](Models/SignupInput.md): 会員登録のリクエストの本文
- [SignupResult](Models/SignupResult.md): 登録したアカウント。会員登録のレスポンスで返す
- [TaskDetailView](Models/TaskDetailView.md): タスクの詳細。タスクの項目に、期限日の補足情報と canComplete を加えたもので、詳細取得と完了のレスポンスで返す
- [TaskSummaryView](Models/TaskSummaryView.md): 一覧用。画面に不要な項目（説明文など）は含めない
- [UserType](Models/UserType.md): 利用者の種別。CUSTOMER = 一般利用者、STAFF = 社員

