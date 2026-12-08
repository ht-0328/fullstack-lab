# Docker Compose のサービス

この文書は、集約リポジトリの `compose.yaml` が起動するローカル環境のサービスと、起動の順序を説明する。

- 起動のコマンド: 開発者が集約リポジトリで `docker compose up -d --build --wait` を実行すると、全体が起動する
- サービスごとの役割: [architecture の「各サービスの役割」](../../architecture/README.md#各サービスの役割)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## サービスの一覧

ポートの無いサービスには、ホストから直接は届かない。

| サービス | イメージ | ホストに公開するポート |
|---|---|---|
| `nginx` | 公式のイメージ。設定は `nginx/` を読み取り専用で渡す | 8080（`NGINX_HOST_PORT`） |
| `oauth2-proxy-customer`、`oauth2-proxy-staff` | 公式のイメージ | 無い |
| `keycloak` | 公式のイメージ。realm の定義を読み取り専用で渡す | 8180（`KEYCLOAK_HOST_PORT`） |
| `nuxt` | `web/frontend/Dockerfile` からビルドする | 無い |
| `bff` | `web/bff/Dockerfile` からビルドする | 無い |
| `api`、`authz`、`auth` | 各リポジトリの `Dockerfile` からビルドする | 無い |
| `db` | 公式の PostgreSQL のイメージ。データはボリューム `db-data` に置く | 無い |
| `wiremock` | 公式のイメージ。レスポンスの定義は `api/wiremock/` を読み取り専用で渡す | 無い |
| `reposilite` | 公式のイメージ。データはボリューム `reposilite-data` に置く | 8081（`REPOSILITE_HOST_PORT`） |
| `swagger-ui` | 公式のイメージ。各領域の契約を読み取り専用で渡す | 無い |

### `bff` のビルド

- `bff` のビルドは、生成クライアントを Maven リポジトリから取得する（[生成クライアントの publish と取得](client-distribution.md)）
- 接続先は、`http://host.docker.internal:8081/releases` である。`extra_hosts` で `host.docker.internal` をホストに向け、ホストに公開した Reposilite のポートにつなぐ
- 資格情報は、build secret で渡す
- Compose は、`bff` をホストのネットワークではビルドしない。理由は、次の 2 つである
  - Compose は、v5.0.0 から、ビルドを bake（Docker のビルドの仕組み）に任せる
  - bake は、ホストのネットワークを特権として扱う。Compose からは、その許可を渡せない

## 起動の順序

- このアプリでは、`compose.yaml` の `depends_on` で、依存先のヘルスチェックが通ることを起動の条件にしている。Compose は、条件を満たすまで、依存する側の起動を待たせる
- 待つのは、起動した時点までではなく、レスポンスを返せる時点までである。そのため、開発者は起動の順序を手で揃えなくてよい

次の図は、サービスの依存の関係である。矢印は、起動を待つ相手を指す。

```mermaid
flowchart LR
  nginx["nginx"] --> nuxt["nuxt"]
  nginx --> bff["bff"]
  nginx --> opc["oauth2-proxy-customer"]
  nginx --> ops["oauth2-proxy-staff"]
  nuxt --> bff
  bff --> api["api"]
  bff --> authz["authz"]
  bff --> auth["auth"]
  api --> db["db"]
  api --> wm["wiremock"]
```

- `api` は、`wiremock` についてはヘルスチェックではなく、起動だけを待つ
- `keycloak` の起動を待つサービスは無い。そのため、図に `keycloak` は無い
- `bff` と `auth` が `keycloak` を待たないのは、BFF は公開鍵を、認証 API は Admin API 用のトークンを、最初のリクエストのときに取得するためである

## 再起動

| 設定 | サービス | 動作 |
|---|---|---|
| `on-failure` | `nuxt`、`bff`、`api`、`authz`、`auth` | 異常終了したときだけ再起動する。依存先が後から落ちて復帰したときも、自分で立ち直る |
| `unless-stopped` | そのほかのサービス | 開発者が停止しない限り再起動する |

## 環境変数と秘密の値

- 秘密の値と、環境ごとに変わるポートは、集約リポジトリの `.env` に置く
- リポジトリには、ダミーの値を入れた `.env.example` だけを置く
- 必須の値が `.env` に無いと、Compose は起動の前にエラーで停止する

## 確認方法

[集約リポジトリの CI](ci.md) は、`docker compose up -d --build --wait` で、全サービスのヘルスチェックが通ることを確かめる。
