# Terraform の state の置き場所

この文書は、Terraform の state を置く S3 バケットと、Terraform の 2 つのディレクトリ `infra/bootstrap` と `infra/shared` の state の設定を説明する。

- state を S3 に置く理由: state を手元のファイルに置くと、PC の故障やファイルの削除で state を失い、作ったリソースを Terraform で管理できなくなる
- インフラ全体の設計: [インフラの全体像](README.md)

## 作成の順序

state の置き場所を作成する順序の図。`infra/bootstrap` と `infra/shared` が作成するリソースは、「Terraform のディレクトリ」の節にある。

```mermaid
flowchart TD
  a["開発者が infra/bootstrap を、手元のファイルの state で実行する"] --> b["state 用の S3 バケットができる"]
  b --> c["infra/bootstrap 自身の state を、そのバケットへ移す"]
  c --> d["開発者が infra/shared を実行する"]
  d --> e["infra/shared の state を、そのバケットに置く"]
```

- 開発者は、`infra/bootstrap` を 1 回だけ実行する
- 最初だけ手元のファイルの state を使うのは、state を置くバケットがまだ無いためである

## Terraform のディレクトリ

| ディレクトリ | 役割 | 作成するリソース |
|---|---|---|
| `infra/bootstrap` | state の置き場所を作る | state 用の S3 バケット 1 つ |
| `infra/shared` | AWS アカウントに 1 つあればよいリソースを作る | [ECR のリポジトリ](ecr-repository_ecs-images.md)、[GitHub Actions 用の OIDC プロバイダー](iam-oidc-provider_github-actions.md)、[push 用の IAM ロール](iam-role_ecr-push.md) |

- `infra/shared` が作成するリソースは、どれも環境（dev など）に依存しない
- そのため、作っては壊す対象（学習するときだけ作り、終わったら消すもの。[ロードマップの「費用を抑える運用」](../../roadmap/README.md#費用を抑える運用)）にしない

## state 用の S3 バケット

| 項目 | 内容 |
|---|---|
| バケット名 | S3 のバケット名は、すべての AWS アカウントで一意にする必要がある。このアプリでは、アカウント ID を含めて一意にする。名前は、git に入れない `backend.hcl` にだけ書く（「バケット名の扱い」の節） |
| バージョニング | 有効にする。state を誤って上書きしても、前のバージョンに戻せる |
| 暗号化 | SSE-S3 |
| 公開の設定 | パブリックアクセスをすべてブロックする。state には、リソースの ID と ARN が入るためである |

- state の過去のバージョンは、バージョニングで残る。バケットを削除すると消える
- バケットに個人情報は置かない

## `infra/shared` の設定

| 項目 | 内容 |
|---|---|
| state | `infra/bootstrap` が作成した S3 バケットに置く |
| ロック | S3 のロックファイル（`use_lockfile`）を使う |
| AWS プロバイダー | 6.23.0 以上を指定する（下限の出所は「`aws login` の認証情報を読めるバージョン」の節） |

## バケット名の扱い

- state のバケット名は、アカウント ID を含むので、公開のリポジトリに入れない
- 開発者は、バケット名を `infra/bootstrap/backend.hcl` と `infra/shared/backend.hcl` に書く。リポジトリには、見本の `backend.hcl.example` だけを置く
- `backend.hcl`、state（`*.tfstate`）、`.terraform/` は、`infra/.gitignore` で git から除く

## `aws login` の認証情報を読めるバージョン

- Terraform の AWS プロバイダーは 6.23.0 から、Terraform 本体の S3 backend は 1.15.0 から、`aws login` の認証情報を読める
- 出所は、公開の検証記事「[Terraform S3 Backend で aws login 認証が使えるか検証してみた](https://dev.classmethod.jp/articles/terraform-s3-backend-aws-login/)」（Classmethod）である。AWS と HashiCorp（Terraform の開発元）の公式の文書には記載が無い
- 読めないときの対応は、「失敗時の動作」の節にある

## 失敗時の動作

どれも、アプリの利用者には影響しない。

| 条件 | 検知方法 | 動作 | 開発者の対応 |
|---|---|---|---|
| state のロックが残っている | `terraform plan` が、ロックの取得で止まる | 何も作らない | ほかに実行中の Terraform が無いことを確かめてから、`terraform force-unlock` でロックを外す |
| Terraform が `aws login` の認証情報を読めない | `terraform plan` が `No valid credential sources found` で止まる | 何も作らない | [道具のコンテナ](docker-container_infra-tools.md) の中で `eval "$(aws configure export-credentials --format env)"` を実行し、期限つきの認証情報を環境変数に設定してから `terraform` を実行する |

## 確認方法

- 開発者は、`infra/bootstrap` と `infra/shared` のそれぞれで、`apply` のあとに `plan` を実行し、差分が無いことを確かめる
- 形式と構文は、[infra リポジトリの CI](github-actions-workflow_infra-ci.md) が AWS に接続せずに確かめる
