# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`PUT /bff/me/password`](#changePassword) | パスワードの変更 |
| [`GET /bff/me`](#getMe) | 利用者情報の取得 |


<a name="changePassword"></a>
## `PUT /bff/me/password`

パスワードの変更

ログイン中の利用者のパスワードを変更する。対象は JWT から特定した利用者で、他人のアカウントは指定できない。fullstack-lab では、一般利用者だけに許可する（社員のアカウントは、社員用の IdP の側で管理するため）。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `ChangePasswordInput` | 本文 | [ChangePasswordInput](../Models/ChangePasswordInput.md) | 必須 | 現在のパスワードと新しいパスワード |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 204 | パスワードを変更できた | なし |
| 400 | リクエストの本文が ChangePasswordInput の制約を満たさない。または、認証 API が入力を拒否した | [ProblemDetail](../Models/ProblemDetail.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |
| 403 | 認可 API が拒否した（社員など）、または現在のパスワードが違う | [ProblemDetail](../Models/ProblemDetail.md) |

<a name="getMe"></a>
## `GET /bff/me`

利用者情報の取得

ログイン中の利用者の情報と、画面の出し分けに使う値（capabilities）を返す。

### リクエスト
パラメータは無い。


### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | ログイン中の利用者の情報を取得できた | [MeView](../Models/MeView.md) |
| 401 | ヘッダー x-amzn-oidc-accesstoken に JWT が無い。または、JWT が検証に通らない | [ProblemDetail](../Models/ProblemDetail.md) |

