# Capabilities

画面の出し分け用。操作の可否は、各エンドポイントが認可 API に問い合わせて判定する

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `canCreateTask` | Boolean | 必須 |  | タスクの登録（POST /bff/tasks）を許可されていれば true |
| `canChangePassword` | Boolean | 必須 |  | パスワードの変更（PUT /bff/me/password）を許可されていれば true |

[一覧に戻る](../README.md)
