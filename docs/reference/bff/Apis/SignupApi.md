# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`POST /bff/signup`](#signup) | 会員登録 |


<a name="signup"></a>
## `POST /bff/signup`

会員登録

一般利用者のアカウントを登録する。ログインなしで呼べる（JWT は不要）。登録してもログイン済みにはならず、登録後にログインが必要である。

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `SignupInput` | 本文 | [SignupInput](../Models/SignupInput.md) | 必須 | 登録するアカウントの内容 |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 201 | アカウントを登録できた。登録した利用者の ID とメールアドレスを返す | [SignupResult](../Models/SignupResult.md) |
| 400 | リクエストの本文が SignupInput の制約を満たさない。または、認証 API が入力を拒否した | [ProblemDetail](../Models/ProblemDetail.md) |
| 409 | メールアドレスが登録済み | [ProblemDetail](../Models/ProblemDetail.md) |

