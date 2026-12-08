# テストを実行するスクリプト

この文書は、集約リポジトリの `scripts/` にある、テストを実行するスクリプトを説明する。

- 実行環境: どのスクリプトも、Docker の中でテストを動かす。そのため、ホストに JDK、Node.js、ブラウザは要らない
- スモークテスト: [スモークテスト（`scripts/smoke-test.sh`）](smoke-test.md)
- 生成と publish のスクリプト: [契約からのコード生成](code-generation.md) と [生成クライアントの publish と取得](client-distribution.md)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## スクリプトの一覧

| スクリプト | 実行するテスト | 前提 |
|---|---|---|
| `scripts/unit-test.sh` | `api`、`authz`、`auth`、`web/bff` の単体テストと、`web/frontend` の型チェック。各 Dockerfile の `test` ステージか `typecheck` ステージをビルドして実行する | `./scripts/publish-clients.sh` を実行済みである。BFF が、publish 済みのクライアントに依存するため |
| `scripts/api-test.sh` | `api`、`authz`、`auth` の Karate。起動中の Compose のネットワークの中から、各サービスを直接呼ぶ | `docker compose up -d --build --wait` で起動済みである |
| `scripts/e2e-test.sh` | `web/e2e` の Playwright。入口を通して、一般利用者のホストと社員のホストの両方を開く | `docker compose up -d --build --wait` で起動済みである |

`scripts/unit-test.sh` が使う `test` と `typecheck` のステージは、先に生成コードの検査を行う（[生成コードの検査（`check-generated`）](check-generated.md)）。

## 領域のリポジトリだけでの実行

- 領域の各リポジトリは、集約リポジトリが無くても、同じテストを実行できる
- Karate は、各リポジトリの `compose.test.yaml` が、そのサービスと依存先だけを起動して実行する
- 確認内容は、各フォルダの文書の節「テスト」にある
