# タスクの完了（`POST /api/tasks/{id}/completion`）

この文書は、API のエンドポイント `POST /api/tasks/{id}/completion`（タスクの完了）の処理内容と、何回呼んでも結果が同じになる作りの理由を説明する。

- IF: [`POST /api/tasks/{id}/completion`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#post-apitasksidcompletion)
- 処理の流れの図: [全体像の「タスクの完了」](README.md#タスクの完了)
- API 全体の設計: [API の全体像](README.md)

## 処理内容

- 更新の対象は、[`tasks` テーブル](tasks-table.md) の「ID が一致し、完了日時（`completed_at`）が空の行」だけにする。その行の完了日時に、現在時刻を設定する
- 更新した行が無いときは、ID でタスクを再取得する。既に完了しているタスクと、無いタスクを区別するためである

## 冪等性

- 完了は、何回呼んでも結果が同じになる（冪等）。二重クリックや再送を、エラーにしないためである
- 同時に 2 回呼ばれても、完了日時が設定されるのは 1 回だけで、最初に設定した値のまま変わらない。更新の対象を、完了日時が空の行に限っているためである

## テスト

- API テスト: レスポンスと、完了を 2 回呼んでも完了日時が変わらないことを確かめる
