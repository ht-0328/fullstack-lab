# パスワードの変更（`PUT /bff/me/password`）

この文書は、BFF のエンドポイント `PUT /bff/me/password`（パスワードの変更）の処理内容を説明する。BFF は、認証 API を呼んで、ログイン中の利用者のパスワードを変更する。

- IF: [`PUT /bff/me/password`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/MeApi/#put-bffmepassword)
- 処理の流れの図: [全体像の「パスワードの変更」](README.md#パスワードの変更)
- 認可 API に渡す値: [認可 API への問い合わせ](authz-decision-call.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 処理内容

- 入力の検証は、[エラーレスポンスの「入力の検証」](error-responses.md#入力の検証) にある
- 社員は、認可 API が拒否する。社員のアカウントは、IdP の側で管理するためである
- 認証 API の `PUT /auth/v1/customers/{id}/password` の `{id}` には、`CurrentUser`（[CurrentUser](current-user.md)）の `id` を使う。この値は、JWT の `sub` である（[認証 API のパスワード変更](../auth/password-change.md)）
- リクエストには利用者の ID の項目が無いので、他人のアカウントは指定できない
- 現在のパスワードが違うときの 403 は、認証 API が返したレスポンスを、BFF がそのまま返す（[エラーレスポンス](error-responses.md)）

## テスト

- 単体テスト（`web/bff/src/test/` の `AccountServiceTest`）: 社員のパスワードの変更は認証 API を呼ばずに拒否することと、一般利用者のパスワードの変更は JWT の `sub` を利用者の ID に使うことを確かめる
- Playwright: 変更の操作を確かめる。確認内容は、[パスワード変更の画面の「テスト」](screen-password-change.md#テスト) にある
