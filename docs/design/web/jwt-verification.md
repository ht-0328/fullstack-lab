# JWT の検証

この文書は、BFF が、受け取った JWT を検証する処理と、発行元ごとの設定を説明する。

- BFF は、Spring Security のリソースサーバーとして動く
- BFF は、ヘッダー `x-amzn-oidc-accesstoken`（[BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md)）の値を JWT として取り出し、リクエストごとに検証する
- 検証する対象を、入口が転送する IdP のアクセストークンにするのは、学習用の仮定である（[仮定 3](../../architecture/README.md#仮定)）
- 設定: `web/bff/src/main/resources/application.yml` の `app.auth`
- 実装: `web/bff/src/main/kotlin/com/example/fullstacklab/bff/auth/`
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 処理の流れ

BFF がリクエストを受けてから、JWT を検証して処理へ進むか、401 を返すかを決めるまでの分岐。

```mermaid
flowchart TD
  S["BFF がリクエストを受ける"] --> H{"ヘッダー x-amzn-oidc-accesstoken に JWT があるか"}
  H -->|"無い"| P{"未認証で呼べるパスか"}
  P -->|"はい"| OK2["JWT を検証せずに処理へ進む"]
  P -->|"いいえ"| NG["401 を返す"]
  H -->|"ある"| I{"iss が登録した発行元のどれかと一致するか"}
  I -->|"しない"| NG
  I -->|"する"| V{"その発行元の設定で、署名、aud、exp が合うか"}
  V -->|"合わない"| NG
  V -->|"合う"| OK["CurrentUser を作り、処理へ進む"]
```

## 検証項目

どれか 1 つでも合わなければ、BFF は 401 を返す。

| 検証項目 | 内容 |
|---|---|
| 発行元 `iss` | `app.auth.issuers` に登録した発行元の `issuer-uri` のどれかと一致する。BFF は `iss` の値で、その発行元用の検証の設定を選ぶ。登録の無い発行元は拒否する |
| 署名 | 選んだ発行元の `jwk-set-uri` から公開鍵を取得し、署名を検証する |
| 宛先 `aud` | 選んだ発行元の `audience` の値を含む。別のアプリ向けに発行されたトークンを拒否するためである |
| 有効期限 `exp` | 期限が切れていない |

## 発行元ごとの設定

- 発行元は、一般利用者用の `customer` と、社員用の `staff` の 2 つである
- `issuer-uri`、`jwk-set-uri`、`audience` の値は、環境変数で渡す

| 項目 | `customer` | `staff` |
|---|---|---|
| IdP | Keycloak の realm `customer` | Okta。ローカルでは、Okta と同じ形式のクレームを出す Keycloak の realm `staff` |
| 利用者の種別（`user-type`） | `CUSTOMER` | `STAFF` |
| ロールのクレーム（`roles-claim`） | `realm_access.roles` | `groups` |
| 名前のクレーム（`name-claim`） | 設定していない。既定値の `preferred_username` を使う | 設定していない。既定値の `preferred_username` を使う |
| 環境変数 | `CUSTOMER_ISSUER_URI`、`CUSTOMER_JWK_SET_URI`、`CUSTOMER_AUDIENCE` | `STAFF_ISSUER_URI`、`STAFF_JWK_SET_URI`、`STAFF_AUDIENCE` |

- `issuer-uri` と `jwk-set-uri` を分けているのは、ローカルでは 2 つのホストが違うためである
- `issuer-uri` は、ブラウザから見た IdP の URL である。`jwk-set-uri` は、BFF のコンテナから見た IdP の URL である
- `user-type`、`roles-claim`、`name-claim` の用途は、[CurrentUser](current-user.md) にある

## 未認証で呼べるパス

| パス | 用途 |
|---|---|
| `POST /bff/signup` | 会員登録（[会員登録（`POST /bff/signup`）](signup.md)）。入口も、一般利用者のホストでは認証なしで転送する（[仮定 13](../../architecture/README.md#仮定)） |
| `/actuator/health/**` | コンテナの起動と生存の確認 |

- 表のパスのほかは、どれも検証に通った JWT が必要である
- 表のパスでも、ヘッダーに JWT が付いていれば、BFF は先に検証し、通らなければ 401 を返す
