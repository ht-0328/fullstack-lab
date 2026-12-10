# infra リポジトリの CI

この文書は、`infra` リポジトリの CI の確認内容、main の保護、対象外を説明する。

- 定義: `infra/.github/workflows/ci.yml`
- 起動: PR と、main への push
- AWS への接続: しない
- インフラ全体の設計: [インフラの全体像](README.md)

## 確認内容

CI は、[道具のコンテナ](docker-container_infra-tools.md) のイメージを作れることと、Terraform のコードの形式と構文を確かめる。次の表の最初のステップは準備で、残りが確認である。

| ステップ | 内容 |
|---|---|
| 手元と同じ前提をそろえる | コンテナの実行ユーザー（`HOST_UID`、`HOST_GID`）をランナーのユーザーに合わせ、空の `~/.aws` を用意する |
| 道具のイメージを作る | `infra/Dockerfile` からイメージを作れる |
| 道具のバージョン | コンテナの中で `aws --version` と `terraform version` が動く |
| Terraform の形式と構文 | `terraform fmt -check -recursive` が通る。`*.tf` のあるディレクトリごとに、`terraform init -backend=false`（state の置き場所に接続せずに初期化する）と `terraform validate` が通る |

- 「Terraform の形式と構文」のステップは、`*.tf` のあるディレクトリを自分で探す
- そのため、Terraform のディレクトリ（`infra/bootstrap` と `infra/shared`。[Terraform の state の置き場所](s3-bucket_terraform-state.md)）が増えても、CI を変更しなくてよい
- `*.tf` のあるディレクトリが無ければ、このステップの構文の検査は、何も検査せずに通る

## main の保護

- `infra` リポジトリの main は、ほかのリポジトリと同じく、PR と CI の成功を必須にする

## 対象外

- CI は AWS に接続しないので、AWS に作ったリソースが Terraform のコードと合っているかは確かめない
- これは、開発者が `apply` のあとの `plan` で確かめる（[Terraform の state の置き場所の「確認方法」](s3-bucket_terraform-state.md#確認方法)）
