# DecisionResponse

認可の判定のレスポンス。許可するかどうかと、その理由を返す

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `allowed` | Boolean | 必須 |  | 許可するかどうか。true は許可、false は拒否 |
| `reason` | String | 必須 |  | 判定の理由を表す文字列で、開発者が判定を追うために使う。fullstack-lab では、BFF は利用者の画面に出さない |

[一覧に戻る](../README.md)
