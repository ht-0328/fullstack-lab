# Resource

操作対象。ownerId が null のときは「特定の所有者に限らない（全件）」を意味する

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `type` | String | 必須 |  | 対象の種類（task、account など）。判定には使わない |
| `ownerId` | String | 任意 |  | 対象の所有者の ID。一般利用者の判定で subject.id と比較し、社員の判定には使わない |

[一覧に戻る](../README.md)
