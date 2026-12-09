# IF の文書の検査（`scripts/check-reference-docs.sh`）

この文書は、契約と、git で管理している IF の文書（`docs/reference/`）が一致していることを確かめる検査を説明する。検査は、集約リポジトリのスクリプト `scripts/check-reference-docs.sh` である。

- 検出する変更: 契約を変更したのに IF の文書を生成し直していない変更と、IF の文書を手で直した変更
- IF の文書の生成: [契約からのコード生成](code-generation.md#if-の文書の生成)
- IF の文書を手で直さない運用: [docs の「種類と置き場所」](../../README.md#種類と置き場所) の `reference/` の行
- 生成コードの検査: [生成コードの検査（`check-generated`）](check-generated.md)。この文書の検査とは、別の仕組みである
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 動作

1. スクリプトは、すべての契約から、IF の文書を一時ディレクトリに生成する。生成には、`./scripts/generate.sh` も呼び出すスクリプト `./scripts/generate-reference-docs.sh` を使う
2. スクリプトは、一時ディレクトリと `docs/reference/` を、`diff -r` で比べる
3. 差があれば、スクリプトは、差分と、生成し直すコマンド（`./scripts/generate.sh` と、IF の文書だけを生成し直す `./scripts/generate-reference-docs.sh`）を出力して、終了コード 1 で終わる。差が無ければ、終了コード 0 で終わる

- 取得していないサブモジュールがあると、スクリプトは比べずに、終了コード 1 で終わる。契約が無いと、その API の IF の文書を生成できないためである
- `check-generated` と分けている理由は、IF の文書の場所にある。`check-generated` は、領域の各リポジトリの Dockerfile のステージで、そのリポジトリの中の生成コードだけを比べる。IF の文書は集約リポジトリにあるので、領域のリポジトリのビルドからは比べられない

## 実行のタイミング

- 集約リポジトリの CI が実行する（[集約リポジトリの CI](ci.md)）。サブモジュールの参照を進める PR で IF の文書を生成し直していなければ、CI が失敗する
- 開発者が、サブモジュールの参照を進める PR を出す前に、集約リポジトリで `./scripts/check-reference-docs.sh` を実行する
