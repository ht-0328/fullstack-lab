# fullstack-lab Authorization API

認可 API（PDP: Policy Decision Point）。「この主体は、この操作を、この対象に対してしてよいか」を判定する。 判定ルールは認可 API 側の設定で管理する。fullstack-lab では、BFF が呼ぶ。 

- バージョン: 1.0.1
- 仕様: `authz/openapi/authz.yaml`
- 接続先: `http://authz:8080`
- この文書は、仕様から `./scripts/generate.sh` で生成したものである。手では直さない

## エンドポイント

| エンドポイント | 機能 |
|---|---|
| [`POST /authz/v1/decisions`](Apis/DecisionsApi.md#decide) | 認可の判定 |


## モデル

リクエストとレスポンスの本文の定義。

- [DecisionRequest](Models/DecisionRequest.md): 認可の判定のリクエスト。主体、操作、対象を渡す
- [DecisionResponse](Models/DecisionResponse.md): 認可の判定のレスポンス。許可するかどうかと、その理由を返す
- [Resource](Models/Resource.md): 操作対象。ownerId が null のときは「特定の所有者に限らない（全件）」を意味する
- [Subject](Models/Subject.md): 認可を判定される主体（操作をしようとしている利用者）。fullstack-lab では、BFF が検証済みの JWT から組み立てる
- [UserType](Models/UserType.md): 利用者の種別。CUSTOMER = 一般利用者（マイページ）、STAFF = 社員

