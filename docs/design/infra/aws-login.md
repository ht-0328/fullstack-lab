# AWS へのログイン

この文書は、開発者が手元から AWS を操作するためのログイン方法、認証情報の置き場所と期限、失敗時の動作を説明する。

- 処理の流れの図: [全体像の「手元からのログインと Terraform の実行」](README.md#手元からのログインと-terraform-の実行)
- `aws login` を使う方針と理由: [ADR-0005](../../adr/ADR-0005-infra-tools-container.md)
- インフラ全体の設計: [インフラの全体像](README.md)

## ログイン方法

- 開発者は、[道具のコンテナ](tools-container.md) の中で `aws login --remote` を実行する。`--remote` を付けるのは、コンテナの中にブラウザが無いためである
- 長期のアクセスキーは作らない
- サインインは、ホストのブラウザで行う。所要は数分である
- ログインするユーザーは、IAM のユーザー `Administrator`（AWS のすべての操作を許されたユーザー。[architecture の「AWS アカウント」](../../architecture/README.md#aws-アカウント)）である。Terraform も、このユーザーで実行する
- 手順の詳細は、[infra の README](../../../infra/README.md) にある

## 認証情報の置き場所と期限

- 置き場所: ホストの `~/.aws`。道具のコンテナが、ホストの `~/.aws` をマウントしているためである（[道具のコンテナの「コンテナの構成」](tools-container.md#コンテナの構成)）
- コンテナを出ても、イメージを作り直しても、ログインし直さなくてよい
- 期限: サインインから最大 12 時間。IAM のユーザーのセッションの長さで、AWS の仕様である
- 期限を過ぎたら、開発者がログインし直す
- `~/.aws` はコミットしない

## 失敗時の動作

どれも、アプリの利用者には影響しない。

| 条件 | 検知方法 | 動作 | 開発者の対応 |
|---|---|---|---|
| `aws login` の認証情報が期限切れ | 道具のコンテナの `aws` や `terraform` が認証エラーで止まる | 何も作らない | 道具のコンテナで `aws login --remote` を実行し、ログインし直す |
| Terraform が `aws login` の認証情報を読めない | `terraform plan` が `No valid credential sources found` で止まる | 何も作らない | 同じコンテナで `eval "$(aws configure export-credentials --format env)"` を実行し、期限つきの認証情報を環境変数に設定してから `terraform` を実行する |

Terraform が `aws login` の認証情報を読めるバージョンは、[Terraform の state の置き場所の「`aws login` の認証情報を読めるバージョン」](terraform-state-bucket.md#aws-login-の認証情報を読めるバージョン) にある。

## 確認方法

- 開発者が道具のコンテナで `aws sts get-caller-identity` を実行すると、`user/Administrator` で終わる ARN が返る
