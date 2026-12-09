# 認可の判定（`POST /authz/v1/decisions`）

この文書は、認可 API のエンドポイント `POST /authz/v1/decisions`（認可の判定）の処理内容と、呼び出し元、リクエストヘッダー、判定のログ、エラーレスポンスを説明する。

- IF: [`POST /authz/v1/decisions`](https://ht-0328.github.io/fullstack-lab-docs/reference/authz/Apis/DecisionsApi/#post-authzv1decisions)
- 処理の流れの図: [全体像の「認可の判定」](README.md#認可の判定)
- 認可 API 全体の設計: [認可 API の全体像](README.md)

## 処理内容

- リクエストの本文（主体、操作、対象。[仮定 4](../../architecture/README.md#仮定)）は、契約から生成した型で読み取る
- 許可か拒否かは、[判定の順序](decision-order.md) で決める
- 認可 API は、判定の結果を返すだけで、タスクやアカウントを読み書きしない。DB を持たず、他のサービスも呼ばない
- 対象の所有者が誰かは、認可 API では調べない。このアプリでは、BFF が調べて、リクエストの `resource.ownerId` に入れる

## 呼び出し元

- 認可 API 自身は、呼び出し元の認証を行わない。渡された主体を、そのまま信じる
- このアプリでは、BFF だけが認可 API を呼ぶ。BFF は、JWT を検証し、その内容から主体を組み立てて渡す
- 入口の Nginx の設定 `nginx/snippets/app-locations.conf` には、`/authz/` の転送先が無い。そのため、ブラウザからのリクエストは、認可 API に届かない

## リクエストヘッダー

- `X-Request-Id`: このアプリでは、BFF が、入口が付けたリクエストの ID を渡す。認可 API は、ログの各行に `requestId` として出す。BFF のログと同じ ID で追える
- `X-Request-Id` が無いリクエストでは、`requestId` に `-` を出す
- `X-Request-Id` は、契約には定義していない。そのため、IF の文書には出ない
- 利用者の ID やロールは、ヘッダーではなく、リクエストの本文の `subject` で渡す

## 判定のログ

- 判定のたびに、誰のどの操作を許可または拒否したかを、INFO のログに 1 行出す
- ログに出す項目は、次のとおりである
  - 主体の ID（`subject.id`）と利用者の種別（`subject.userType`）
  - 操作（`action`）と対象の所有者（`resource.ownerId`）
  - 結果（`allowed`）と理由（`reason`）
- 理由は、ログとレスポンスの両方に、同じ文字列を出す。文字列は、[判定の理由（`reason`）の文字列](reason-strings.md) にある
- 理由は、開発者が判定を追うために使う。このアプリでは、BFF は理由を利用者の画面に出さない

## エラーレスポンス

- 拒否は、判定できた結果の 1 つなので、エラーにしない。エラーのステータスコードは、判定そのものができないときだけ返す
- エラーは、Problem Details（`application/problem+json`）で返す
- 400 は、リクエストが契約に合わないときに返す。必須の項目（`subject`、`action`、`resource` など）が無いリクエストと、`subject.userType` が `CUSTOMER` と `STAFF` のどちらでもないリクエストである
- 400 のレスポンスは、契約には定義していない。そのため、IF の文書には出ない
- 認可 API がレスポンスを返さない、またはエラーを返したときに、操作を止めるかどうかは、認可 API では決められない
- このアプリでは、BFF が、判定を得られなかった操作を許可せずに、エラーで返す。BFF の動作は、[認可 API への問い合わせ（BFF）](../web/authz-decision-call.md) にある

## テスト

- API テスト: 契約に合わないリクエストが 400 になることを確かめる。`subject.userType` が契約に無い値のリクエストと、`subject` が無いリクエストで確かめる
- 許可と拒否の組み合わせのテストは、[判定の順序](decision-order.md#テスト) と [操作ごとの可否](action-permissions.md#テスト) にある
