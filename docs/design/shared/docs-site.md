# 文書のサイト（fullstack-lab-docs）

この文書は、集約リポジトリの `docs/` の文書と IF の文書を、ブラウザで読めるサイトとして公開する仕組みを説明する。サイトを作る設定とテンプレートは集約リポジトリの `docs-site/` に、スクリプトは集約リポジトリの `scripts/` にあり、作ったものは公開用のリポジトリ [fullstack-lab-docs](https://github.com/ht-0328/fullstack-lab-docs) に置く。

- サイト: <https://ht-0328.github.io/fullstack-lab-docs/>
- Swagger UI: <https://ht-0328.github.io/fullstack-lab-docs/swagger/>
- 公開先: fullstack-lab-docs の GitHub Pages
- fullstack-lab-docs の内容: すべて、集約リポジトリの GitHub Actions のワークフロー（「集約リポジトリのワークフロー」の節）が作る。fullstack-lab-docs では編集せず、ブランチも PR も作らない
- 手で書く文書の正: 集約リポジトリの `docs/`
- 集約リポジトリと分ける理由: 生成した文書を、手で書く文書と同じリポジトリに置かないためである。同じリポジトリに置くと、契約を変更するたびに、生成し直した文書のコミットと、生成し忘れの検査が要る
- 公開までの流れの図: [全体像の「文書のサイトの公開」](README.md#文書のサイトの公開)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## fullstack-lab-docs の内容

| 場所 | 内容 | 作成方法 |
|---|---|---|
| `docs/`（`reference/` を除く） | 設計の文書、ADR、architecture、roadmap、評価の記録 | 集約リポジトリの `docs/` を複製する |
| `docs/reference/` | IF の文書。API ごとのフォルダ（`bff`、`api`、`authz`、`auth`）に分ける | すべての契約から生成する |
| `swagger/index.html` | Swagger UI のページ | `docs-site/swagger/index.html` を複製する |
| `swagger/specs/` | Swagger UI が読む契約のファイル | 各領域の契約を複製する |
| `zensical.toml` | サイトの設定 | `docs-site/zensical.toml` を複製する。`nav`（サイトのナビゲーション）だけは、スクリプトが作る |
| `requirements.txt` | Zensical のバージョンの指定 | `docs-site/requirements.txt` を複製する |
| `.github/workflows/pages.yml` | fullstack-lab-docs のワークフロー | `docs-site/pages.yml` を複製する |
| `README.md` | fullstack-lab-docs の説明 | `docs-site/README.md` を複製する |

- ビルドした HTML は、置かない。fullstack-lab-docs のワークフローが、GitHub Pages に直接渡す
- IF の文書は、集約リポジトリには置かない

## サイトの設定

設定は `docs-site/zensical.toml` に、Swagger UI のページは `docs-site/swagger/index.html` にある。

- 見出しの id: GitHub と同じ形式にする（日本語を残す）。集約リポジトリの文書にある、見出しへのリンクをそのまま使うためである
- mermaid のコードブロック: 図として表示する
- Zensical のバージョン: `docs-site/requirements.txt` で固定する
- Swagger UI: すべての契約を切り替えて表示する。サイトには API が無いので、画面からの実行はできない。ローカル環境の Swagger UI は、[Swagger UI](swagger-ui.md) にある

## サイトのソースの作成（`scripts/build-docs-site.sh`）

サイトのソースは、fullstack-lab-docs の main に置く内容である。スクリプトは、引数のディレクトリに、次の順に作る。

1. `docs-site/` の設定、Swagger UI のページ、ワークフロー、README を置く
2. `docs/` を複製し、`docs/` の外を指す相対リンクを、GitHub の URL に書き換える
3. すべての契約から、IF の文書を `docs/reference/` に生成する
4. すべての契約を、`swagger/specs/` に複製する
5. `zensical.toml` の `nav` を、`docs/` のフォルダから作る

- リンクを書き換える対象: `docs/` の外にあるファイルへの相対リンクすべて（例: `AGENTS.md`、スキル、エージェントの定義、サブモジュールの中のファイル）。fullstack-lab-docs には `docs/` しか無いので、書き換えないとリンクが切れる
- 書き換える先: 集約リポジトリの GitHub の URL。サブモジュールの中のファイルは、そのサブモジュールのリポジトリの URL にする
- IF の文書の生成ツール: OpenAPI Generator の `markdown`。バージョンは、コードの生成と同じ 7.26.0 である
- IF の文書のテンプレート: `docs-site/openapi-docs-templates/`。見出しと列名を日本語にし、ステータスコードと入力の制約も出力する
- IF の文書の説明: 契約の `description` と `summary` から出力する。説明を直すときは、契約を直す
- `nav` を作る理由: Zensical は、`nav` が無いと、フォルダ名を見出しにしてアルファベット順に並べる。スクリプトが、フォルダの順序と日本語の呼び名を決める

## ビルドとリンクの確認（`scripts/check-docs-site.sh`）

スクリプトは、作ったサイトのソースを、次の順に確かめる。

1. Zensical で、`docs/` を HTML にする
2. Swagger UI のページと契約のファイルを、サイトの `swagger/` に置く
3. サイトの URL で書いたリンクの行き先が、ビルドしたサイトにあるかを確かめる

- 相対リンクの確認: 1 で Zensical が行う。行き先のページか見出しが無いと、ビルドは失敗する
- 3 を行う理由: Zensical が確かめるのは、相対リンクだけである。集約リポジトリの文書は、IF の文書と Swagger UI へ、サイトの URL でリンクする。行き先が無いと、スクリプトは失敗する
- Zensical の実行: Python の公式のイメージの中で動かす。そのため、ホストに Python と Zensical は要らない

## 集約リポジトリのワークフロー（`.github/workflows/publish-docs.yml`）

| 実行のタイミング | 実行内容 |
|---|---|
| 集約リポジトリの PR | サイトのソースの作成、ビルドとリンクの確認 |
| 集約リポジトリの main への push | サイトのソースの作成、ビルドとリンクの確認、fullstack-lab-docs の main への push |

- fullstack-lab-docs の main は、作ったサイトのソースで上書きする。`.git` 以外をすべて入れ替えるので、fullstack-lab-docs で直した内容は残らない
- 前の内容と差が無いと、ワークフローはコミットしない
- リンク切れがあると、ワークフローは失敗し、push しない。サイトは、前の内容のまま残る
- push には、GitHub のトークンを使う。別のリポジトリへは、トークンが無いと push できないためである
- トークンの置き場所: 集約リポジトリの GitHub Actions の secrets（ワークフローに渡す秘密の値）の `DOCS_PUBLISH_TOKEN`
- トークンの権限: fullstack-lab-docs の Contents と Workflows への書き込みだけにする。Workflows が要るのは、`.github/workflows/pages.yml` も上書きするためである

## fullstack-lab-docs のワークフロー（`.github/workflows/pages.yml`）

- 実行のタイミング: fullstack-lab-docs の main への push と、手動での実行。集約リポジトリのワークフローが push すると動く
- 実行内容: Zensical で `docs/` を HTML にし、`swagger/` を足して、GitHub Pages に公開する
- 手動で実行するコマンド: GitHub の CLI の `gh workflow run pages.yml -R ht-0328/fullstack-lab-docs`

## 集約リポジトリの文書からのリンク

- IF の文書と Swagger UI へは、サイトの URL でリンクする（例: `https://ht-0328.github.io/fullstack-lab-docs/reference/api/`）。リンクの形式は、[docs の「判定に迷うときの扱い」](../../README.md#判定に迷うときの扱い) の F-5 の行にある
- 集約リポジトリの `scripts/doc-lint.py`（`docs/` の文書の形式を確かめるスクリプト）は、URL で書いたリンクの行き先を確かめない。行き先は、「ビルドとリンクの確認」の 3 が確かめる

## 確認方法

- 開発者は、集約リポジトリで `./scripts/build-docs-site.sh` と `./scripts/check-docs-site.sh` を、この順に実行する。どちらのスクリプトにも、引数として、サイトのソースを作るディレクトリを渡す
- 集約リポジトリの PR では、ワークフローが同じ 2 つのスクリプトを実行する
