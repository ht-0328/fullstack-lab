# 契約のバージョンと変更の順序

この文書は、契約のバージョン（記載箇所と、変更の種類ごとに上げるバージョン）と、契約を変更するときにリポジトリを進める順序を説明する。

- 処理の流れの図: [全体像の「契約の変更」](README.md#契約の変更)
- AI に作業させるときの手順: スキル [updating-openapi-contract](../../../.agents/skills/updating-openapi-contract/SKILL.md)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## バージョン

### 記載箇所

提供側の 2 つの値（契約の `info.version` と、`gradle.properties` の `version`）は、同じ値に、同時に上げる。

| 記載箇所 | 内容 |
|---|---|
| 契約の `info.version` | 契約のバージョン |
| 提供側のリポジトリの `gradle.properties` の `version` | publish するクライアントのバージョン。契約の `info.version` と同じ値にする |
| `web/bff/gradle.properties` の `apiClientVersion`、`authzClientVersion`、`authClientVersion` | BFF が使うクライアントのバージョン |

### 変更の種類と上げるバージョン

| 変更 | 互換性 | 上げるバージョン |
|---|---|---|
| エンドポイントや項目の追加 | 互換 | パッチバージョンかマイナーバージョン |
| 必須の項目の追加、項目の削除、型の変更 | 非互換 | メジャーバージョン |

- 古いバージョンのクライアントは、Maven リポジトリに残る。そのため、提供側と利用側を同時にデプロイしなくてよい
- 利用側は、自分のタイミングで、新しいバージョンに追従する
- 利用側が古いバージョンのままでも、検知はしない。利用側は古い契約で動き続け、新しい項目が使えないだけである

## 変更の順序

- 契約を変更するときは、提供側、利用側、集約リポジトリの順に進める
- この順にするのは、利用側の CI が、提供側の publish したクライアントを取得するためである。逆にすると、利用側のビルドが依存を解決できない

| 段階 | リポジトリ | 変更箇所 |
|---|---|---|
| 提供側 | `api`、`authz`、`auth` | 契約の `info.version` と `gradle.properties` の `version`、生成コード、実装 |
| 利用側 | `web` | `web/bff/gradle.properties` のクライアントのバージョン、実装 |
| 集約リポジトリ | fullstack-lab | サブモジュールの参照 |

- BFF の契約 `web/openapi/bff.yaml` だけを変更するときは、提供側と利用側の段階を、`web` リポジトリの 1 つの PR で進める。提供側も利用側も、`web` リポジトリの中にあるためである
- IF の文書は、集約リポジトリの参照を進める PR をマージすると、fullstack-lab-docs のワークフローが生成し直す（[文書のサイト](docs-site.md) の「公開のワークフロー」）
- 生成は [契約からのコード生成](code-generation.md) に、publish の仕組みは [生成クライアントの publish と取得](client-distribution.md) にある

## 利用側のロールバック

- 利用側を前の契約に戻すときは、開発者が `web/bff/gradle.properties` のクライアントのバージョンを、前の値に戻す
- 古い成果物は Maven リポジトリに残っているので、取得できる
