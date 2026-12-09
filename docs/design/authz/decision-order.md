# 判定の順序

この文書は、認可 API が、許可か拒否かを決める順序を説明する。認可 API 全体の設計は、[認可 API の全体像](README.md) にある。

## 利用者の種別ごとの判定の方法

- 判定には、リクエストの `subject`、`action`、`resource` を使う（[仮定 4](../../architecture/README.md#仮定)）。項目の定義は、IF の文書の [DecisionRequest](https://ht-0328.github.io/fullstack-lab-docs/reference/authz/Models/DecisionRequest/) にある
- 利用者の種別（`subject.userType`）で、判定の方法を分ける（[仮定 5、6](../../architecture/README.md#仮定)）
  - 社員: ロールで判定する
  - 一般利用者: 対象の所有者かどうかで判定する

## 順序

- 図の条件を上から順に確かめ、結果が決まったところで判定を終える。許可の条件に当たらない操作は、拒否する
- 設定 `authz.staff-role-permissions` と `authz.customer-actions` の内容は、[認可 API の設定](settings.md) にある。この文書では、`authz.` を省いて書く

次の図は、判定の順序を示す。ひし形は、認可 API が確かめる条件である。

```mermaid
flowchart TD
  start["subject.userType を見る"] -->|"STAFF（社員）"| staff{"subject.roles のロールに許可した操作の中に action があるか"}
  staff -->|"ある"| allow["許可"]
  staff -->|"無い"| deny["拒否"]
  start -->|"CUSTOMER（一般利用者）"| listed{"action が customer-actions にあるか"}
  listed -->|"無い"| deny
  listed -->|"ある"| create{"action が task:create か"}
  create -->|"task:create"| allow
  create -->|"それ以外"| owner{"resource.ownerId が subject.id と同じか"}
  owner -->|"同じ"| allow
  owner -->|"違う、または空"| deny
```

- 社員が複数のロールを持つとき、認可 API は、ロールごとに設定 `staff-role-permissions` から許可する操作を集める。`action` がその中に 1 つでもあれば、許可する
- 設定に無いロールは、許可する操作が 0 件のロールとして扱う。そのため、ロールが空の社員と、設定に無いロールだけを持つ社員は、どの操作も拒否される
- `resource.ownerId` が空（全件を対象にする）のときは、`subject.id` と同じにならない。そのため、一般利用者の `task:create` 以外の操作は、拒否になる

## 判定に使わない項目

次の項目は、値を変更しても結果が変わらない。このアプリでは、BFF はこれらの項目も渡す。

- `resource.type`（`task`、`account` など）: 認可 API は、対象の種類を、`action` の名前（`task:read` の `task`）だけで区別する
- 社員のときの `resource.ownerId`: 社員は、ロールに操作があれば、所有者が誰の対象でも操作できる
- 一般利用者のときの `subject.roles`

## テスト

- 単体テスト（`PolicyTest`）: 次の 3 つを確かめる
  - 一般利用者が自分のタスクだけを操作でき、所有者が空の一覧と完了が拒否される
  - 社員の可否が、ロールで決まる
  - 設定に無い操作と、設定に無いロールが拒否される
- 単体テストは、設定ファイルを読まない。テストの中で組み立てた操作の一覧で、判定を確かめる。`authz/src/main/resources/application.yml` の値での判定は、API テストで確かめる（[操作ごとの可否の「テスト」](action-permissions.md#テスト)）
- API テスト: ロールが空の社員が拒否されることを確かめる
