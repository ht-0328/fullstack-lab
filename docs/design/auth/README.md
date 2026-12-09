# 認証 API の全体像

この文書は、`auth` リポジトリが作る認証 API の設計の全体像を説明する。認証 API は、一般利用者のアカウントを、Keycloak の Admin API を呼んで管理する。

- 機能: 一般利用者のアカウントの登録、参照、パスワードの変更。ログイン（トークンの発行）は担当せず、社員のアカウントも扱わない（[仮定 12](../../architecture/README.md#仮定)）
- 呼び出し元: このアプリでは BFF（[呼び出し元とリクエストヘッダー](callers-and-headers.md)）
- 認証と認可: 認証 API 自身は、呼び出し元の認証も認可も行わない。このアプリでは、誰が誰のアカウントを操作してよいかを、BFF が決める
- データ: 認証 API 自身は保持しない。アカウントは、Keycloak のユーザーとして Keycloak が保持する
- Keycloak の realm: `customer`。定義は `auth` リポジトリに置く（[仮定 14](../../architecture/README.md#仮定)）。内容は [Keycloak の realm `customer` の定義](keycloak-realm-customer.md) にある
- エラー: Keycloak の失敗を、Problem Details のエラーに変換して返す（[エラーレスポンス](error-responses.md)）
- IF（エンドポイント、リクエスト、レスポンス、ステータスコードと条件）: [認証 API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/) にある。契約（仕様）の [auth.yaml](../../../auth/openapi/auth.yaml) から生成した文書で、このフォルダの文書には書き写さない
- 単体テスト: `auth/src/test/` の `CustomerAccountServiceTest`。Keycloak のレスポンスを `MockRestServiceServer` で再現する
- API テスト（Karate）: `auth/karate/features/customers.feature`。`auth/compose.test.yaml` で認証 API と Keycloak を起動して実行する。Keycloak は、realm `customer` の定義を取り込む

## 文書の一覧

| 文書 | 内容 |
|---|---|
| [呼び出し元とリクエストヘッダー](callers-and-headers.md) | 認証 API を呼ぶのは誰か。呼び出し元がヘッダーに渡す値 |
| [アカウントの登録](customer-signup.md) | `POST /auth/v1/customers` の処理内容と、Admin API の呼び出し |
| [アカウントの参照](customer-get.md) | `GET /auth/v1/customers/{id}` の処理内容 |
| [パスワードの変更](password-change.md) | `PUT /auth/v1/customers/{id}/password` の処理内容と、現在のパスワードの確認 |
| [稼働の確認](health.md) | `GET /actuator/health` の処理内容と、起動時の動作 |
| [エラーレスポンス](error-responses.md) | エラーレスポンスの形式、共通のエラー、`detail` の文言、ログ |
| [Admin API 用のトークン](keycloak-admin-token.md) | Admin API を呼ぶためのトークンの取得と再利用 |
| [Keycloak への接続の設定](keycloak-connection.md) | Keycloak への接続先、タイムアウト、環境変数 |
| [Keycloak の realm `customer` の定義](keycloak-realm-customer.md) | realm `customer` の設定、クライアント、ロール |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。BFF、JWT、IdP、入口、契約、利用者などは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| Keycloak | 一般利用者の IdP として動かす製品 |
| Keycloak のユーザー | Keycloak に登録されたアカウント。アプリを使う人は「利用者」と書き分ける |
| realm | Keycloak の中で、Keycloak のユーザーとクライアントをまとめる区画 |
| realm ロール | realm に定義するロール。一般利用者を示す `customer` を使う |
| `realm-management` | realm の管理権限のロールをまとめた、Keycloak の組み込みのクライアント |
| Admin API | Keycloak の Admin REST API。Keycloak のユーザーの作成や更新を行う管理用の API |
| トークンエンドポイント | Keycloak がトークンを発行する URL（`/realms/{realm}/protocol/openid-connect/token`） |
| クライアント | Keycloak にトークンを求めるアプリの登録 |
| クライアントシークレット | クライアントが Keycloak に自分を示すための秘密の値 |
| サービスアカウント | Keycloak のユーザーのログインを介さず、クライアント自身の権限でトークンを取得する仕組み |
| Direct Access Grants | ユーザー名とパスワードを直接送ってトークンを取得するフロー |
| 認可コードフロー | ブラウザを Keycloak のログイン画面に送り、戻ってきたコードをトークンに換えるフロー |
| PKCE | コードを横取りされても使えなくする仕組み |
| Problem Details | RFC 9457 が決める、エラーの種類、ステータスコード、説明の `detail` などを JSON で返す標準の形式（`application/problem+json`） |
| Karate | API を HTTP で呼んで確かめるテスト |
| `MockRestServiceServer` | HTTP のレスポンスを差し替える、Spring のテスト用の部品 |

## 処理の流れ

- このアプリでは、BFF だけが認証 API を呼び、認証 API だけが Admin API を呼ぶ
- 図には、誰が誰をどの順に呼ぶか、パス、ステータスコード、主な分岐を描く。値と理由は、個別の文書にある

### アカウントの登録

`POST /auth/v1/customers` の流れ。呼び出しごとの値と条件は、[アカウントの登録](customer-signup.md) にある。

```mermaid
sequenceDiagram
  participant B as BFF
  participant A as 認証 API
  participant K as Keycloak
  B->>A: POST /auth/v1/customers
  A->>K: POST /admin/realms/{realm}/users
  alt メールアドレスが登録済み
    K-->>A: 409
    A-->>B: 409
  else Keycloak のユーザーを作成できた
    K-->>A: Keycloak が振った ID
    A->>K: GET /admin/realms/{realm}/roles/customer
    A->>K: POST /admin/realms/{realm}/users/{id}/role-mappings/realm
    alt ロールを付与できた
      A-->>B: 201 と登録したアカウント
    else ロールの定義の取得か、ロールの付与の呼び出しが失敗した
      A->>K: DELETE /admin/realms/{realm}/users/{id}
      A-->>B: 元の失敗のエラー
    end
  end
```

### アカウントの参照

`GET /auth/v1/customers/{id}` の流れ。返す項目は、[アカウントの参照](customer-get.md) にある。

```mermaid
sequenceDiagram
  participant B as BFF
  participant A as 認証 API
  participant K as Keycloak
  B->>A: GET /auth/v1/customers/{id}
  A->>K: GET /admin/realms/{realm}/users/{id}
  alt Keycloak のユーザーがある
    K-->>A: Keycloak のユーザー
    A-->>B: 200 とアカウント
  else Keycloak のユーザーが無い
    K-->>A: 404
    A-->>B: 404
  end
```

### パスワードの変更

`PUT /auth/v1/customers/{id}/password` の流れ。呼び出しごとの値と条件、現在のパスワードの確認は、[パスワードの変更](password-change.md) にある。

```mermaid
sequenceDiagram
  participant B as BFF
  participant A as 認証 API
  participant K as Keycloak
  B->>A: PUT /auth/v1/customers/{id}/password
  A->>K: GET /admin/realms/{realm}/users/{id}
  alt Keycloak のユーザーが無い
    K-->>A: 404
    A-->>B: 404
  else Keycloak のユーザーがある
    K-->>A: ユーザー名
    A->>K: トークンエンドポイントに、ユーザー名と現在のパスワードでトークンを求める
    alt 現在のパスワードが違う
      K-->>A: 400 か 401
      A-->>B: 403
    else 現在のパスワードが正しい
      K-->>A: 2xx
      A->>K: PUT /admin/realms/{realm}/users/{id}/reset-password
      A-->>B: 204
    end
  end
```

## 関連

- 構成全体と用語: [architecture](../../architecture/README.md)
- 呼び出し元: [BFF と画面の全体像](../web/README.md)
- 契約: [auth.yaml](../../../auth/openapi/auth.yaml)
- `auth` リポジトリの起動とテストの手順: [auth の README](../../../auth/README.md)
