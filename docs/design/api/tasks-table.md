# `tasks` テーブル（API の DB）

この文書は、API がタスクを保存する DB のテーブル `tasks` を説明する。

- DB とテーブルの作成と変更: DB の製品と、テーブルを作成、変更する方法
- 列: テーブルの列の定義
- 個人情報: テーブルに保存する個人情報

API 全体の設計は、[API の全体像](README.md) にある。

## DB とテーブルの作成と変更

- DB は PostgreSQL。テーブルは `tasks` の 1 つである
- テーブルは、Flyway が作成する。API の起動時に、`api/src/main/resources/db/migration/` の SQL を、バージョンの順に実行する（[仮定 8](../../architecture/README.md#仮定)）
- テーブルを変更するときは、次のバージョンの SQL ファイルを追加する。既存の SQL ファイルは変更しない。実行済みのファイルの内容が変わると、Flyway が起動時にエラーにするためである

## 列

| 列 | 型 | NULL | 説明 |
|---|---|---|---|
| `id` | `bigint` | 不可 | 主キー。DB が自動で振る |
| `title` | `varchar(100)` | 不可 | タイトル |
| `description` | `varchar(1000)` | 可 | 説明 |
| `due_date` | `date` | 可 | 期限日 |
| `created_by` | `varchar(100)` | 不可 | 登録者の ID（ヘッダー `X-User-Id`）。インデックス `tasks_created_by_idx` がある |
| `created_by_name` | `varchar(100)` | 不可 | 登録者の名前（ヘッダー `X-User-Name`） |
| `created_at` | `timestamptz` | 不可 | 登録日時。DB が現在時刻を設定する |
| `completed_at` | `timestamptz` | 可 | 完了日時。空なら未完了 |

ヘッダーの内容は、[呼び出し元とリクエストヘッダー](callers-and-headers.md) にある。

## 個人情報

- 保存する個人情報は、登録者の ID（`created_by`）と、登録者の名前（`created_by_name`）だけである
- メールアドレスは保存しない
- 行を削除する仕組みは無い。タスクは無期限に残る
