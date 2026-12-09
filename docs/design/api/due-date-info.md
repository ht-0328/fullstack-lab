# 期限日の補足情報（`GET /api/tasks/{id}/due-date-info`）

この文書は、API のエンドポイント `GET /api/tasks/{id}/due-date-info`（期限日の補足情報の取得）の処理内容と、その中で行う外部サービス（カレンダー API）の呼び出しを説明する。

- IF: [`GET /api/tasks/{id}/due-date-info`](https://ht-0328.github.io/fullstack-lab-docs/reference/api/Apis/TasksApi/#get-apitasksiddue-date-info)
- 処理の流れの図: [全体像の「期限日の補足情報」](README.md#期限日の補足情報)
- API 全体の設計: [API の全体像](README.md)

## 処理内容

- [`tasks` テーブル](tasks-table.md) からタスクを取得し、期限日（`due_date`）を外部サービスに問い合わせる
- 外部サービスのレスポンスの `businessDay` と `holidayName` を、営業日かどうかと祝日の名前として返す

## 外部サービスの呼び出し

- API が外部サービスを呼ぶのは、このエンドポイントの中だけである（[仮定 9](../../architecture/README.md#仮定)）
- 設定の値は、`api/src/main/resources/application.yml` の `external.calendar` にある

| 項目 | 内容 |
|---|---|
| リクエスト | `GET {base-url}/v1/days/{日付}`。ヘッダー `X-Api-Key` に API キーを付ける |
| レスポンス | `date`（日付）、`businessDay`（営業日かどうか）、`holidayName`（祝日の名前。無ければ空） |
| タイムアウト | 接続 2 秒、読み取り 3 秒 |
| 接続先と API キー | 環境変数 `EXTERNAL_CALENDAR_BASE_URL` と `EXTERNAL_CALENDAR_API_KEY` |
| エラー時の動作 | 4xx、5xx、タイムアウト、接続の失敗を区別しない。どれも 502 で返す。API が返す 502 の `detail`（Problem Details の項目）は `calendar service unavailable` である。再試行はしない |

- 外部サービスから取得できないときに、補足情報なしでタスクの詳細を返すかどうかは、API では決めない
- このアプリでは、502 を受けた BFF が決める。BFF の動作は、[タスクの詳細取得（BFF）](../web/task-detail.md) にある

## ローカル環境のスタブ

- ローカルでは、外部サービスの代わりに WireMock を使う
- レスポンスの定義は、`api/wiremock/mappings/` にある
- 日付が 2026-11-03 なら祝日のレスポンスを、2099-12-31 なら 500 を返す

## テスト

- 単体テスト（`api/src/test/` の `CalendarClientTest`）: 外部サービスのレスポンスの読み取りと、エラー時の動作を確かめる
- API テスト: レスポンスと、外部サービスの失敗で 502 になることを確かめる
