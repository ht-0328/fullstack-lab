# API（タスクの API）の全体像

この文書は、`api` リポジトリが作る API の設計の全体像を説明する。API は、タスクのデータを管理する。

- 機能: タスクの登録、一覧取得、詳細取得、完了。期限日の補足情報の取得
- 呼び出し元: このアプリでは BFF（[呼び出し元とリクエストヘッダー](callers-and-headers.md)）
- DB: PostgreSQL の [`tasks` テーブル](tasks-table.md)
- 外部サービス: カレンダー API（[仮定 9](../../architecture/README.md#仮定)）。呼び出しの設定は [期限日の補足情報](due-date-info.md) にある
- 認証と認可: API 自身は行わない（[仮定 7](../../architecture/README.md#仮定)）。このアプリでは、BFF が済ませてから API を呼ぶ
- IF（エンドポイント、リクエスト、レスポンス、ステータスコードと条件）: [API の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/api/) にある。契約（仕様）の [api.yaml](../../../api/openapi/api.yaml) から生成した文書で、このフォルダの文書には書き写さない
- API テスト（Karate）: `api/karate/features/tasks.feature`。`api/compose.test.yaml` で API、DB、WireMock を起動して実行する

## 文書の一覧

| 文書 | 内容 |
|---|---|
| [呼び出し元とリクエストヘッダー](callers-and-headers.md) | API を呼ぶのは誰か。呼び出し元がヘッダーに渡す値 |
| [エンドポイントの処理内容](endpoints.md) | エンドポイントごとの処理内容とテスト。エラーレスポンスの形式 |
| [期限日の補足情報](due-date-info.md) | `GET /api/tasks/{id}/due-date-info` の処理内容と、外部サービスの呼び出しの設定 |
| [タスクの完了](task-completion.md) | `POST /api/tasks/{id}/completion` の処理内容と、冪等にする理由 |
| [`tasks` テーブル](tasks-table.md) | タスクを保存するテーブルの列の定義 |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。BFF、JWT、入口、契約、冪等などは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| PostgreSQL | API がタスクを保存する DB の製品 |
| Flyway | DB のテーブルの作成と変更を、バージョンを付けた SQL ファイルで行うツール |
| 外部サービス（カレンダー API） | 日付が営業日か祝日かを返す API。API が期限日の補足情報を取得するために呼ぶ |
| WireMock | HTTP のレスポンスを定義して返すスタブサーバー。ローカルでは外部サービスの代わりに使う |
| Problem Details | RFC 9457 が決める、エラーの内容を JSON で返す標準の形式（`application/problem+json`） |
| Karate | API を HTTP で呼んで確かめるテスト |

## 処理の流れ

図には、誰が誰をどの順に呼ぶか、パス、ステータスコード、主な分岐を描く。値と理由は、個別の文書にある。

### 共通の流れ

BFF が API を呼んでから、API が結果を返すまでの流れ。

```mermaid
sequenceDiagram
  participant F as BFF
  participant A as API
  participant D as DB
  participant C as 外部サービス
  F->>A: タスクの登録、一覧取得、詳細取得、完了、期限日の補足情報の取得
  A->>D: tasks テーブルの読み書き
  D-->>A: タスク
  opt 期限日の補足情報のとき
    A->>C: 期限日の問い合わせ
    C-->>A: 営業日かどうかと祝日の名前
  end
  A-->>F: 結果
```

### 期限日の補足情報

`GET /api/tasks/{id}/due-date-info` の流れ。外部サービスの呼び出しの設定は、[期限日の補足情報](due-date-info.md) にある。

```mermaid
sequenceDiagram
  participant F as BFF
  participant A as API
  participant D as DB
  participant C as 外部サービス
  F->>A: GET /api/tasks/{id}/due-date-info
  A->>D: タスクの取得
  alt タスクが無い、または期限日が無い
    D-->>A: タスクなし、または期限日の無いタスク
    A-->>F: 404
  else 期限日がある
    D-->>A: タスク
    A->>C: 期限日の問い合わせ
    alt 取得できた
      C-->>A: 営業日かどうかと祝日の名前
      A-->>F: 200（補足情報）
    else 取得できない
      C--xA: 失敗
      A-->>F: 502
    end
  end
```

### タスクの完了

`POST /api/tasks/{id}/completion` の流れ。何回呼んでも結果が同じになる理由は、[タスクの完了](task-completion.md) にある。

```mermaid
sequenceDiagram
  participant F as BFF
  participant A as API
  participant D as DB
  F->>A: POST /api/tasks/{id}/completion
  A->>D: ID が一致し、完了日時が空の行に、現在時刻を設定する
  alt 更新した行がある
    D-->>A: 更新した行
    A-->>F: 200（完了したタスク）
  else 更新した行が無い
    D-->>A: 更新した行なし
    A->>D: ID でタスクを再取得する
    alt タスクがある（既に完了している）
      D-->>A: タスク
      A-->>F: 200（今のタスク。何も変えない）
    else タスクが無い
      D-->>A: タスクなし
      A-->>F: 404
    end
  end
```

## 関連

- 構成全体と用語: [architecture](../../architecture/README.md)
- 呼び出し元: [BFF と画面の全体像](../web/README.md)
- 契約: [api.yaml](../../../api/openapi/api.yaml)
