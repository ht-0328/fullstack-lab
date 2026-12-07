# TaskSummaryView

一覧用。画面に不要な項目（説明文など）は含めない

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `id` | Long | 必須 |  | タスクの ID |
| `title` | String | 必須 |  | タスクのタイトル |
| `dueDate` | date | 任意 |  | タスクの期限日。期限日が無ければ null |
| `createdByName` | String | 必須 |  | 登録者の名前 |
| `completedAt` | Date | 任意 |  | 完了日時。null なら未完了 |

[一覧に戻る](../README.md)
