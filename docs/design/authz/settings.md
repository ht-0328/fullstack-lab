# 認可 API の設定

この文書は、認可 API の設定ファイル `authz/src/main/resources/application.yml` のキーを説明する。

- 設定の値を使う判定: [判定の順序](decision-order.md)
- 操作やロールを追加する手順: [操作とロールの追加](adding-actions-and-roles.md)
- 認可 API 全体の設計: [認可 API の全体像](README.md)

## 判定に使う設定

- 判定に使う操作の一覧は、コードではなく、`application.yml` の `authz` の下に置く（[仮定 5](../../architecture/README.md#仮定)）

次の抜粋は、判定に使う設定である。

```yaml
authz:
  staff-role-permissions:
    task-viewer: [ "task:list", "task:read" ]
    task-admin: [ "task:list", "task:read", "task:create", "task:complete" ]
  customer-actions: [ "task:list", "task:read", "task:create", "task:complete", "account:change-password" ]
```

## キー

| キー | 説明 |
|---|---|
| `authz.staff-role-permissions` | 社員のロールの名前と、そのロールに許可する操作の一覧。ロールの名前は、このアプリで BFF が JWT から取得して `subject.roles` に入れる値と同じにする |
| `authz.customer-actions` | 一般利用者に許可する操作の一覧。`task:create` 以外は、自分が所有者の対象に限って許可する |
| `server.port` | 認可 API が待ち受けるポート。8080 |
| `spring.mvc.problemdetails.enabled` | 入力のエラーを Problem Details で返すかどうか。有効にしている |
| `management.endpoints.web.exposure.include`、`management.endpoint.health.probes.enabled` | Actuator のうち、公開するエンドポイント。`health` だけを公開する。`health` の下の `readiness`（リクエストを受け付けられるか）と `liveness`（アプリが動いているか）も有効にしている |
| `logging.pattern.level` | ログの各行に `requestId` を出す書式 |

- 環境変数で渡す設定は無い。認可 API は、接続先も秘密情報も持たないためである
