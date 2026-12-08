# 入口（Nginx）のホストとパスの振り分け

この文書は、ローカル環境の入口の Nginx が、ホストとパスごとにリクエストを転送する先を説明する。設定は、集約リポジトリの `nginx/conf.d/default.conf` と `nginx/snippets/` にある。

- 役割: AWS では ALB が担う役割を、ローカルでは Nginx が担う
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 処理の流れ

次の図は、Nginx が 1 つのリクエストの転送先を決める判定の順序である。パスごとの転送先とレスポンスは、「パス」と「公開パス」にある。

```mermaid
flowchart TD
  req["リクエスト"] --> pub{"localhost の公開パスか"}
  pub -->|"公開パス"| fwd0["認証を確かめずに Nuxt か BFF へ転送する"]
  pub -->|"それ以外"| path{"パス"}
  path -->|"/oauth2/"| proxy["認証を確かめずに前段へ転送する"]
  path -->|"/api/"| nf["404 を返す"]
  path -->|"/nginx-health"| ok["200 と ok を返す"]
  path -->|"/bff/、/swagger/、/"| auth{"前段に認証を確かめる"}
  auth -->|"認証済み"| fwd["BFF、Swagger UI、Nuxt へ転送する"]
  auth -->|"未認証で /bff/"| e401["401 を返す"]
  auth -->|"未認証で /swagger/ か /"| e302["302 で /oauth2/start?rd=<元のパス> へリダイレクトする"]
```

## ホスト

ホストごとに前段を分けるのは、学習用の仮定である（[仮定 2](../../architecture/README.md#仮定)）。

| ホスト | 利用者 | 前段 | 公開パス |
|---|---|---|---|
| `localhost` | 一般利用者（マイページ） | `oauth2-proxy-customer` | ある |
| `admin.localhost` | 社員（管理画面） | `oauth2-proxy-staff` | 無い |

- どちらのホストも、同じ Nuxt と BFF へ転送する
- 利用者の種別は、ホストではなく、BFF が JWT の発行元 `iss` から決める（[JWT の検証](../web/jwt-verification.md)）
- Nginx は、コンテナを動かす側の環境のポート 8080 で待ち受ける。ポートは、環境変数 `NGINX_HOST_PORT` で変更できる

## パス

どちらのホストにもあるパスである。設定は、`nginx/snippets/app-locations.conf` にある。

| パス | 転送先 | 認証の確認と未認証のレスポンス |
|---|---|---|
| `/oauth2/` | 前段 | 認証を確かめない。ログインの開始、IdP からの戻り、ログアウトに使う |
| `/bff/` | BFF | 401 を Problem Details で返す。項目 `detail` は `login required` である |
| `/swagger/` | Swagger UI | 302 で `/oauth2/start?rd=<元のパス>` へリダイレクトする |
| `/api/` | 転送しない | 認証に関係なく 404 を返す |
| `/` | Nuxt | 302 で `/oauth2/start?rd=<元のパス>` へリダイレクトする |
| `/nginx-health` | 転送しない | 認証を確かめずに 200 と `ok` を返す |

- `/bff/` だけが、302 ではなく 401 を返す。ブラウザの fetch が、ログイン画面の HTML を受け取らないようにするためである
- 画面は、401 を受けたら `/oauth2/start` へ移動する
- 認可 API と認証 API へ転送するパスは無い。そのため、ブラウザからこの 2 つへは届かない

## 公開パス

公開パスは、認証なしで転送するパスである。設定は、`nginx/snippets/public-locations.conf` にある。

- 会員登録を公開パスにするのは、学習用の仮定である（[仮定 13](../../architecture/README.md#仮定)）
- 公開パスは、一般利用者のホスト `localhost` にだけある

| パス | 転送先 | 用途 |
|---|---|---|
| `/signup` | Nuxt | 会員登録の画面 |
| `/bff/signup` | BFF | 会員登録の API（[会員登録](../web/signup.md)） |
| `/_nuxt/` | Nuxt | 画面の静的アセット。公開の画面の描画に要る |

- 社員のホスト `admin.localhost` では、`/signup` もログインへリダイレクトする
- 公開パスで後段へ渡すヘッダーは、[入口（Nginx）の認証の確認と転送するヘッダー](nginx-auth-headers.md) にある

## 転送先の名前の解決

Nginx は、転送先のコンテナの名前を、Docker の内部 DNS で、リクエストのたびに解決する。転送先のコンテナを作り直しても、Nginx を再起動しなくてよいようにするためである。

## 確認方法

振り分けは、[スモークテスト](smoke-test.md) の「入口と未認証アクセス」「会員登録とパスワード変更」のまとまりで確かめる。
