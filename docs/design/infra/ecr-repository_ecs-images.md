# ECR のリポジトリ

この文書は、アプリのイメージを置く ECR のリポジトリの名前と設定、保存するデータ、費用の見込みを説明する。

- 作成: Terraform の `infra/shared` で作る（[Terraform の state の置き場所](s3-bucket_terraform-state.md)）
- push の権限: どのリポジトリの Actions がどの ECR のリポジトリへ push できるかは、[push 用の IAM ロール](iam-role_ecr-push.md) にある
- インフラ全体の設計: [インフラの全体像](README.md)

## 名前と設定

| 項目 | 内容 |
|---|---|
| 名前 | `fullstack-lab/nuxt`、`fullstack-lab/bff`、`fullstack-lab/api`、`fullstack-lab/authz`、`fullstack-lab/auth` |
| タグ | 上書き不可（`IMMUTABLE`） |
| 脆弱性の検査 | push 時に基本スキャン（無料の脆弱性検査）を行う |
| ライフサイクルポリシー | タグ付きの最新 5 個を残し、タグの無いイメージは 1 日で削除する。5 個残すのは、デプロイで直前のイメージに戻せれば足りるためである |

## 保存するデータ

- 保存するデータ: アプリのイメージである。個人情報は扱わない
- 秘密情報: イメージに含めない。方法は、[push 用のワークフローの「イメージの内容」](github-actions-workflow_push-image.md#イメージの内容) にある
- 保持と削除: ライフサイクルポリシーに任せる
- 容量: タグ付きのイメージは、ECR のリポジトリごとに最新 5 個までである

## 費用の見込み

- 費用は ECR の保存料だけで、月 1 ドル未満に収まる（[ロードマップの「フェーズ」](../../roadmap/README.md#フェーズ) の 3）
- 費用が月 10 ドルのコスト予算を超えそうになると、AWS Budgets がメールで通知する。通知の設定は、[architecture の「AWS アカウント」](../../architecture/README.md#aws-アカウント) にある
- 通知が出ても、課金は止まらない
- 通知を受けた開発者は、何が費用を出しているかを、マネジメントコンソールの Billing（請求と費用を表示する画面）で確かめ、不要なリソースを削除する
