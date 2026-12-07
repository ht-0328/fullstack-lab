# fullstack-lab 認証 API

一般利用者のアカウントの登録、参照、パスワードの変更を、Keycloak の Admin API を呼んで行う API。アカウントは Keycloak のユーザーとして Keycloak が保持し、この API はデータを保持しない。ログイン（トークンの発行）は行わず、呼び出し元の認証と認可も行わない。fullstack-lab では、BFF が呼び、Keycloak の realm は customer を使う。

- バージョン: 1.0.1
- 仕様: `auth/openapi/auth.yaml`
- 接続先: `http://auth:8080`
- この文書は、仕様から `./scripts/generate.sh` で生成したものである。手では直さない

## エンドポイント

| エンドポイント | 機能 |
|---|---|
| [`PUT /auth/v1/customers/{id}/password`](Apis/CustomersApi.md#changeCustomerPassword) | パスワードの変更 |
| [`GET /auth/v1/customers/{id}`](Apis/CustomersApi.md#getCustomer) | アカウントの参照 |
| [`POST /auth/v1/customers`](Apis/CustomersApi.md#registerCustomer) | アカウントの登録 |


## モデル

リクエストとレスポンスの本文の定義。

- [ChangePasswordRequest](Models/ChangePasswordRequest.md): パスワードを変更するリクエストの本文。
- [CustomerAccount](Models/CustomerAccount.md): 一般利用者のアカウント。アカウントの登録と参照のレスポンスで返す。
- [ProblemDetail](Models/ProblemDetail.md): エラーの内容。RFC 9457 の Problem Details 形式（application/problem+json）で返す。
- [RegisterCustomerRequest](Models/RegisterCustomerRequest.md): アカウントを登録するリクエストの本文。

