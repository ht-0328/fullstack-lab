# CustomerAccount

一般利用者のアカウント。アカウントの登録と参照のレスポンスで返す。

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `id` | String | 必須 |  | Keycloak のユーザー ID（JWT の sub） |
| `email` | String | 必須 |  | メールアドレス |
| `familyName` | String | 必須 |  | 姓 |
| `givenName` | String | 必須 |  | 名 |

[一覧に戻る](../README.md)
