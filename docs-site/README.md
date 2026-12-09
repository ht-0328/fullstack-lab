# fullstack-lab-docs

[fullstack-lab](https://github.com/ht-0328/fullstack-lab)（学習用のタスク管理アプリ）の文書を、ブラウザで読めるサイトとして公開するリポジトリです。

- サイト: https://ht-0328.github.io/fullstack-lab-docs/
- Swagger UI: https://ht-0328.github.io/fullstack-lab-docs/swagger/

## このリポジトリは、自動で更新されます

- 中身は、すべて fullstack-lab の GitHub Actions が作ります。この README も含みます。
- fullstack-lab の main が変わるたびに、このリポジトリの main が上書きされます。
- このリポジトリでは、編集しません。ブランチも PR も作りません。直しても、次の更新で消えます。

| 直したいもの | 直す場所 |
|---|---|
| 設計の文書、ADR などの文書 | fullstack-lab の `docs/` |
| IF の文書（`docs/reference/`） | 各リポジトリの OpenAPI の仕様（`openapi/*.yaml`） |
| サイトの設定、Swagger UI のページ、ワークフロー、この README | fullstack-lab の `docs-site/` |

## 置いているもの

| 場所 | 内容 | 元 |
|---|---|---|
| `docs/`（`reference/` を除く） | 設計の文書、ADR、アーキテクチャ、ロードマップ、評価の記録 | fullstack-lab の `docs/` の複製 |
| `docs/reference/` | IF の文書（エンドポイント、リクエスト、レスポンス） | 4 つのリポジトリの OpenAPI の仕様から生成 |
| `swagger/` | Swagger UI のページと、OpenAPI の仕様の複製 | fullstack-lab の `docs-site/swagger/` と、各リポジトリの `openapi/*.yaml` |
| `zensical.toml`、`requirements.txt` | サイトの設定と、Zensical のバージョン | fullstack-lab の `docs-site/` |
| `.github/workflows/pages.yml` | サイトをビルドして、GitHub Pages に公開するワークフロー | fullstack-lab の `docs-site/pages.yml` |

ビルドした HTML は、コミットしません。ワークフローが、GitHub Pages に直接渡します。

## 仕組み

作りは、fullstack-lab の設計の文書 [文書のサイト](https://github.com/ht-0328/fullstack-lab/blob/main/docs/design/shared/docs-site.md) にあります。
