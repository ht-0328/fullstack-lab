# fullstack-lab

認証と認可、OpenAPI、複数のリポジトリの連携を学ぶための、タスク管理アプリです。業務環境（作成者が以前いた職場）に近い構成を、Docker Compose で動かせます。

- アプリの機能: タスクの登録、一覧、詳細、完了。会員登録、パスワード変更
- 利用者: 一般利用者（自分のタスクだけを扱える）と、社員（ロールに応じて、全員のタスクを扱える）
- 画面: Nuxt
- サーバー側: BFF、API、認可 API、認証 API（どれも Kotlin と Spring Boot）
- DB: PostgreSQL
- 入口: Nginx
- ログイン: Keycloak と oauth2-proxy
- 外部 API: カレンダー API（実物は無く、WireMock が代わりにレスポンスを返す）
- 実行環境: ローカルの Docker Compose。AWS で動かす計画は [docs/roadmap/](docs/roadmap/README.md) にある

```
ブラウザ ─▶ Nginx ─┬─ ログインの確認 ─▶ oauth2-proxy ─▶ Keycloak（ログイン画面）
                   ├─▶ 画面 ────────┐
                   │                ▼
                   ├─ /bff/* ────▶ BFF ─┬─▶ 認可 API
                   │                    ├─▶ 認証 API ─▶ Keycloak
                   │                    └─▶ API ─┬─▶ PostgreSQL
                   │                             └─▶ WireMock
                   └─ /swagger/ ─▶ Swagger UI
```

図に無いものが 1 つあります。Reposilite（Maven リポジトリ。Java と Kotlin のライブラリの置き場）です。API、認可 API、認証 API が API クライアントを publish（登録）し、BFF がそこから取得します。

## 文書

