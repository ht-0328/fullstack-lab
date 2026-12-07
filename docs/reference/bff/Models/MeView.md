# MeView

ログイン中の利用者の情報。利用者情報の取得のレスポンスで返す

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `userId` | String | 必須 |  | 利用者の ID。JWT の sub の値 |
| `name` | String | 必須 |  | 利用者の表示名。JWT のクレーム（既定は preferred_username）の値で、クレームが無ければ sub の値 |
| `userType` | [UserType](UserType.md) | 必須 |  | [UserType](UserType.md) を参照 |
| `roles` | List | 必須 |  | 利用者のロールの一覧。JWT のロールのクレームの値で、クレームが無ければ空の配列 |
| `capabilities` | [Capabilities](Capabilities.md) | 必須 |  | [Capabilities](Capabilities.md) を参照 |

[一覧に戻る](../README.md)
