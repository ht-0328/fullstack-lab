# Task

タスク。登録、一覧取得、詳細取得、完了のレスポンスで返す。

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `id` | Long | 必須 |  | タスクの ID。登録時に自動で採番する |
| `title` | String | 必須 |  | タスクのタイトル |
| `description` | String | 任意 |  | タスクの説明。説明が無ければ null |
| `dueDate` | date | 任意 |  | タスクの期限日。期限日が無ければ null |
| `createdBy` | String | 必須 |  | 登録者の ID。登録時のヘッダー X-User-Id の値 |
| `createdByName` | String | 必須 |  | 登録者の名前。登録時のヘッダー X-User-Name の値 |
| `createdAt` | Date | 必須 |  | 登録日時。登録時の時刻を自動で設定する |
| `completedAt` | Date | 任意 |  | 完了日時。null なら未完了 |

[一覧に戻る](../README.md)
