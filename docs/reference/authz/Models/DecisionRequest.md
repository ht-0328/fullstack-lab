# DecisionRequest

認可の判定のリクエスト。主体、操作、対象を渡す

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `subject` | [Subject](Subject.md) | 必須 |  | [Subject](Subject.md) を参照 |
| `action` | String | 必須 |  | 操作の名前（「対象:操作」の形式）。認可 API の設定に無い操作は拒否する |
| `resource` | [Resource](Resource.md) | 必須 |  | [Resource](Resource.md) を参照 |

[一覧に戻る](../README.md)