| 知りたいこと | 文書 |
|---|---|
| ここの文書をブラウザで読む | [文書のサイト](https://ht-0328.github.io/fullstack-lab-docs/)、[Swagger UI](https://ht-0328.github.io/fullstack-lab-docs/swagger/) |
| 構成、各サービスの役割、リクエストの流れ、用語 | [docs/architecture/](docs/architecture/README.md) |
| 作るものごとの設計 | [docs/design/](docs/design/README.md) |
| API の IF（エンドポイント、リクエスト、レスポンス。OpenAPI の仕様から生成） | [API](https://ht-0328.github.io/fullstack-lab-docs/reference/api/)、[認可 API](https://ht-0328.github.io/fullstack-lab-docs/reference/authz/)、[認証 API](https://ht-0328.github.io/fullstack-lab-docs/reference/auth/)、[BFF](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/) |
| 方針と、その理由 | [docs/adr/](docs/adr/README.md) |
| AWS と CI/CD の計画、費用の見込み | [docs/roadmap/](docs/roadmap/README.md) |
| 文書の種類、置き場所、書き方の決まり | [docs/](docs/README.md) |
| AI エージェント向けのルールとスキル | [AGENTS.md](AGENTS.md)、[.agents/](.agents/README.md) |

## リポジトリ構成

- このリポジトリは、集約用です。各リポジトリを git submodule として参照します。
- リポジトリ同士は、ソースを共有しません。OpenAPI の仕様と、publish されたライブラリだけでつながります。
- 業務環境に合わせて、この分け方にしています。

| リポジトリ | サブモジュールの場所 | 内容 |
|---|---|---|
| [fullstack-lab](https://github.com/ht-0328/fullstack-lab)（ここ） | — | Compose、Nginx、Keycloak の realm `staff`、文書、スクリプト |
| [fullstack-lab-web](https://github.com/ht-0328/fullstack-lab-web) | `web/` | 画面と BFF |
| [fullstack-lab-api](https://github.com/ht-0328/fullstack-lab-api) | `api/` | タスクのデータを管理する API |
| [fullstack-lab-authz](https://github.com/ht-0328/fullstack-lab-authz) | `authz/` | 認可 API。操作を許可するかどうかを判定する |
| [fullstack-lab-auth](https://github.com/ht-0328/fullstack-lab-auth) | `auth/` | 認証 API。一般利用者のアカウントを管理する。Keycloak の realm `customer` の定義 |
| [fullstack-lab-infra](https://github.com/ht-0328/fullstack-lab-infra) | `infra/` | AWS のインフラ |
| [fullstack-lab-architecture-notes](https://github.com/ht-0328/fullstack-lab-architecture-notes) | `references/architecture-notes/` | 仕組みの図解（人が読む HTML） |
| [fullstack-lab-docs](https://github.com/ht-0328/fullstack-lab-docs) | —（サブモジュールではない） | 文書のサイト。`docs/` の複製と、仕様から生成した IF の文書を置き、GitHub Pages に公開する。中身は、このリポジトリの GitHub Actions が作る |

各リポジトリの詳細は、それぞれの README にあります。

## フォルダ構成

```
fullstack-lab/
├── compose.yaml          # ローカル環境の定義
├── .env.example          # 環境変数の雛形（.env は git に入れない）
├── nginx/                # Nginx の設定
├── keycloak/import/      # Keycloak の realm staff の定義
├── scripts/              # 生成、publish、テストのスクリプト
├── docs/                 # 文書
├── docs-site/            # 文書のサイトの設定とテンプレート
├── AGENTS.md、CLAUDE.md  # AI エージェント向けのルール
├── .agents/、.claude/    # AI エージェント向けのスキルとエージェントの定義
├── .github/              # PR と issue のテンプレート、CI
├── web/、api/、authz/、auth/、infra/   # サブモジュール
└── references/architecture-notes/     # サブモジュール（図解）
```

## 必要なもの

- Docker Engine 24 以上
- Docker Compose v2.20 以上
- `git`、`curl`

JDK、Node.js、Gradle は要りません。ビルド、生成、テスト、publish は、すべてコンテナの中で行います。

## 起動

1. リポジトリを取得します。

   ```bash
   git clone --recurse-submodules https://github.com/ht-0328/fullstack-lab.git
   cd fullstack-lab
   ```

2. 環境変数のファイルを作ります。`.env` は git に入れません。

   ```bash
   cp .env.example .env
   ```

3. API クライアントを publish します。

   ```bash
   ./scripts/publish-clients.sh
   ```

4. 全サービスを起動します。

   ```bash
   docker compose up -d --build --wait
   ```

- **3 が要る理由**: BFF は、API、認可 API、認証 API のソースを参照しません。publish された API クライアントを取得してビルドします。
- **3 の繰り返し**: 同じバージョンが publish 済みなら、何もしません。
- **clone 済みでサブモジュールが空**: `git submodule update --init --recursive` で取得します。
- **初回の所要時間**: イメージのビルドに数分かかります。

## URL とログイン

| URL | 内容 | ログイン |
|---|---|---|
| http://localhost:8080 | 一般利用者向けの画面 | `alice`、`bob` |
| http://admin.localhost:8080 | 社員向けの画面 | `carol`（ロール `task-viewer`。閲覧だけ）、`dave`（ロール `task-admin`。登録と完了もできる） |
| http://localhost:8080/swagger/ | Swagger UI（4 つの OpenAPI の仕様を表示する。ログインが必要） | 上のどれか |
| http://localhost:8180 | Keycloak の管理コンソール | `.env` の `KEYCLOAK_ADMIN_USER`、`KEYCLOAK_ADMIN_PASSWORD` |
| http://localhost:8081 | Reposilite（publish 済みのライブラリの一覧） | 不要 |

- テストユーザーのパスワードは、`.env` の `LOCAL_TEST_USER_PASSWORD` です。
- `admin.localhost` は、Chrome、Firefox、Edge、curl では、設定なしで 127.0.0.1 になります。
- ならない環境では、hosts ファイルに `127.0.0.1 admin.localhost` を足します。

## 動作確認

1. http://localhost:8080 を開きます。Keycloak のログイン画面に移るので、`alice` でログインします。
2. 一覧画面で「＋ タスクを登録」を押します。
3. 期限日を入れて登録します。詳細画面に移ります。
4. 詳細画面の「期限日の補足（外部サービス）」が、期限日によって変わることを確かめます。
5. 別のブラウザ（またはシークレットウィンドウ）で、認可の違いを確かめます。
   - `bob`: alice のタスクは一覧に出ません。詳細の URL を直接開いても「見つかりません」になります。
   - `carol`（http://admin.localhost:8080）: 全員のタスクが見えます。登録ボタンは出ません。
   - `dave`（http://admin.localhost:8080）: 登録もできます。
6. http://localhost:8080/swagger/ で BFF の仕様を開き、「Try it out」で `/bff/me` を呼びます。
7. 右上の「ログアウト」を押します。Keycloak のセッションも終わり、ログイン画面に戻ります。
8. http://localhost:8080/signup を開きます。ログインせずに開けるページです。会員登録すると、そのメールアドレスでログインできます。
9. ログイン後、右上の「パスワード変更」でパスワードを変えます。社員には、このリンクは出ません。

次の表は、手順 4 の期限日と表示の対応です。

| 期限日 | WireMock のレスポンス | 画面の表示 |
|---|---|---|
| 2026-11-03、2026-11-23 | 祝日 | 休日（文化の日 など） |
| 2099-12-31 | 500 エラー | 現在取得できません |
| 2099-01-01 | 5 秒遅れてレスポンスを返す（API は 3 秒で待つのをやめる） | 現在取得できません |
| 上のどれでもない日 | 営業日 | 営業日 |
| 期限日なし | 呼び出さない | 期限日なし |

## テスト

| コマンド | 種類 | 確認内容 |
|---|---|---|
| `./scripts/unit-test.sh` | 単体テストと型チェック | 各サービスの処理。画面の型。生成したコードが仕様と一致すること |
| `./scripts/smoke-test.sh` | スモークテスト | curl で Nginx にリクエストし、主要な経路が動くこと（ログイン、認可、タスクの操作、会員登録、ログアウト） |
| `./scripts/api-test.sh` | API テスト | API、認可 API、認証 API が、仕様どおりのレスポンスを返すこと |
| `./scripts/e2e-test.sh` | E2E テスト | ブラウザで画面を操作し、ログインからタスクの操作までが動くこと |
| `python3 scripts/doc-lint.py` | 文書の形式の検査 | `docs/` の文書の形式（先頭の表、リンク、段落の文数、用語） |
| `./scripts/build-docs-site.sh <出力先>`、`./scripts/check-docs-site.sh <出力先>` | 文書のサイトの確認 | 文書のサイトがビルドでき、リンク切れが無いこと |

- **前提**: スモークテスト、API テスト、E2E テストは、起動中の環境に対して実行します。単体テストは、先に `./scripts/publish-clients.sh` を実行しておきます。
- **ツール**: API テストは Karate（HTTP の API をテストするツール）、E2E テストは Playwright（ブラウザを自動で操作するテストツール）です。
- **ホストに要るもの**: Docker だけです。JDK、Node.js、ブラウザは要りません。
- **各テストの中身**: それぞれのリポジトリの README にあります。

## ログとデータの確認

```bash
docker compose ps                                   # 各サービスの状態
docker compose logs -f bff auth authz api           # ログ。[requestId=...] で、サービスをまたいで追える
docker compose logs authz | grep decision           # 認可の判定結果と理由
curl -si localhost:8080/bff/tasks | grep -i x-request-id   # リクエスト ID
docker compose exec db psql -U fullstack_lab -d fullstack_lab -c 'select * from tasks'   # tasks テーブル
docker compose exec db psql -U fullstack_lab -d fullstack_lab -c 'select version, description, success from flyway_schema_history'   # マイグレーションの履歴
docker compose exec wiremock curl -s localhost:8080/__admin/requests   # API から WireMock に届いたリクエスト
curl -s localhost:8081/api/maven/details/releases/com/example/fullstacklab   # publish 済みのライブラリ
```

`psql` のユーザー名と DB 名は、`.env` の値に合わせます。

## 停止

```bash
docker compose down        # 停止する。DB と Reposilite のデータは残る
docker compose down -v     # データも消す。次は publish からやり直す
```

## 認証と認可

| 利用者 | ホスト | IdP（ローカル） | IdP（AWS の想定） | 認可 |
|---|---|---|---|---|
| 一般利用者 | `localhost` | Keycloak の realm `customer` | Keycloak | 自分のタスクだけ |
| 社員 | `admin.localhost` | Keycloak の realm `staff` | Okta | ロールによる |

IdP は、ログインを受け付けて、トークンを発行するサービスです。リクエストは、次の順に処理されます。

1. Nginx が、oauth2-proxy にログイン済みかを確認させます。AWS では、ALB が担当する想定です。
2. ログイン済みなら、Nginx は、IdP が発行したトークン（JWT）をヘッダーに付けて、BFF へ渡します。
3. BFF が、JWT を検証します。
4. BFF が、操作の前に、認可 API に許可を問い合わせます。
5. 許可されたら、BFF が API を呼びます。

- 会員登録の画面と API だけは、ログインなしで通します（[public-locations.conf](nginx/snippets/public-locations.conf)）。
- 一般利用者のアカウントは、認証 API が Keycloak に作ります。
- 詳細は [docs/architecture/ の「認証と認可」](docs/architecture/README.md#認証と認可) にあります。

## OpenAPI の仕様と生成コード

- リポジトリ同士の境界は、OpenAPI の仕様で決めます。fullstack-lab では、この仕様を「契約」とも呼びます。
- 仕様から、呼ばれる側と呼ぶ側の、両方のコードを生成します。
- 生成したコードは git に入れます。手では直しません（[ADR-0003](docs/adr/ADR-0003-commit-generated-code.md)）。
- 仕様を直したら、`./scripts/generate.sh` で生成し直します。生成したコードも、同じコミットに含めます。
- 生成し忘れと手での修正は、`./scripts/unit-test.sh` が見つけます。
- IF の文書は、GitHub Actions が仕様から生成し、公開用のリポジトリ [fullstack-lab-docs](https://github.com/ht-0328/fullstack-lab-docs) に置きます。
- 変更の手順は、各リポジトリの README にあります。詳細は [docs/architecture/ の「契約（OpenAPI）とリポジトリの分割」](docs/architecture/README.md#契約openapiとリポジトリの分割) にあります。

| 仕様 | 呼ばれる側 | 呼ぶ側 |
|---|---|---|
| `web/openapi/bff.yaml` | BFF | 画面 |
| `api/openapi/api.yaml` | API | BFF（`api-client` を使う） |
| `authz/openapi/authz.yaml` | 認可 API | BFF（`authz-client` を使う） |
| `auth/openapi/auth.yaml` | 認証 API | BFF（`auth-client` を使う） |

## 環境変数

`.env` に書く変数は、次のとおりです。

| 変数 | 使用箇所 | 説明 |
|---|---|---|
| `NGINX_HOST_PORT` | nginx | ホストに公開するポート |
| `KEYCLOAK_HOST_PORT` | keycloak | ログイン画面と管理コンソールのポート |
| `KEYCLOAK_ADMIN_USER`、`KEYCLOAK_ADMIN_PASSWORD` | keycloak | 管理コンソールの管理者 |
| `LOCAL_TEST_USER_PASSWORD` | keycloak | テストユーザー共通のパスワード |
| `CUSTOMER_CLIENT_SECRET`、`STAFF_CLIENT_SECRET` | keycloak、oauth2-proxy | ログインに使うクライアントのシークレット |
| `AUTH_API_CLIENT_SECRET` | keycloak、auth | 認証 API が Keycloak の Admin API を呼ぶクライアントのシークレット |
| `OAUTH2_PROXY_COOKIE_SECRET` | oauth2-proxy | セッション Cookie の暗号化キー |
| `REPOSILITE_HOST_PORT` | reposilite | Maven リポジトリのポート |
| `MAVEN_REPO_USER`、`MAVEN_REPO_PASSWORD` | reposilite、publish | publish 用の資格情報。取得は、資格情報なしでできる |
| `POSTGRES_DB`、`POSTGRES_USER`、`POSTGRES_PASSWORD` | db、api | DB の接続情報 |
| `EXTERNAL_CALENDAR_API_KEY` | api | 外部 API のキー。ローカルではダミーの値 |

- サービス同士の URL は、秘密情報ではないので、`compose.yaml` に直接書いています。
- 秘密情報には、既定値がありません。設定し忘れると、起動時に失敗します。

## 開発の流れ

1. 集約リポジトリに issue を起票します。
2. [docs/design/](docs/design/README.md) の設計の文書を、変更後の作りに直します。
3. 文書に沿って実装します。
4. 各リポジトリでブランチを切り、PR を出します。main には直接 push できません。
5. CI が通ったら、main にマージします。
6. サブモジュールを変えたら、このリポジトリで、参照先のコミットを進める PR を出します。

- PR の本文は、[.github/pull_request_template.md](.github/pull_request_template.md) に沿って書きます。
- AI に任せるときのスキルとエージェントは、[AGENTS.md](AGENTS.md) にあります。

次の表は、リポジトリごとの CI の動きです。

| リポジトリ | PR で実行 | main へのマージで実行 |
|---|---|---|
| `api`、`authz`、`auth` | 単体テスト、API テスト | 同じテストと、API クライアントの publish（GitHub Packages へ） |
| `web` | 画面の型チェック、BFF の単体テスト | 同じ |
| `infra` | 道具のコンテナのイメージの作成、Terraform の書式と構文 | 同じ |
| `fullstack-lab` | 全サービスを起動して、スモークテスト、API テスト、E2E テスト | 同じ |

## バージョンと選定理由

| 技術 | バージョン | 理由 |
|---|---|---|
| Spring Boot | 4.1.1 | 3.5 系は OSS サポートが 2026-06 に終了している。4.1 系で 2 週間以上経った最新のパッチ版 |
| Kotlin | 2.3.21 | Spring Boot 4.1 が管理するバージョン |
| Java | 21（Temurin） | LTS。Spring Boot 4 と Kotlin 2.3 の両方が対応している |
| Gradle | 9.8.1 | Spring Boot 4 が対応する 9 系で、2 週間以上経った最新のパッチ版 |
| openapi-generator | 7.26.0 | `useSpringBoot4` と `useJackson3` に対応した版。Spring Boot 4 での生成とコンパイルを確かめた |
| Nuxt | 4.6.1 | 4 系で 2 週間以上経った最新のパッチ版 |
| Node.js | 24（Alpine） | Active LTS。Nuxt 4.6 の要件（^24.15）を満たす |
| TypeScript、vue-tsc | 5.9.3、3.3.13 | `openapi-typescript` 7.13 が TypeScript 5 系を要求する。そのため、6 系ではなく 5 系の最終版にした |
| openapi-typescript、openapi-fetch | 7.13.0、0.17.0 | 型だけを生成し、HTTP の呼び出しは fetch に任せる組み合わせ |
| PostgreSQL | 17（Alpine） | 安定して長く使われている系列。RDS でも使える |
| Nginx | 1.30（Alpine） | stable 系列 |
| WireMock | 3.13.2 | 3 系の最新の安定版 |
| Keycloak | 26.7.5 | 26.7 系の最終パッチ版。26.8 系の最新パッチは、公開から 2 週間未満だったので見送った |
| oauth2-proxy | v7.15.5（Alpine） | 最新の安定版。ヘルスチェックで wget を使うので、Alpine 版にした |
| Reposilite | 3.6.3 | 軽量な Maven リポジトリ。3.6.4 以降は、公開から 2 週間未満だったので見送った |
| Swagger UI | v5.33.2 | 2 週間以上経った最新のパッチ版 |

- Docker のベースイメージは、マイナーバージョンまで固定します（`nginx:1.30-alpine` など）。セキュリティパッチは取り込めます。
- アプリの依存は、パッチバージョンまで固定します（`build.gradle.kts`、`package-lock.json`）。

## トラブルシューティング

| 症状 | 対処 |
|---|---|
| `docker compose up` の `--wait` が失敗する | `docker compose ps` で unhealthy のサービスを探し、`docker compose logs <サービス名>` で原因を見る。API は、マイグレーションに失敗すると再起動を繰り返す |
| BFF のビルドで `api-client` が見つからない | `./scripts/publish-clients.sh` を先に実行する。`docker compose down -v` のあとも同じ |
| `.env` を変えたのに反映されない | `docker compose up -d` を実行する。変更したサービスが作り直される |
| DB を最初からやり直したい | `docker compose down -v` で、DB のデータを消す |
| ログイン後に 401 になる、ログイン画面に戻り続ける | ブラウザで `localhost` のサイトデータ（Cookie）を消す |
| Keycloak の realm の設定を変えたのに反映されない | `docker compose up -d --force-recreate keycloak` を実行する。Keycloak のユーザーなどのデータは、初期の状態に戻る |
| `admin.localhost` が開けない | hosts ファイルに `127.0.0.1 admin.localhost` を足す |
| サブモジュールのフォルダが空 | `git submodule update --init --recursive` を実行する |
