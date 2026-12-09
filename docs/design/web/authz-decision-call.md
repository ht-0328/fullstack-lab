# 認可 API への問い合わせ

この文書は、BFF が、操作の可否を認可 API に問い合わせる処理を説明する。

- BFF は、認可 API の `POST /authz/v1/decisions` に、主体、操作、対象を渡して、可否を受け取る（[仮定 4](../../architecture/README.md#仮定)）
- 認可 API の IF: [`POST /authz/v1/decisions`](https://ht-0328.github.io/fullstack-lab-docs/reference/authz/Apis/DecisionsApi/#post-authzv1decisions)
- 判定のルールは、認可 API が持つ。BFF は、結果に従うだけである
- 処理の流れの図: 誰が誰をどの順に呼ぶかは、[全体像の「共通の流れ」](README.md#共通の流れ) にある
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 認可 API のレスポンスによる分岐

BFF が、認可 API のレスポンスで処理を分ける分岐。拒否のときに返すステータスコードは、各エンドポイントの文書にある。

```mermaid
flowchart TD
  S["BFF が POST /authz/v1/decisions を呼ぶ（主体、操作、対象）"] --> R{"認可 API のレスポンス"}
  R -->|"許可"| A["操作の API または認証 API を呼ぶ"]
  R -->|"拒否"| D["403 を返す（タスクの詳細取得は 404）"]
  R -->|"エラーのレスポンス、タイムアウト、接続の失敗"| U["503 を返す（API と認証 API は呼ばない）"]
```

## 渡す値

| 渡す値 | 内容 |
|---|---|
| 主体 | `CurrentUser`（[CurrentUser](current-user.md)）の `id`、`userType`、`roles` |
| 操作 | エンドポイントごとに決まる操作の名前（節「エンドポイントごとの操作」） |
| 対象の種類 | タスクの操作は `task`、パスワードの変更は `account` |
| 対象の所有者の ID | 操作ごとに違う（節「対象の所有者の ID」） |

## エンドポイントごとの操作

各エンドポイントの処理内容は、表のリンク先の文書にある。

| エンドポイント | 問い合わせる操作 |
|---|---|
| [`POST /bff/signup`](signup.md) | なし |
| [`GET /bff/me`](endpoints.md#利用者情報の取得get-bffme) | `task:create`、`account:change-password` |
| [`PUT /bff/me/password`](password-change.md) | `account:change-password` |
| [`GET /bff/tasks`](endpoints.md#タスクの一覧取得get-bfftasks) | `task:list` |
| [`POST /bff/tasks`](endpoints.md#タスクの登録post-bfftasks) | `task:create` |
| [`GET /bff/tasks/{id}`](task-detail.md) | `task:read`、`task:complete` |
| [`POST /bff/tasks/{id}/complete`](task-complete.md) | `task:complete` |

## 対象の所有者の ID

| 操作 | 対象の所有者の ID |
|---|---|
| `task:list` | 一般利用者は自分の ID。社員は空 |
| `task:create` | 自分の ID |
| `task:read`、`task:complete` | API から取得したタスクの登録者の ID |
| `account:change-password` | 自分の ID |

## 画面の出し分け用の値の問い合わせ

- BFF は、画面がボタンやリンクを表示するかどうかを決めるための値を返す
- これらの値は、表示を変更するためだけの値である。操作を止める役割は持たない
- 操作を止めるのは、各エンドポイントが処理の前に行う、認可 API への問い合わせである
- BFF は、どの値も、操作のエンドポイントと同じ操作と対象で、認可 API に問い合わせて決める

| 値 | 値の条件を書いた文書 |
|---|---|
| `capabilities.canCreateTask`、`capabilities.canChangePassword` | [エンドポイントの処理内容の「利用者情報の取得」](endpoints.md#利用者情報の取得get-bffme) |
| `canComplete` | [タスクの詳細取得の「`canComplete` の値」](task-detail.md#cancomplete-の値) |

## 可否を受け取れない場合の動作

- BFF は、認可 API から可否を受け取れないとき、操作を許可せず 503 を返す（fail-closed）
- 503 の `detail` は、[エラーレスポンス](error-responses.md) にある
- 認可 API のエラーのレスポンス（4xx と 5xx）、タイムアウト、接続の失敗を区別しない。どれも 503 にする
- BFF は、503 を返すとき、その操作の API と認証 API を呼ばない
- 画面の出し分け用の値の問い合わせでも、同じ動作にする。`GET /bff/me` と `GET /bff/tasks/{id}` も 503 になる

## テスト

- 単体テスト（`web/bff/src/test/` の `TaskViewServiceTest`）: 認可 API がエラーのレスポンス（503）を返したときは、許可せず失敗することを確かめる
- エンドポイントごとの許可と拒否のテストは、各エンドポイントの文書の「テスト」にある

## 関連

- 認可 API の全体: [認可 API の全体像](../authz/README.md)
