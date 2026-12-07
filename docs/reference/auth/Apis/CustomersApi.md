# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`PUT /auth/v1/customers/{id}/password`](#changeCustomerPassword) | パスワードの変更 |
| [`GET /auth/v1/customers/{id}`](#getCustomer) | アカウントの参照 |
| [`POST /auth/v1/customers`](#registerCustomer) | アカウントの登録 |


<a name="changeCustomerPassword"></a>
## `PUT /auth/v1/customers/{id}/password`

パスワードの変更

ID で指定したアカウントの現在のパスワードを Keycloak で確認し、正しいときだけ新しいパスワードに変更する。新しいパスワードが現在のパスワードと同じかどうかは確認しない。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | String | 必須 | Keycloak のユーザー ID（JWT の sub） |
| `ChangePasswordRequest` | 本文 | [ChangePasswordRequest](../Models/ChangePasswordRequest.md) | 必須 | 現在のパスワードと新しいパスワード |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 204 | パスワードを変更できた | なし |
| 400 | リクエストの本文が ChangePasswordRequest の制約を満たさない。または、Keycloak が入力を拒否して 400 を返した | [ProblemDetail](../Models/ProblemDetail.md) |
| 403 | 現在のパスワードが違う | [ProblemDetail](../Models/ProblemDetail.md) |
| 404 | 指定した ID の Keycloak のユーザーが無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="getCustomer"></a>
## `GET /auth/v1/customers/{id}`

アカウントの参照

ID で指定したアカウントを 1 件返す。Keycloak のユーザーにメールアドレスが無いときはユーザー名を email として返し、姓か名が無いときは空の文字列を返す。Keycloak のユーザーが realm ロール customer を持つかどうかは確認しない。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `id` | パス | String | 必須 | Keycloak のユーザー ID（JWT の sub） |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 指定した ID の Keycloak のユーザーがある | [CustomerAccount](../Models/CustomerAccount.md) |
| 404 | 指定した ID の Keycloak のユーザーが無い | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="registerCustomer"></a>
## `POST /auth/v1/customers`

アカウントの登録

一般利用者のアカウントを 1 件登録し、登録したアカウントを返す。アカウントは Keycloak のユーザーとして作成し、一般利用者を示す realm ロール customer を付与する。確認メールは送信せず、メールアドレスは確認済みとして登録する。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `RegisterCustomerRequest` | 本文 | [RegisterCustomerRequest](../Models/RegisterCustomerRequest.md) | 必須 | 登録するアカウントの内容 |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 201 | アカウントを登録できた。id は Keycloak のユーザー ID（ログイン後の JWT の sub と同じ） | [CustomerAccount](../Models/CustomerAccount.md) |
| 400 | リクエストの本文が RegisterCustomerRequest の制約を満たさない。または、Keycloak が入力を拒否して 400 を返した | [ProblemDetail](../Models/ProblemDetail.md) |
| 409 | メールアドレスが登録済み | [ProblemDetail](../Models/ProblemDetail.md) |
| 503 | Keycloak に到達できない | [ProblemDetail](../Models/ProblemDetail.md) |

