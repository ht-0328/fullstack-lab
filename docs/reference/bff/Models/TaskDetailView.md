# TaskDetailView

タスクの詳細。タスクの項目に、期限日の補足情報と canComplete を加えたもので、詳細取得と完了のレスポンスで返す

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `id` | Long | 必須 |  | タスクの ID |
| `title` | String | 必須 |  | タスクのタイトル |
| `description` | String | 任意 |  | タスクの説明。説明が無ければ null |
| `dueDate` | date | 任意 |  | タスクの期限日。期限日が無ければ null |
| `createdByName` | String | 必須 |  | 登録者の名前 |
| `createdAt` | Date | 必須 |  | 登録日時 |
| `completedAt` | Date | 任意 |  | 完了日時。null なら未完了 |
| `canComplete` | Boolean | 必須 |  | 「完了にする」ボタンの出し分け用で、未完了のタスクの完了を許可されていれば true（完了済みなら false）。操作の可否は、タスクの完了のエンドポイントが認可 API に問い合わせて判定する |
| `dueDateInfoStatus` | [DueDateInfoStatus](DueDateInfoStatus.md) | 必須 |  | [DueDateInfoStatus](DueDateInfoStatus.md) を参照 |
| `dueDateInfo` | [DueDateInfo](DueDateInfo.md) | 任意 |  | 期限日の補足情報。dueDateInfoStatus が AVAILABLE のときだけ値が入り、それ以外は null |

[一覧に戻る](../README.md)
