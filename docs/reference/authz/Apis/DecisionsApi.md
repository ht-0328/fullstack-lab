# エンドポイント

[一覧に戻る](../README.md)

| エンドポイント | 機能 |
|---|---|
| [`POST /authz/v1/decisions`](#decide) | 認可の判定 |


<a name="decide"></a>
## `POST /authz/v1/decisions`

認可の判定

主体、操作、対象を受け取り、その操作を許可するかどうかと理由を返す。 社員はロールで、一般利用者は対象の所有者かどうかで判定する。 呼び出し元の認証は行わず、渡された主体をそのまま使う。 

### リクエスト

| 名前 | 場所 | 型 | 必須 | 説明 |
|---|---|---|---|---|
| `DecisionRequest` | 本文 | [DecisionRequest](../Models/DecisionRequest.md) | 必須 | 判定に使う主体、操作、対象 |

### レスポンス

| ステータスコード | 条件 | 本文 |
|---|---|---|
| 200 | 判定できた。拒否のときも 200 を返し、allowed を false にする | [DecisionResponse](../Models/DecisionResponse.md) |

