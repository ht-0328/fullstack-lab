# 道具のコンテナ

この文書は、AWS CLI と Terraform を入れた道具のコンテナの構成を説明する。

- 用途: 開発者は、手元のホストに AWS CLI と Terraform を入れず、このコンテナの中で実行する
- コンテナで実行する方針と理由: [ADR-0005](../../adr/ADR-0005-infra-tools-container.md)
- インフラ全体の設計: [インフラの全体像](README.md)

## 定義ファイルと起動方法

- 定義ファイル: `infra/Dockerfile`、`infra/compose.yaml`、`infra/.dockerignore`
- 起動: 開発者は、`infra/` で `docker compose run --rm tools` を実行し、コンテナの中のシェルに入る
- コンテナの中では、`aws login --remote` や `terraform plan` を、公式の文書どおりに実行する
- ログインの手順は、[infra の README の「AWS へのログイン」](../../../infra/README.md#aws-へのログイン) にある

## コンテナの構成

値の出所は、`infra/Dockerfile` と `infra/compose.yaml` である。

| 項目 | 内容 |
|---|---|
| イメージ | 公式の `amazon/aws-cli` のイメージに、公式の `hashicorp/terraform` のイメージから取り出した Terraform を追加する |
| バージョン | `infra/Dockerfile` の 2 つの `FROM` のタグで固定する。固定している値は AWS CLI 2.39.3、Terraform 1.17.1 である |
| バージョンの下限 | AWS CLI は 2.32.0 以上（`aws login` を使えるバージョン）。Terraform は 1.15.0 以上（下限の出所は [Terraform の state の置き場所の「`aws login` の認証情報を読めるバージョン」](s3-bucket_terraform-state.md#aws-login-の認証情報を読めるバージョン)） |
| 実行ユーザー | ホストのユーザー（既定は UID 1000。違うときは環境変数 `HOST_UID` と `HOST_GID` で指定する）。コンテナが書いた `.terraform/` などの所有者を root にしないためである |
| マウントするディレクトリ | `infra/` をコンテナの `/work` に、ホストの `~/.aws` をコンテナの `/home/infra/.aws` に、どちらも書き込み可能でマウントする。`~/.aws` を書き込み可能にするのは、AWS CLI が期限の近い認証情報を更新して書き戻すためである |
| リージョン | 環境変数 `AWS_REGION` に `ap-northeast-1` を設定する |

## 確認方法

- 道具のイメージを作れることと、コンテナの中で AWS CLI と Terraform が動くことは、[infra リポジトリの CI](github-actions-workflow_infra-ci.md) が確かめる
