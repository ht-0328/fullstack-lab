# RegisterCustomerRequest

アカウントを登録するリクエストの本文。

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `email` | String | 必須 | 254 文字以下 | メールアドレス。ログイン ID を兼ねる |
| `familyName` | String | 必須 | 1 文字以上 50 文字以下 | 姓 |
| `givenName` | String | 必須 | 1 文字以上 50 文字以下 | 名 |
| `password` | String | 必須 | 8 文字以上 128 文字以下 | ログインに使うパスワード |

[一覧に戻る](../README.md)
