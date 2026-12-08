# 生成クライアントの publish と取得

この文書は、契約から生成したクライアントのライブラリの publish 先と、BFF がそれを取得する方法を説明する。

- 依存の方法: BFF は、API、認可 API、認証 API のソースを参照しない。publish されたクライアントに、バージョンを指定して依存する（[仮定 10](../../architecture/README.md#仮定)）
- 成果物として配布する方針と理由: [ADR-0002](../../adr/ADR-0002-distribute-clients-as-artifacts.md)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 成果物

- グループ: どれも `com.example.fullstacklab`
- バージョン: 各リポジトリの `gradle.properties` の `version`
- BFF が使うバージョン: `web/bff/gradle.properties` にある（[API、認可 API、認証 API の呼び出し](../web/upstream-clients.md)）

| 成果物 | publish するリポジトリ | 元の契約 |
|---|---|---|
| `api-client` | `api` | `api/openapi/api.yaml` |
| `authz-client` | `authz` | `authz/openapi/authz.yaml` |
| `auth-client` | `auth` | `auth/openapi/auth.yaml` |

## 環境ごとの Maven リポジトリ

| 環境 | Maven リポジトリ | publish | 取得 |
|---|---|---|---|
| ローカルと、集約リポジトリの CI | Reposilite（`http://localhost:8081/releases`） | 開発者か集約リポジトリの CI が、`./scripts/publish-clients.sh` を実行する。トークンで認可する | 匿名で取得できる |
| 領域のリポジトリの CI | GitHub Packages | `api`、`authz`、`auth` の CI が、main に取り込まれたときに publish する。`packages: write` の権限で認可する | `packages: read` の権限が要る |

- 集約リポジトリの CI は、ローカルと同じ Reposilite を使う（[集約リポジトリの CI](ci.md)）
- Reposilite と GitHub Packages は、AWS の CodeArtifact の代わりである

### Maven リポジトリを切り替える環境変数

Gradle の設定は、どの環境でも同じである。Maven リポジトリは、次の環境変数で切り替える。

| 環境変数 | 説明 | 既定値 |
|---|---|---|
| `MAVEN_REPO_URL` | 取得先の URL | `http://localhost:8081/releases` |
| `MAVEN_REPO_PUBLISH_URL` | publish 先の URL | `http://localhost:8081/releases` |
| `MAVEN_REPO_USER`、`MAVEN_REPO_PASSWORD` | 資格情報 | 無い。取得では、無ければ匿名で取得する |

## 同じバージョンの扱い

- このアプリでは、同じバージョンの成果物を上書きしない。CodeArtifact と同じ運用にするためである
- 内容を変更したら、バージョンを上げる（[契約のバージョンと変更の順序](contract-versioning.md)）
- `scripts/publish-clients.sh` と CI の publish のジョブは、同じバージョンの成果物が既にあるかを、先に確かめる。あれば、publish せずに終わる

## ローカルの publish（`scripts/publish-clients.sh`）

- スクリプトは、Reposilite を起動してから、`api`、`authz`、`auth` の順に `./gradlew :client:publish` を実行する
- スクリプトは、JDK の公式のイメージの中で実行する。そのため、ホストに JDK は要らない
- 資格情報は、`.env` から読む

## BFF のビルドでの取得

- BFF のイメージのビルドは、Maven リポジトリからクライアントを取得する
- 資格情報は、build secret で渡す

## 失敗時の動作

どの失敗も、利用者のリクエストには影響しない。影響を受けるのは、ビルドと取り込みである。

| 条件 | 検知方法 | 動作 |
|---|---|---|
| 契約の `info.version` と `gradle.properties` の `version` がずれている | クライアントの Gradle タスク `checkSpecVersion` が、publish の前に 2 つを比べる | publish が失敗する |
| 同じバージョンを再び publish しようとした | スクリプトと CI のジョブが、成果物が既にあるかを確かめる | publish せずに成功で終わる |
| BFF のビルドが Maven リポジトリに届かない、または成果物が無い | 依存の解決が失敗する | ビルドが失敗する。ローカルでは、開発者が先に `./scripts/publish-clients.sh` を実行する |
