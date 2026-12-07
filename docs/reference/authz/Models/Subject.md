# Subject

認可を判定される主体（操作をしようとしている利用者）。fullstack-lab では、BFF が検証済みの JWT から組み立てる

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `id` | String | 必須 |  | 利用者の ID。fullstack-lab では、BFF が JWT の sub を渡す |
| `userType` | [UserType](UserType.md) | 必須 |  | [UserType](UserType.md) を参照 |
| `roles` | List | 任意 |  | 社員のロール（社員に付ける権限の名前）の一覧で、社員の判定だけに使う。fullstack-lab では、ロールの名前は IdP のグループ名と同じ |

[一覧に戻る](../README.md)
