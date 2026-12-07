# DueDateInfo

タスクの期限日の補足情報。外部サービス（カレンダー API）から取得した内容を返す。

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `date` | date | 必須 |  | 対象の日付（タスクの期限日） |
| `businessDay` | Boolean | 必須 |  | 営業日かどうか。営業日なら true、営業日でなければ false |
| `holidayName` | String | 任意 |  | 祝日の名前。祝日でなければ null |

[一覧に戻る](../README.md)
