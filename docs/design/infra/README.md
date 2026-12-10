# インフラ（AWS）の全体像

この文書は、infra の作業で作るもの（AWS のリソース、道具のコンテナ、GitHub Actions のワークフロー）の設計の全体像を説明する。

- リポジトリ: AWS のインフラのリポジトリ [fullstack-lab-infra](https://github.com/ht-0328/fullstack-lab-infra)。集約リポジトリの `infra/` に submodule として入る
- アプリを動かす構成: アプリを AWS で動かす構成は、[architecture の「AWS 環境の構成図（予定）」](../../architecture/README.md#aws-環境の構成図予定) にある
- 範囲: architecture の構成図のものを動かす前の準備。道具のコンテナ、Terraform の state の置き場所、ECR のリポジトリ、Actions が ECR へイメージを push する仕組み。[ロードマップの「フェーズ」](../../roadmap/README.md#フェーズ) の 3 に当たる
- 準備を先に作る理由: このアプリでは、ECS が、動かすコンテナのイメージを ECR から取得する
- 対象外: architecture の構成図の中の VPC、ALB、ECS、RDS
- 前提: AWS アカウントが、[architecture の「AWS アカウント」](../../architecture/README.md#aws-アカウント) に書いた状態である
- 認証: 手元は `aws login` で、Actions は OIDC で認証する。長期のアクセスキーは作らない（[制約](#制約)）
- 手元でログインするユーザー: IAM のユーザー `Administrator`（[architecture の「AWS アカウント」](../../architecture/README.md#aws-アカウント)）。Terraform も、このユーザーで実行する
- 道具をコンテナで動かす方針と理由: [ADR-0005](../../adr/ADR-0005-infra-tools-container.md)
- CI: [infra リポジトリの CI](github-actions-workflow_infra-ci.md)
- 作業の進み具合: issue [#13](https://github.com/ht-0328/fullstack-lab/issues/13) にある。このフォルダの文書には、作成後の構成を書く

## 文書の一覧

| 文書 | 内容 |
|---|---|
| [道具のコンテナ](docker-container_infra-tools.md) | 手元で AWS CLI と Terraform を実行するコンテナの構成 |
| [Terraform の state の置き場所](s3-bucket_terraform-state.md) | state を置く S3 バケットと、Terraform のディレクトリ `infra/bootstrap` と `infra/shared` の state の設定 |
| [ECR のリポジトリ](ecr-repository_ecs-images.md) | イメージを置く ECR のリポジトリの名前と設定、費用の見込み |
| [GitHub Actions 用の OIDC プロバイダー](iam-oidc-provider_github-actions.md) | AWS が GitHub の ID トークンを信用するための登録 |
| [push 用の IAM ロール](iam-role_ecr-push.md) | Actions が切り替える IAM ロールと、その権限の範囲 |
| [push 用のワークフロー](github-actions-workflow_push-image.md) | イメージを push するワークフローの設定と、GitHub の Secret |
| [infra リポジトリの CI](github-actions-workflow_infra-ci.md) | `infra` リポジトリの CI の確認内容 |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。手元、ホスト、IAM、IAM ロール、ECR、S3、ARN、state、領域、集約リポジトリ、publish などは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| Terraform | AWS の構成をコードで書いて作る道具 |
| AWS プロバイダー | Terraform が AWS を操作するための部品 |
| S3 backend | Terraform の state を S3 に置く設定 |
| ロック | 2 つの Terraform が同時に state を書き換えないようにする仕組み |
| `terraform plan`、`terraform apply` | `plan` は、Terraform のコードと AWS にあるリソースの差分を表示するコマンド。`apply` は、その差分を AWS に反映するコマンド |
| AWS CLI | AWS をコマンドで操作する公式の道具 |
| 道具のコンテナ | AWS CLI と Terraform を入れたコンテナ |
| `aws login` | マネジメントコンソールと同じ ID とパスワードで、期限つきの認証情報を取得するコマンド |
| マネジメントコンソール | AWS の Web 画面 |
| 長期のアクセスキー | 期限の無い認証情報 |
| Actions | GitHub Actions。このフォルダでは、イメージを push するワークフローと、`infra` リポジトリの CI を動かす |
| OIDC | architecture の「用語」にある 2 つの用途のうち、このフォルダでは、Actions が GitHub の発行したトークンで AWS の期限つきの認証情報を取得する用途を指す |
| ID トークン | GitHub が Actions のジョブに発行する、どのリポジトリのどのブランチのジョブかを示すトークン |
| オーディエンス | トークンの宛先。JWT の `aud` |
| OIDC プロバイダー | AWS が GitHub の ID トークンの署名を信用するための登録 |
| AWS STS | 期限つきの認証情報を発行するサービス |
| ロールへの切り替え | architecture の「用語」の「IAM ロールを引き受ける」と同じ操作。Actions が、IAM ロールの権限を期限つきの認証情報で使えるようになる |
| 信頼ポリシー | 誰が IAM ロールに切り替えてよいかを決めるポリシー |
| 許可のポリシー | IAM ロールで何をしてよいかを決めるポリシー |
| SSE-S3 | S3 が管理する鍵でファイルを暗号化する設定 |
| CloudTrail | AWS の操作の記録を残すサービス |
| AWS Budgets | 予算を超えそうなときに通知するサービス |
| build secret | ビルドの間だけ渡し、イメージに残さない値 |
| GitHub の Secret | GitHub のリポジトリの設定に置き、ワークフローから名前で読む秘密の値 |
| ランナー | Actions のジョブを実行するマシン |
| GitHub Packages | CI で成果物（契約から生成したクライアントのライブラリ）を置いている Maven リポジトリ |
| VPC、ALB、ECS、RDS | VPC は AWS 上の専用ネットワーク、ALB は AWS のロードバランサー、ECS は AWS のコンテナ実行サービス、RDS は AWS のマネージドのデータベース。このフォルダでは扱わない |

## 構成図

開発者が道具のコンテナから Terraform で作るリソースと、領域の各リポジトリの Actions が ECR へ push する経路の図。Actions は、そのリポジトリ専用の IAM ロールに切り替えて、自分のイメージだけを push する。

![インフラの構成図。開発者は道具のコンテナから S3 の state を読み書きし、OIDC プロバイダー、IAM ロール、ECR を作る。Actions は AWS STS から期限つきの認証情報を受け取り、ECR へ push する](images/infra-architecture.svg)

## 処理の流れ

図には、開発者の操作ごとに、誰が誰をどの順に呼ぶかと、主な分岐を描く。値と理由は、個別の文書にある。

### 手元からのログインと Terraform の実行

開発者が道具のコンテナでログインし、Terraform を実行するまでの流れ。ログインの手順は [infra の README の「AWS へのログイン」](../../../infra/README.md#aws-へのログイン) に、state の置き場所を作成する順序は [Terraform の state の置き場所](s3-bucket_terraform-state.md) にある。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant T as 道具のコンテナ
  participant W as ホストのブラウザ
  participant A as AWS
  participant S as S3（state）
  D->>T: aws login --remote
  T-->>D: サインイン用の URL
  D->>W: URL を開く
  W->>A: Administrator でサインイン
  A-->>W: コード
  D->>T: コードを貼る
  A-->>T: 期限つきの認証情報
  T->>T: 認証情報をホストに残す
  D->>T: terraform を実行する
  T->>S: state を読み書き
  T->>A: 期限つきの認証情報でリソースを作る
```

### イメージの push

開発者がワークフローを起動してから、イメージが ECR に入るまでの流れ。ワークフローの設定は [push 用のワークフロー](github-actions-workflow_push-image.md) に、ロールが許可する範囲は [push 用の IAM ロール](iam-role_ecr-push.md) にある。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant G as Actions
  participant S as AWS STS
  participant E as ECR
  D->>G: main を選んで Run workflow を押す
  G->>S: GitHub の ID トークンで、push 用のロールへの切り替えを求める
  alt main 以外のブランチ
    S-->>G: 切り替えを拒否
    G-->>D: ワークフローが失敗
  else main
    S-->>G: 期限つきの認証情報
    G->>E: 同じタグがあるかを確かめる
    alt 同じタグがある
      G-->>D: push せずに成功
    else 同じタグが無い
      G->>E: ビルドしたイメージを、コミットの SHA のタグで push
      G-->>D: 成功
    end
  end
```

## 制約

このフォルダの文書すべてが従う、このアプリの制約。

| 制約 | 根拠 |
|---|---|
| 長期のアクセスキーを作らない。Actions は OIDC で、手元は `aws login` で認証する | 漏れても期限で使えなくなる認証情報だけを使うためである。`aws login` の扱いは [ADR-0005](../../adr/ADR-0005-infra-tools-container.md) にある |
| AWS CLI と Terraform は、ホストに入れず、道具のコンテナで動かす | 人ごとのバージョンのずれを防ぎ、ホストには Docker と git だけを置くためである（[ADR-0005](../../adr/ADR-0005-infra-tools-container.md)） |
| AWS のアカウント ID を、公開のリポジトリ、Actions のログ、文書に出さない | 集約リポジトリ、`infra` リポジトリ、領域の各リポジトリ、図解のリポジトリ（人が読む図解の HTML を置く `references/architecture-notes`）と、Actions のログは公開されている。アカウント ID だけで侵入はされないが、狙う相手を絞る手がかりになるためである |
| イメージの push は、main へのマージで自動では行わず、人が Actions を手動で起動して行う | 業務環境では、人が Actions を手動で起動して push していたためである（[architecture の「業務環境について聞いている事実」](../../architecture/README.md#業務環境について聞いている事実)） |

## 関連

- 構成全体と用語: [architecture](../../architecture/README.md)
- 道具をコンテナで動かす方針と理由: [ADR-0005](../../adr/ADR-0005-infra-tools-container.md)
- 道具のコンテナの使い方の手順: [infra の README](../../../infra/README.md)
