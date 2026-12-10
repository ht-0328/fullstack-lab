# 集約リポジトリの CI

この文書は、集約リポジトリの CI の実行内容を説明する。CI は GitHub Actions で動き、定義は `.github/workflows/ci.yml` にある。

- 役割: サブモジュールを含めた全体が動くことを確かめる。リポジトリごとの CI の実行内容は、「リポジトリごとの CI の分担」にある
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 実行のタイミング

- CI は、PR と、main への push で動く
- PR と main への push では、別のワークフロー `.github/workflows/publish-docs.yml` も動く。文書のサイトのリンク切れを確かめ、main への push では文書のサイトを更新する（[文書のサイト](docs-site.md) の「集約リポジトリのワークフロー」）
- 集約リポジトリの main へは、PR を出し、CI が通ってからマージする（[AGENTS.md の「絶対厳守」](../../../AGENTS.md#絶対厳守)）

## 実行内容

| 順 | ステップ | 内容 |
|---|---|---|
| 1 | 取得 | サブモジュールを含めてチェックアウトする |
| 2 | 設定 | `.env.example` を `.env` にコピーし、`admin.localhost` を `127.0.0.1` に向ける |
| 3 | クライアントの publish | `./scripts/publish-clients.sh` で、クライアントを Compose の中の Reposilite へ publish する（[生成クライアントの publish と取得](client-distribution.md)） |
| 4 | 起動 | `docker compose up -d --build --wait` で、全サービスのヘルスチェックが通るまで待つ（[Docker Compose のサービス](compose-services.md)） |
| 5 | スモークテスト | `./scripts/smoke-test.sh`（[スモークテスト](smoke-test.md)） |
| 6 | API のテスト（Karate） | `./scripts/api-test.sh`（[テストを実行するスクリプト](test-scripts.md)） |
| 7 | 画面のテスト（Playwright） | `./scripts/e2e-test.sh`（[テストを実行するスクリプト](test-scripts.md)） |

- どれかのステップが失敗すると、CI は Compose の状態とログを出力する
- CI は、成功しても失敗しても、最後に Compose を停止して、ボリュームを削除する
- CI は、秘密の値を使わない。`.env.example` のダミーの値だけで、全体が起動するためである

## リポジトリごとの CI の分担

クライアントの publish と取得の仕組みは、[生成クライアントの publish と取得](client-distribution.md) にある。

| リポジトリ | CI の実行内容 |
|---|---|
| `api`、`authz`、`auth` | 単体テストと Karate。main に取り込まれたときに、クライアントを GitHub Packages へ publish する |
| `web` | 画面の型チェックと、BFF の単体テスト。BFF は、publish 済みのクライアントを GitHub Packages から取得する |
| `infra` | [infra リポジトリの CI](../infra/github-actions-workflow_infra-ci.md) |
| 集約リポジトリ | この文書の「実行内容」 |
| fullstack-lab-docs | [文書のサイト](docs-site.md) の「fullstack-lab-docs のワークフロー」 |
