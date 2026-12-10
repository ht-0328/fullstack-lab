# GitHub Actions 用の OIDC プロバイダー

この文書は、AWS が GitHub の ID トークンの署名を信用するための登録（OIDC プロバイダー）を説明する。

- 用途: このアプリでは、Actions は長期のアクセスキーを持たず、OIDC で AWS に認証する。ここでの OIDC は、GitHub が発行するトークンで AWS の期限つきの認証情報を取得する仕組みである（[用語](../../architecture/README.md#用語)）
- 作成: Terraform の `infra/shared` で作る（[Terraform の state の置き場所](s3-bucket_terraform-state.md)）
- インフラ全体の設計: [インフラの全体像](README.md)

## 登録内容

| 項目 | 内容 |
|---|---|
| 発行元 | `token.actions.githubusercontent.com` |
| オーディエンス | `sts.amazonaws.com` |

## IAM ロールとの関係

- OIDC プロバイダーは、AWS アカウントに 1 つ作る。[push 用の IAM ロール](iam-role_ecr-push.md) が共通で使う
- OIDC プロバイダーの登録では、どのリポジトリのどのブランチのジョブに切り替えを許可するかを絞らない。このアプリでは、ロールの信頼ポリシーで絞る
