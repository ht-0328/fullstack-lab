# 判定の理由（`reason`）の文字列

この文書は、認可 API が、判定の理由（`reason`）として返す文字列を説明する。

- 理由の出力先: レスポンスとログ。両方に同じ文字列を出す（[認可の判定の「判定のログ」](decision-endpoint.md#判定のログ)）
- 結果を決める順序: [判定の順序](decision-order.md)
- 認可 API 全体の設計: [認可 API の全体像](README.md)

## 文字列の一覧

- `{操作}` には、`action` の値が入る
- `{ロール}` には、`subject.roles` の値が入る。角括弧で囲み、カンマと空白で区切った形式である（例: `[task-viewer]`。空なら `[]`）
- 表の行は、判定の順序に並べている

| 利用者の種別 | 条件 | 結果 | `reason` |
|---|---|---|---|
| 社員 | ロールに許可した操作の中に、操作がある | 許可 | `staff role grants {操作}` |
| 社員 | ロールに許可した操作の中に、操作が無い | 拒否 | `no staff role grants {操作} (roles={ロール})` |
| 一般利用者 | 操作が、設定 `authz.customer-actions`（一般利用者に許可する操作の一覧）に無い | 拒否 | `customers cannot {操作}` |
| 一般利用者 | 操作が `task:create` である | 許可 | `customers can create their own tasks` |
| 一般利用者 | 対象の所有者が本人である | 許可 | `customer owns the resource` |
| 一般利用者 | 対象の所有者が本人でない、または空である | 拒否 | `customer can only {操作} own resources` |
