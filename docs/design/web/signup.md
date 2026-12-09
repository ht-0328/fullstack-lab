# 会員登録（`POST /bff/signup`）

この文書は、BFF のエンドポイント `POST /bff/signup`（会員登録）の処理内容を説明する。BFF は、認証 API を呼んで、一般利用者のアカウントを登録する。

- IF: [`POST /bff/signup`](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/Apis/SignupApi/#post-bffsignup)
- 処理の流れの図: [全体像の「会員登録」](README.md#会員登録)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 処理内容

- BFF は、JWT を要求しない（[JWT の検証の「未認証で呼べるパス」](jwt-verification.md#未認証で呼べるパス)）。会員登録は、ログインしていない人が呼ぶためである
- 未認証で呼べる経路にするのは、学習用の仮定である（[仮定 13](../../architecture/README.md#仮定)）
- ヘッダーに JWT が付いていれば検証し、通らなければ 401 を返す
- 認可 API には問い合わせない。ログインしていない人には、認可 API に渡す主体（利用者の ID、種別、ロール）が無いためである
- 入力の検証は、[エラーレスポンスの「入力の検証」](error-responses.md#入力の検証) にある
- 認証 API の `POST /auth/v1/customers` には、入力をそのまま渡す。Keycloak のユーザーの作成は、認証 API が行う（[認証 API のアカウントの登録](../auth/customer-signup.md)）
- レスポンスの利用者の ID とメールアドレスは、認証 API が返した値である。この ID は、ログイン後の JWT の `sub` と同じ値である
- BFF は、登録した人をログイン済みにしない。登録のあと、画面が通常のログインへ案内する（[会員登録の画面](screen-signup.md)）
- メールアドレスが登録済みのときの 409 は、認証 API が返したレスポンスを、BFF がそのまま返す（[エラーレスポンス](error-responses.md)）

## テスト

- 単体テスト（`web/bff/src/test/` の `AccountServiceTest`）: 会員登録は認可 API に問い合わせずに認証 API を呼ぶことと、認証 API の 409 がそのまま伝わることを確かめる
- Playwright: 登録の操作を確かめる。確認内容は、[会員登録の画面の「テスト」](screen-signup.md#テスト) にある
