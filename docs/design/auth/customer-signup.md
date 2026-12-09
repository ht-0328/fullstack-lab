# アカウントの登録（`POST /auth/v1/customers`）

この文書は、認証 API のエンドポイント `POST /auth/v1/customers`（アカウントの登録）の処理内容と、その中で行う Admin API の呼び出しを説明する。

- IF: [`POST /auth/v1/customers`](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/Apis/CustomersApi/#post-authv1customers)
- 処理の流れの図: [全体像の「アカウントの登録」](README.md#アカウントの登録)
- 認証 API 全体の設計: [認証 API の全体像](README.md)

## 処理内容

- 入力の検証: 入力の制約（必須かどうか、文字数、メールアドレスの形式）は、仕様にある。検証するのは、仕様から生成したコードである
- 入力が制約に違反しているリクエストには、Keycloak を呼ばずに 400 を返す
- 入力が制約を満たしていれば、Keycloak のユーザーを作成し、realm ロール `customer`（[realm `customer` の定義](keycloak-realm-customer.md)）を付与する
- レスポンスの `id` には、Keycloak が振った Keycloak のユーザーの ID を返す

## Admin API の呼び出し

呼び出しの順序は、全体像の図にある。次の表は、図に無い値と条件である。

| 呼び出し | 値と条件 |
|---|---|
| `POST /admin/realms/{realm}/users` | ユーザー名とメールアドレスの両方に、`email` を設定する。有効、メールアドレスは確認済み、パスワードは一時的でないものとして作成する。Keycloak が振った ID は、レスポンスの `Location` ヘッダーの末尾から取得する |
| `GET /admin/realms/{realm}/roles/customer` | realm ロール `customer` の定義（ID と名前）を取得する |
| `POST /admin/realms/{realm}/users/{id}/role-mappings/realm` | 取得した realm ロール `customer` の定義（ID と名前）を送る |
| `DELETE /admin/realms/{realm}/users/{id}` | ロールの定義の取得か付与で、Keycloak がエラーのレスポンスを返した、接続できない、レスポンスがタイムアウトした、のどれかの場合に呼ぶ。削除にも失敗したら、ログに記録するだけにする |

- Keycloak のユーザーの作成と、ロールの付与は、別の呼び出しである。そのため、ロールを付与できなかったら、作成した Keycloak のユーザーを削除する。ロールの無い Keycloak のユーザーを残さないためである
- メールアドレスを確認済みとして作成するのは、認証 API が確認メールを送らないためである
- 付与するロールの名前は、`auth/src/main/resources/application.yml` の `auth.keycloak.customer-role` で決める
- Admin API を呼ぶためのトークンは、[Admin API 用のトークン](keycloak-admin-token.md) にある
- 接続先とタイムアウトは、[Keycloak への接続の設定](keycloak-connection.md) にある
- Keycloak の失敗で返すエラーは、[エラーレスポンス](error-responses.md) にある

## ログ

- 登録を、Keycloak のユーザーの ID とリクエストの ID でログに記録する
- ログに出さない値は、[エラーレスポンスの「ログ」](error-responses.md#ログ) にある

## テスト

- 単体テスト: Admin API の呼び出しの順序と、`POST /admin/realms/{realm}/users` に送る内容（ユーザー名、メールアドレス、姓、名、確認済み、一時的でないパスワード）を確かめる
- 単体テスト: 取得したロールの定義（ID と名前）を、ロールの付与の呼び出しに送ることを確かめる
- 単体テスト: `POST /admin/realms/{realm}/users` に Keycloak が 409 を返すと、メールアドレスが登録済みのエラーになることを確かめる
- 単体テスト: ロールの定義の取得に Keycloak が 500 を返すと、作成した Keycloak のユーザーを削除することを確かめる
- API テスト: 登録できることと、同じメールアドレスの 2 回目の登録が 409 になることを確かめる
- API テスト: 入力が制約に違反していると 400 になることを確かめる。確かめる入力は、短いパスワード、形式の違うメールアドレス、空の姓、必須項目の不足である
- API テスト: 登録した Keycloak のユーザーで Keycloak からトークンを取得し、トークンの `sub`（利用者の ID）が登録の `id` と同じで、ロール `customer` が入っていることを確かめる
