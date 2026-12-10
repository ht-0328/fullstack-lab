# push 用の IAM ロール

この文書は、領域の各リポジトリの Actions が、ECR へイメージを push するために切り替える IAM ロールを説明する。

- 作成: Terraform の `infra/shared` で作る（[Terraform の state の置き場所](s3-bucket_terraform-state.md)）
- 処理の流れの図: [全体像の「イメージの push」](README.md#イメージの-push)
- インフラ全体の設計: [インフラの全体像](README.md)
- この文書の「権限」は、AWS の IAM の権限である。アプリの認可 API とは別である

## 判定の流れ

Actions のジョブが ECR へ push するときに、ロールの 2 つのポリシーが許可する条件と、拒否する条件の図。ポリシーの内容は、「ポリシー」の節にある。

```mermaid
flowchart TD
  job["Actions のジョブが、GitHub の ID トークンでロールへの切り替えを求める"] --> trust{"信頼ポリシー: オーディエンスが sts.amazonaws.com で、sub がそのリポジトリの main か"}
  trust -->|"合わない"| ng1["切り替えに失敗する"]
  trust -->|"合う"| cred["期限つきの認証情報を受け取る"]
  cred --> perm{"許可のポリシー: push の先が自分の ECR のリポジトリか"}
  perm -->|"自分の ECR のリポジトリ"| ok["push できる"]
  perm -->|"ほかの ECR のリポジトリ"| ng2["拒否される"]
```

## ロールと対象のリポジトリ

- このアプリでは、ロールを領域のリポジトリごとに分ける。そのリポジトリの Actions は、自分のイメージだけを push できる
- 分ける理由: 1 つのリポジトリが乗っ取られても、ほかのイメージを書き換えられないようにするためである
- ECR のリポジトリの設定は、[ECR のリポジトリ](ecr-repository_ecs-images.md) にある

| ロール | 切り替えを許可する GitHub のリポジトリ | push できる ECR のリポジトリ |
|---|---|---|
| `fullstack-lab-ecr-push-web` | `ht-0328/fullstack-lab-web` | `fullstack-lab/nuxt`、`fullstack-lab/bff` |
| `fullstack-lab-ecr-push-api` | `ht-0328/fullstack-lab-api` | `fullstack-lab/api` |
| `fullstack-lab-ecr-push-authz` | `ht-0328/fullstack-lab-authz` | `fullstack-lab/authz` |
| `fullstack-lab-ecr-push-auth` | `ht-0328/fullstack-lab-auth` | `fullstack-lab/auth` |

## ポリシー

各ロールに設定する 2 つのポリシー。トークンの署名は、[GitHub Actions 用の OIDC プロバイダー](iam-oidc-provider_github-actions.md) の登録で確かめる。

| ポリシー | 内容 |
|---|---|
| 信頼ポリシー | トークンのオーディエンスが `sts.amazonaws.com` で、`sub`（どのリポジトリのどのブランチのジョブか）が `repo:ht-0328/fullstack-lab-<名前>:ref:refs/heads/main` のときだけ切り替えを許可する |
| 許可のポリシー（すべての ECR に対して） | `ecr:GetAuthorizationToken`（ECR にログインする操作）だけ |
| 許可のポリシー（自分の ECR のリポジトリに対して） | イメージを push する `ecr:BatchCheckLayerAvailability`、`ecr:InitiateLayerUpload`、`ecr:UploadLayerPart`、`ecr:CompleteLayerUpload`、`ecr:PutImage` と、同じタグがあるかを確かめる `ecr:DescribeImages` だけ |

## 監査ログ

- CloudTrail は、既定で、管理操作のイベント履歴を 90 日分記録する。この記録は無料である
- このアプリでは、追加の設定をしない。既定の記録で、誰がいつロールに切り替え、何を作ったかを追える

## 確認方法

どれも、開発者が手で確かめる。

| 対象 | 確認内容 |
|---|---|
| 信頼ポリシー | 開発者が main 以外のブランチを選んで [push 用のワークフロー](github-actions-workflow_push-image.md) を起動すると、ロールへの切り替えで失敗する |
| 許可のポリシー | 開発者が [道具のコンテナ](docker-container_infra-tools.md) で `aws iam simulate-principal-policy`（IAM のポリシーを実際には実行せずに評価するコマンド）を実行する。`api` のロールの `ecr:PutImage` が、`fullstack-lab/bff` には拒否（`implicitDeny`）になる |
