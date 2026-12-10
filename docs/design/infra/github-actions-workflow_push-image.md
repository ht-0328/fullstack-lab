# push 用のワークフロー

この文書は、main のコミットのイメージをビルドして ECR に push する、Actions のワークフローを説明する。

- 定義: 領域の各リポジトリ（`web`、`api`、`authz`、`auth`）の `.github/workflows/push-image.yml`
- 処理の流れの図: [全体像の「イメージの push」](README.md#イメージの-push)
- インフラ全体の設計: [インフラの全体像](README.md)

## push するイメージ

| 領域のリポジトリ | push するイメージ |
|---|---|
| `web` | `nuxt`（`web/frontend/Dockerfile`）と `bff`（`web/bff/Dockerfile`） |
| `api` | `api` |
| `authz` | `authz` |
| `auth` | `auth` |

- push 先の設定は、[ECR のリポジトリ](ecr-repository_ecs-images.md) にある

## ワークフローの設定

| 項目 | 内容 |
|---|---|
| 起動 | `workflow_dispatch`（Actions の画面の「Run workflow」）だけ。main へのマージでは起動しない（理由は [全体像の「制約」](README.md#制約)） |
| 認証 | `aws-actions/configure-aws-credentials`（OIDC でロールに切り替える公式のアクション）で、Secret `AWS_ROLE_ARN` のロールに切り替える。認証情報は、ジョブごとに期限つきで発行される |
| アカウント ID の扱い | ワークフローは、アカウント ID をログのマスク（伏せ字にする文字列）に登録する。`aws-actions/configure-aws-credentials` の入力 `mask-aws-account-id` を使う |
| ビルド | 各 Dockerfile の `runtime` ステージをビルドする |
| タグ | コミットの SHA（40 文字）。どのコミットのイメージかを一意に示し、タグの上書き不可と両立させるためである |
| 同じタグの扱い | ワークフローは、`ecr:DescribeImages` で同じタグが ECR にあるかを確かめ、あれば push せずに成功で終わる |

- ロールの権限は、[push 用の IAM ロール](iam-role_ecr-push.md) にある
- AWS の API の呼び出しと ECR への push は、HTTPS で行う

## 性能と可用性

- 性能と可用性の目標値は置かない。push は、人が手で起動するたびに 1 回だけ動くためである
- ワークフローは、Gradle（ソースのコンパイルとテストをまとめて行うビルドツール）でのビルドを含むので、数分かかる

## GitHub の Secret

- 開発者は、領域の各リポジトリの Secret `AWS_ROLE_ARN` に、そのリポジトリ用のロールの ARN を設定する
- ARN は、アカウント ID を含む。Secret に置くのは、アカウント ID をワークフローのファイルに書かないためである

## イメージの内容

- イメージに秘密情報を含めない
- BFF のビルドで使う GitHub Packages の認証情報は、`web` の CI と同じく、build secret で渡す

## 失敗時の動作

どれも、アプリの利用者には影響しない。

| 条件 | 検知方法 | 動作 | 開発者の対応 |
|---|---|---|---|
| main 以外のブランチで push を起動した | `aws-actions/configure-aws-credentials` がロールへの切り替えで失敗する | ワークフローが失敗し、何も push しない | main を選んで起動し直す |
| `bff` のビルドで成果物（`api` / `authz` / `auth` のクライアント）を取得できない | `docker build` が依存の解決で失敗する | 何も push しない | `api` / `authz` / `auth` のクライアントが、GitHub Packages に publish 済みかを確かめる |

## 確認方法

どれも、開発者が手で確かめる。

| 対象 | 確認内容 |
|---|---|
| push | 開発者が main で「Run workflow」を押すと、コミットの SHA のタグで ECR にイメージが入る。同じコミットでもう一度押すと、push せずに成功する |
| ログ | ワークフローのログに、アカウント ID が出ていない |

- main 以外のブランチで失敗することの確認方法は、[push 用の IAM ロールの「確認方法」](iam-role_ecr-push.md#確認方法) にある
- このワークフローには、アプリのテスト（単体テスト、API のテストの Karate、画面のテストの Playwright、スモークテスト）で確かめる内容は無い。ワークフローは、アプリのコードを変更しないためである
