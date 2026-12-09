# 認可 API の全体像

この文書は、`authz` リポジトリが作る認可 API の設計の全体像を説明する。認可 API は、主体、操作、対象を受け取り、その操作を許可するかどうかを判定する。

- 機能: 認可の判定。主体、操作、対象を受け取り、許可するかどうかと理由を返す（[仮定 4](../../architecture/README.md#仮定)）
- 呼び出し元: このアプリでは BFF。認可 API 自身は、呼び出し元の認証を行わない（[認可の判定](decision-endpoint.md)）
- 判定の方法: 社員はロールで、一般利用者は対象の所有者かどうかで判定する（[仮定 5、6](../../architecture/README.md#仮定)）。順序は [判定の順序](decision-order.md) に、許可する操作の一覧を置く設定ファイルは [認可 API の設定](settings.md) にある
- DB と他のサービス: 使わない。認可 API は、判定の結果を返すだけである
- 稼働の確認: Spring Boot Actuator の `health`。公開の範囲は、[認可 API の設定](settings.md) にある
- IF（エンドポイント、リクエスト、レスポンス、ステータスコードと条件）: [認可 API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/authz/) にある。契約（仕様）の [authz.yaml](../../../authz/openapi/authz.yaml) から生成した文書で、このフォルダの文書には書き写さない
- 単体テスト: `authz/src/test/` の `PolicyTest`
- API テスト（Karate）: `authz/karate/features/decisions.feature`。`authz/compose.test.yaml` で認可 API を起動して実行する

## 文書の一覧

| 文書 | 内容 |
|---|---|
| [認可の判定](decision-endpoint.md) | `POST /authz/v1/decisions` の処理内容、呼び出し元、リクエストヘッダー、判定のログ、エラーレスポンス |
| [判定の順序](decision-order.md) | 許可か拒否かを決める順序と、判定に使わない項目 |
| [操作ごとの可否](action-permissions.md) | 利用者の種別とロールごとの、操作の可否 |
| [判定の理由（`reason`）の文字列](reason-strings.md) | レスポンスとログの `reason` に入る文字列 |
| [認可 API の設定](settings.md) | 設定ファイル `application.yml` のキーと、その説明 |
| [操作とロールの追加](adding-actions-and-roles.md) | 操作やロールを追加するときの変更箇所 |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。BFF、JWT、IdP、入口、契約などは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| 主体 | 操作をしようとしている利用者。リクエストの `subject` |
| ロール | 社員に付ける権限の名前。このアプリでは、IdP のグループ名と同じにする |
| Spring Boot | Web アプリを作る Java 系のフレームワーク。認可 API はこれで作る |
| Actuator | アプリの状態を HTTP で返す Spring Boot の機能 |
| Problem Details | RFC 9457 が決める、エラーの内容を JSON で返す標準の形式（`application/problem+json`） |
| Karate | API を HTTP で呼んで確かめるテスト |

## 処理の流れ

図には、誰が誰をどの順に呼ぶか、パス、ステータスコード、主な分岐を描く。値と理由は、個別の文書にある。

### 認可の判定

`POST /authz/v1/decisions` の流れ。このアプリでは、BFF が、検証済みの JWT から主体を組み立て、操作と対象と合わせて認可 API に渡す。

```mermaid
sequenceDiagram
  participant B as BFF
  participant Z as 認可 API
  B->>Z: POST /authz/v1/decisions（subject、action、resource）
  alt リクエストが契約に合わない
    Z-->>B: 400
  else リクエストが契約に合う
    Z->>Z: 判定の順序で許可か拒否かを決める
    Z->>Z: 結果をログに出す
    Z-->>B: 200（allowed と reason）
  end
```

- 許可か拒否かを決める順序は、[判定の順序](decision-order.md) のフローチャートにある
- 拒否はエラーにせず、200 で返す。400 の条件と、判定のログの項目は、[認可の判定](decision-endpoint.md) にある

## 関連

- 構成全体と用語: [architecture](../../architecture/README.md)
- 呼び出し元: [BFF と画面の全体像](../web/README.md)
- 契約: [authz.yaml](../../../authz/openapi/authz.yaml)
