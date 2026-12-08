# 操作とロールの追加

この文書は、認可 API に操作やロールを追加するときの変更箇所を説明する。

- 設定のキーの説明: [認可 API の設定](settings.md)
- 今の操作とロールごとの可否: [操作ごとの可否](action-permissions.md)
- 認可 API 全体の設計: [認可 API の全体像](README.md)

## 設定とコードの変更箇所

- 契約の [authz.yaml](../../../authz/openapi/authz.yaml) は変更しない。操作の名前は、契約では自由な文字列なので、契約を変更せずに操作を追加できる
- 設定のキーは、`authz/src/main/resources/application.yml` にある

| 追加の対象 | 変更箇所 |
|---|---|
| 社員に許可する操作 | `authz.staff-role-permissions` の該当するロールの一覧に、操作の名前を追加する |
| 一般利用者に許可する操作 | `authz.customer-actions` に、操作の名前を追加する。追加した操作は、自分が所有者の対象に限って許可される（[仮定 6](../../architecture/README.md#仮定)） |
| ロール | `authz.staff-role-permissions` に、ロールの名前と操作の一覧を追加する。社員にそのロールを付けるのは、IdP の側で行う（[仮定 5](../../architecture/README.md#仮定)） |
| 所有者を見ずに一般利用者へ許可する操作（該当するのは `task:create` だけ） | 設定だけでは足りない。`authz/src/main/kotlin/com/example/fullstacklab/authz/Policy.kt` の判定を変更する |

## テストと呼び出し側の変更箇所

- API テスト: どの場合も、`authz/karate/features/decisions.feature` に、追加した操作の許可と拒否の行を追加する
- 呼び出し側: このアプリでは BFF である。BFF の開発者が、追加した操作の名前で認可 API に問い合わせる処理を追加する
