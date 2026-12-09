# 契約からのコード生成

この文書は、契約からの生成物と出力先、生成し直すコマンドを説明する。

- 生成コードの管理: git で管理し、手では直さない。方針と理由は、[ADR-0003](../../adr/ADR-0003-commit-generated-code.md) にある
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 生成物

DTO は、API でやり取りするデータの型を表すクラスである。

| 契約 | 生成物 | 生成ツール | 出力先 |
|---|---|---|---|
| `api/openapi/api.yaml`、`authz/openapi/authz.yaml`、`auth/openapi/auth.yaml` | 提供側のコントローラーのインターフェースと DTO | OpenAPI Generator の `kotlin-spring`（`interfaceOnly`） | 各リポジトリの `src/generated` |
| 同じ 3 つの契約 | 利用側（BFF）が使うクライアント | OpenAPI Generator の `kotlin`（library は `jvm-spring-restclient`、Jackson 3） | 各リポジトリの `client/src/generated` |
| `web/openapi/bff.yaml` | BFF のコントローラーのインターフェースと DTO | OpenAPI Generator の `kotlin-spring`（`interfaceOnly`） | `web/bff/src/generated` |
| `web/openapi/bff.yaml` | 画面が使う型 | `openapi-typescript` | `web/frontend/app/types/bff.d.ts` |
| 4 つの契約すべて | IF（インターフェース。リクエストとレスポンスの形式）の文書 | OpenAPI Generator の `markdown`。テンプレートは `scripts/openapi-docs-templates/` にある。テンプレートで、見出しと列名を日本語にし、ステータスコードと入力の制約も出力する | 集約リポジトリの `docs/reference/` の、API ごとのフォルダ（`api`、`authz`、`auth`、`bff`） |

- 提供側は、生成したインターフェースをコントローラーで実装する。実装が契約とずれると、コンパイルできずにビルドが失敗する
- クライアントは、提供側のリポジトリが生成して publish する（[仮定 10](../../architecture/README.md#仮定)）。publish と取得の仕組みは、[生成クライアントの publish と取得](client-distribution.md) にある
- 画面は、型だけを生成する。BFF を呼ぶ処理は、`openapi-fetch`（型付きの薄いクライアント）と手書きのコードで行う（[仮定 11](../../architecture/README.md#仮定)）
- 画面が型だけを生成する理由は、[ADR-0001](../../adr/ADR-0001-nuxt-generates-types-only.md) にある

## 生成し直すコマンド

開発者は、契約を変更したら、集約リポジトリで `./scripts/generate.sh` を実行する。

- 生成コードは、契約の変更と同じコミットに含める。IF の文書を含める PR は、「IF の文書の生成」にある
- スクリプトは、JDK と Node.js の公式のイメージの中で生成する。そのため、ホストに JDK と Node.js は要らない
- スクリプトは、`api`、`authz`、`auth`、`web/bff` で `./gradlew generate` を、`web/frontend` で `npm run generate:bff` を実行する
- スクリプトは、`api`、`authz`、`auth` のうち、取得していないサブモジュールをスキップする。`web` は取得済みであることが前提で、未取得ならスクリプトは失敗する
- スクリプトは、コードのあとに、すべての契約から IF の文書を `docs/reference/` に生成する。使うのは OpenAPI Generator の公式のイメージで、バージョンはコードの生成と同じ 7.26.0 である
- スクリプトは、最後に、リポジトリごとの生成物の差分を一覧で出力する
- 領域のリポジトリだけで作業するときは、そのリポジトリで `./gradlew generate`（画面は `web/frontend` で `npm run generate:bff`）を実行する

### IF の文書の生成

- IF の文書は集約リポジトリにあるので、契約の変更と同じコミットには入らない
- 開発者は、領域のリポジトリの PR をマージしたあと、集約リポジトリで `./scripts/generate.sh` を実行する。生成し直した `docs/reference/` は、サブモジュールの参照を進める PR に含める
- IF の文書の説明は、契約の `description` と `summary` から出力される。説明を直すときは、契約を直す
- IF の文書だけを生成し直すときは、`./scripts/generate-reference-docs.sh` を実行する。`./scripts/generate.sh` も、このスクリプトを呼び出して生成する

## 生成コードの利用範囲

- 生成コードは、境界の内側へ広げない。契約が変わったときの影響を、変換する場所に閉じ込めるためである
- API は、業務モデルと DTO を変換する
- BFF は、クライアントの DTO と画面向けの DTO を変換する

## 確認方法

- 生成コードの生成し忘れと手直しは、[生成コードの検査（`check-generated`）](check-generated.md) が検出する
- IF の文書の生成し忘れと手直しは、[IF の文書の検査（`scripts/check-reference-docs.sh`）](reference-docs-check.md) が検出する
