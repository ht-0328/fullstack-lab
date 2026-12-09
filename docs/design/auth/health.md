# 稼働の確認（`GET /actuator/health`）

この文書は、認証 API が動いているかどうかを返すエンドポイント `GET /actuator/health`（稼働の確認）の処理内容と、認証 API の起動時の動作を説明する。

- IF: 仕様には定義していない。そのため、[認証 API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/) には出ない
- 認証 API 全体の設計: [認証 API の全体像](README.md)

## 処理内容

- 認証 API が動いていれば、200 を返す
- `auth/src/main/resources/application.yml` で、Spring Boot Actuator（稼働の状態を返す管理用のエンドポイントを追加する部品）のエンドポイントのうち、`health` だけを公開している
- 同じファイルで、`/actuator/health/readiness`（リクエストを受けられるか）と `/actuator/health/liveness`（プロセスが動いているか）を有効にしている
- 集約リポジトリの `compose.yaml` と `auth/compose.test.yaml` のヘルスチェックは、`/actuator/health/readiness` が成功を返すかどうかで、認証 API の稼働を確かめる

## 起動時の動作

- 認証 API は、起動時には Keycloak を呼ばない。そのため、Keycloak が起動していなくても、認証 API は起動する
- 認証 API が Keycloak を最初に呼ぶのは、[Admin API 用のトークン](keycloak-admin-token.md) を取得する呼び出しである
