# ProblemDetail

エラーの内容。RFC 9457 の Problem Details 形式（application/problem+json）で返す。

| 項目 | 型 | 必須 | 制約 | 説明 |
|---|---|---|---|---|
| `type` | String | 任意 |  | エラーの種類を識別する URI |
| `title` | String | 任意 |  | エラーの種類の短い説明 |
| `status` | Integer | 任意 |  | HTTP のステータスコード |
| `detail` | String | 任意 |  | 発生したエラーの具体的な説明 |
| `instance` | String | 任意 |  | 発生したエラーを識別する URI |

[一覧に戻る](../README.md)
