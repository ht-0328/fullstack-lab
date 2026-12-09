# 領域をまたぐ仕組みの全体像

この文書は、1 つの領域に収まらない仕組み（ローカル環境の入口と認証、契約、テストと CI、文書の公開）の設計の全体像を説明する。領域は、独立したリポジトリで作るアプリの単位である（[用語](../../architecture/README.md#用語)）。

- ローカル環境: Docker Compose で動かす。定義は、集約リポジトリにある
- コンテナ同士のつながり: [architecture の「ローカル環境の構成図」](../../architecture/README.md#ローカル環境の構成図)
- 入口: Nginx。前段に認証を確かめさせてから、画面と BFF へ転送する
- 前段: oauth2-proxy。このアプリでは、ホストごとに 1 つ動かす（[仮定 2](../../architecture/README.md#仮定)）
- IdP: Keycloak。一般利用者用の realm `customer` と、社員用の realm `staff` を持つ
- realm の定義のファイル: realm `customer` は `auth` リポジトリに、realm `staff` は集約リポジトリに置く（[仮定 14](../../architecture/README.md#仮定)）
- 領域同士のつながり: 契約と、契約から生成して publish したクライアントだけでつながる（[仮定 10](../../architecture/README.md#仮定)）
- テストと CI: 集約リポジトリのスクリプトと CI が、全体を起動して確かめる
- 文書の公開: 集約リポジトリのワークフローが、`docs/` の文書と IF の文書を、公開用のリポジトリ fullstack-lab-docs に置く。fullstack-lab-docs が、サイトとして公開する

## 文書の一覧

### ローカル環境の入口と認証

| 文書 | 内容 |
|---|---|
| [入口（Nginx）のホストとパスの振り分け](nginx-routing.md) | ホストとパスごとの転送先 |
| [入口（Nginx）の認証の確認と転送するヘッダー](nginx-auth-headers.md) | 入口での認証の確認と、後段へ渡すヘッダー |
| [前段（oauth2-proxy）](oauth2-proxy.md) | ログイン、セッションの Cookie、トークンの更新、ログアウトでの前段の役割と設定 |
| [Keycloak のコンテナ](keycloak-container.md) | Keycloak の起動の設定と、呼び出しに使う URL |
| [Keycloak の realm `staff` の定義](keycloak-realm-staff.md) | 社員用の realm の定義 |
| [Docker Compose のサービス](compose-services.md) | Compose のサービスと、起動の順序 |

### 契約

| 文書 | 内容 |
|---|---|
| [契約からのコード生成](code-generation.md) | 契約からの生成物と、その出力先 |
| [生成コードの検査（`check-generated`）](check-generated.md) | 生成コードの生成し忘れと手直しを検出する検査 |
| [生成クライアントの publish と取得](client-distribution.md) | クライアントの publish 先と、BFF からの取得 |
| [契約のバージョンと変更の順序](contract-versioning.md) | 契約の変更で上げるバージョンと、リポジトリを進める順序 |
| [Swagger UI](swagger-ui.md) | ローカル環境で、契約をブラウザで表示する設定 |

### テストと CI

| 文書 | 内容 |
|---|---|
| [スモークテスト（`scripts/smoke-test.sh`）](smoke-test.md) | スモークテストの確認内容 |
| [テストを実行するスクリプト](test-scripts.md) | 単体テスト、Karate、Playwright を実行するスクリプト |
| [集約リポジトリの CI](ci.md) | 集約リポジトリの CI の実行内容 |

### 文書の公開

| 文書 | 内容 |
|---|---|
| [文書のサイト（fullstack-lab-docs）](docs-site.md) | 集約リポジトリの `docs/` の文書と IF の文書を公開するサイトと、公開用のリポジトリ |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。入口、前段、IdP、JWT、BFF、契約、提供側と利用側、publish、領域、集約リポジトリ、ホストなどは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| Docker Compose（Compose） | 複数のコンテナを 1 つの定義ファイルからまとめて起動するツール |
| Nginx | リクエストを受けて後ろのサービスへ転送するプロキシ。ローカル環境の入口に使う |
| 後段 | 入口がリクエストを転送する先のサービス。Nuxt、BFF、Swagger UI のどれかである |
| ALB、ALB の認証アクション | ALB は AWS のロードバランサー。認証アクションは、ALB が転送の前に IdP でログインさせる機能 |
| oauth2-proxy | OpenID Connect のログインを代行するプロキシ。ローカル環境の前段に使う |
| OpenID Connect | IdP がトークンで利用者の情報を渡す仕組み（architecture の「用語」の OIDC） |
| Keycloak | IdP として動かす製品 |
| Admin API | Keycloak のユーザーと設定を HTTP で操作する、Keycloak の管理用の API |
| realm | Keycloak の中で、Keycloak のユーザーとクライアントをまとめる区画 |
| Okta | 社員のログインに使う IdP の製品。ローカルでは動かせないので、Keycloak の realm `staff` で代える |
| 認可コードフロー | IdP がログインのあとにブラウザへ認可コード（1 回だけ使える短い文字列）を返し、前段がそれをトークンと交換するログインの手順 |
| PKCE | 認可コードを横取りされても使えなくする仕組み |
| クレーム | JWT に含まれる項目 |
| Nuxt | 画面を作るフレームワーク。サーバー側で HTML を作る描画（SSR）も行う |
| Swagger UI | 契約をブラウザで読む画面。ローカル環境のものは BFF の契約にあるエンドポイントを画面から実行でき、文書のサイトのものは読むだけである |
| Maven リポジトリ | Java と Kotlin のライブラリを配布する形式の成果物リポジトリ |
| Reposilite | Compose の中で動く Maven リポジトリ |
| GitHub Packages | GitHub の成果物リポジトリ |
| CodeArtifact | AWS の成果物リポジトリのサービス |
| Gradle | Java と Kotlin のビルドツール |
| build secret | Docker のビルドの間だけ渡し、イメージに残さない値 |
| IF | インターフェース。API のリクエストとレスポンスの形式 |
| GitHub Pages | GitHub が、リポジトリから静的なサイトを配信する機能 |
| Zensical | Markdown の文書から、静的なサイトを作るツール |
| DTO | API でやり取りするデータの型を表すクラス |
| OpenAPI Generator | 契約から Kotlin のインターフェース、DTO、クライアントを生成するツール |
| `openapi-typescript` | 契約から TypeScript の型を生成するツール |
| Jackson | Kotlin と Java で JSON を読み書きするライブラリ |
| PostgreSQL | API がタスクを保存する DB の製品 |
| WireMock | HTTP のレスポンスを定義して返すスタブサーバー。API が呼ぶ外部サービス（日付が営業日か祝日かを返すカレンダー API。[仮定 9](../../architecture/README.md#仮定)）の代わりに使う |
| Problem Details | RFC 9457 が決める、エラーの内容を JSON で返す標準の形式（`application/problem+json`） |
| Karate | API を HTTP で呼んで確かめるテスト |
| Playwright | ブラウザを操作して画面を確かめるテスト |

## 処理の流れ

図には、誰が誰をどの順に呼ぶか、パス、ステータスコード、主な分岐を描く。値と理由は、個別の文書にある。

### ログイン

- 図は、[architecture の「ログインの流れ」](../../architecture/README.md#ログインの流れ) にある。未ログインのブラウザが `/` を開いてから HTML を受け取るまでを、ブラウザ、入口、前段、IdP、Nuxt、BFF のやり取りで描いている
- 前段の役割と設定は、[前段（oauth2-proxy）](oauth2-proxy.md) にある

### 認証の確認と後段への転送

認証が要るパスへのリクエストを、入口が前段に確かめてから、後段へ転送するまでの流れ。

```mermaid
sequenceDiagram
  participant B as ブラウザ
  participant N as 入口（Nginx）
  participant P as 前段（oauth2-proxy）
  participant U as 後段
  B->>N: リクエスト（セッションの Cookie）
  N->>P: auth_request /oauth2/auth
  alt セッションの Cookie が有効
    P-->>N: 202 と、利用者の ID とアクセストークン
    N->>U: リクエストと、アクセストークン、利用者の ID、リクエスト ID のヘッダー
    U-->>N: レスポンス
    N-->>B: レスポンス
  else セッションの Cookie が無効
    P-->>N: 401
    N-->>B: パスごとのレスポンス（401 か 302）
  end
```

渡すヘッダーは [入口（Nginx）の認証の確認と転送するヘッダー](nginx-auth-headers.md) に、パスごとのレスポンスは [入口（Nginx）のホストとパスの振り分け](nginx-routing.md) にある。

### 契約の変更

開発者が契約を変更してから、利用側と集約リポジトリが取り込むまでの流れ。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant P as 提供側のリポジトリ
  participant M as Maven リポジトリ
  participant U as 利用側（web）
  participant A as 集約リポジトリ
  D->>P: PR（バージョンを上げ、生成し直して実装）
  P->>P: main に取り込む
  P->>M: CI がクライアントを publish する
  D->>U: PR（クライアントのバージョンを上げて実装）
  U->>M: CI が新しいバージョンのクライアントを取得する
  D->>A: PR（サブモジュールの参照を進める）
```

バージョンと各段階の変更箇所は [契約のバージョンと変更の順序](contract-versioning.md) に、publish と取得の仕組みは [生成クライアントの publish と取得](client-distribution.md) にある。

### 文書のサイトの公開

開発者が集約リポジトリの main に PR をマージしてから、サイトが公開されるまでの流れ。

```mermaid
sequenceDiagram
  participant D as 開発者
  participant A as 集約リポジトリのワークフロー
  participant R as fullstack-lab-docs
  participant W as fullstack-lab-docs のワークフロー
  participant P as GitHub Pages
  D->>A: PR をマージする（main への push で起動する）
  A->>A: サイトのソースを作り、ビルドしてリンクを確かめる
  A->>R: main を上書きして push する
  R->>W: push で起動する
  W->>W: Zensical でビルドする
  W->>P: 公開する
```

サイトのソース（fullstack-lab-docs の main に置く内容）と、各ワークフローの設定は、[文書のサイト（fullstack-lab-docs）](docs-site.md) にある。

## 関連

- 構成図、ログインの流れの図、リポジトリの分け方、用語: [architecture](../../architecture/README.md)
- ほかのフォルダの全体像: [BFF と画面](../web/README.md)、[API](../api/README.md)、[認可 API](../authz/README.md)、[認証 API](../auth/README.md)、[インフラ](../infra/README.md)
- 方針と理由: [ADR-0001](../../adr/ADR-0001-nuxt-generates-types-only.md)、[ADR-0002](../../adr/ADR-0002-distribute-clients-as-artifacts.md)、[ADR-0003](../../adr/ADR-0003-commit-generated-code.md)
