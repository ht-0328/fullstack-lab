# 文書のサイト（fullstack-lab-docs）

この文書は、集約リポジトリの `docs/` の文書と IF の文書を、ブラウザで読めるサイトとして公開する仕組みを説明する。仕組みは、公開用のリポジトリ [fullstack-lab-docs](https://github.com/ht-0328/fullstack-lab-docs) にある。集約リポジトリには、公開のワークフローを起動するワークフローだけを置く。

- サイト: <https://ht-0328.github.io/fullstack-lab-docs/>
- Swagger UI: <https://ht-0328.github.io/fullstack-lab-docs/swagger/>
- 公開先: fullstack-lab-docs の GitHub Pages
- 手で書く文書の正: 集約リポジトリの `docs/`。fullstack-lab-docs の `docs/` は、GitHub Actions のワークフロー（「公開のワークフロー」の節）が作り、手では編集しない
- 集約リポジトリと分ける理由: 生成した文書を、手で書く文書と同じリポジトリに置かないためである。同じリポジトリに置くと、契約を変更するたびに、生成し直した文書のコミットと、生成し忘れの検査が要る
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## リポジトリの内容

| 場所 | 内容 | 作成方法 |
|---|---|---|
| `docs/`（`reference/` を除く） | 設計の文書、ADR、architecture、roadmap、評価の記録 | 集約リポジトリの `docs/` の複製 |
| `docs/reference/` | IF の文書。API ごとのフォルダ（`bff`、`api`、`authz`、`auth`）に分ける | 4 つの契約から生成する |
| `zensical.toml` | サイトの設定 | 手で書く。`nav`（サイトのナビゲーション）だけは、スクリプトが作る |
| `swagger/index.html` | Swagger UI のページ | 手で書く |
| `scripts/` | `docs/` を作り直すスクリプト、サイトをビルドするスクリプト、IF の文書のテンプレート | 手で書く |
| `requirements.txt` | Zensical のバージョンの指定 | 手で書く |
| `.github/workflows/publish.yml` | 公開のワークフロー | 手で書く |

- ビルドした HTML は、コミットしない。ワークフローが、GitHub Pages に直接渡す
- IF の文書は、集約リポジトリには置かない

## docs/ の作り直し（`scripts/sync.sh`）

スクリプトは、取得した集約リポジトリから、fullstack-lab-docs の `docs/` を次の順に作り直す。

1. 集約リポジトリの `docs/` を複製する
2. `docs/` の外を指す相対リンクを、GitHub の URL に書き換える
3. すべての契約から、IF の文書を `docs/reference/` に生成する
4. `zensical.toml` の `nav` を、`docs/` のフォルダから作り直す

- リンクを書き換える対象: `docs/` の外にあるファイルへの相対リンクすべて（例: `AGENTS.md`、スキル、エージェントの定義、サブモジュールの中のファイル）。fullstack-lab-docs には `docs/` しか無いので、書き換えないとリンクが切れる
- 書き換える先: 集約リポジトリの GitHub の URL。サブモジュールの中のファイルは、そのサブモジュールのリポジトリの URL にする
- IF の文書の生成ツール: OpenAPI Generator の `markdown`。バージョンは、コードの生成と同じ 7.26.0 である
- IF の文書のテンプレート: `scripts/openapi-docs-templates/`。見出しと列名を日本語にし、ステータスコードと入力の制約も出力する
- IF の文書の説明: 契約の `description` と `summary` から出力する。説明を直すときは、契約を直す
- `nav` を作る理由: Zensical は、`nav` が無いと、フォルダ名を見出しにしてアルファベット順に並べる。スクリプトが、フォルダの順序と日本語の呼び名を決める

## サイトのビルド（`scripts/build-site.sh`）

スクリプトは、`docs/` からサイトを次の順にビルドする。

1. Zensical で、`docs/` を HTML にする
2. Swagger UI のページと、すべての契約のファイルを、サイトの `swagger/` に置く
3. サイトの URL で書いたリンクの行き先が、ビルドしたサイトにあるかを確かめる

- 相対リンクの確認: 1 で Zensical が行う。行き先のページか見出しが無いと、ビルドは失敗する
- 3 を行う理由: Zensical が確かめるのは、相対リンクだけである。集約リポジトリの文書は、IF の文書と Swagger UI へ、サイトの URL でリンクする。行き先が無いと、スクリプトは失敗する
- 見出しの id: GitHub と同じ形式にする（日本語を残す）。集約リポジトリの文書にある、見出しへのリンクをそのまま使うためである
- mermaid のコードブロック: 図として表示する
- Zensical のバージョン: `requirements.txt` で固定する
- Swagger UI: すべての契約を切り替えて表示する。サイトには API が無いので、画面からの実行はできない。ローカル環境の Swagger UI は、[Swagger UI](swagger-ui.md) にある

## 公開のワークフロー（`.github/workflows/publish.yml`）

| 実行のタイミング | 実行内容 |
|---|---|
| 集約リポジトリの main への push、fullstack-lab-docs の main への push、手動での実行 | `docs/` の作り直し、サイトのビルド、`docs/` と `nav` の差分のコミット、GitHub Pages への公開 |
| fullstack-lab-docs の PR | `docs/` の作り直しと、サイトのビルド |

- ワークフローは、集約リポジトリの main を、サブモジュールごと取得する。そのため、IF の文書は、集約リポジトリが参照しているコミットの契約から生成される
- ビルドが失敗すると、ワークフローは、コミットも公開もしない。サイトは、前の内容のまま残る
- 手動で起動するコマンド: GitHub の CLI の `gh workflow run publish.yml -R ht-0328/fullstack-lab-docs`

### 集約リポジトリからの起動（`.github/workflows/publish-docs.yml`）

- 集約リポジトリの main が変わると、集約リポジトリのワークフロー `.github/workflows/publish-docs.yml` が、公開のワークフローを起動する
- 起動には、GitHub のトークンを使う。別のリポジトリのワークフローは、トークンが無いと起動できないためである
- トークンの置き場所: 集約リポジトリの GitHub Actions の secrets（ワークフローに渡す秘密の値）の `DOCS_PUBLISH_TOKEN`
- トークンの権限: fullstack-lab-docs の Actions への書き込みだけにする

## 集約リポジトリの文書からのリンク

- IF の文書と Swagger UI へは、サイトの URL でリンクする（例: `https://ht-0328.github.io/fullstack-lab-docs/reference/api/`）。リンクの形式は、[docs の「判定に迷うときの扱い」](../../README.md#判定に迷うときの扱い) の F-5 の行にある
- 集約リポジトリの `scripts/doc-lint.py`（`docs/` の文書の形式を確かめるスクリプト）は、URL で書いたリンクの行き先を確かめない。行き先は、「サイトのビルド」の 3 が確かめる

## 確認方法

- 開発者は、fullstack-lab-docs で `./scripts/sync.sh` と `./scripts/build-site.sh` を実行し、リンク切れが無いかを確かめる。どちらのスクリプトにも、引数として、集約リポジトリを取得したディレクトリを渡す
- fullstack-lab-docs の PR では、ワークフローが同じ 2 つのスクリプトを実行する
