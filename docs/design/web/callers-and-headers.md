# BFF の呼び出し元とリクエストヘッダー

この文書は、BFF の呼び出し元と、呼び出し元が BFF に渡すリクエストヘッダーを説明する。BFF がセッション、Cookie、CSRF トークンを使わない構成も説明する。

BFF 全体の設計は、[BFF と画面の全体像](README.md) にある。

## 呼び出し元

- このアプリでは、ブラウザと Nuxt のサーバーが BFF を呼ぶ
- ブラウザのリクエストは、入口が `/bff/` を BFF へ転送する
- Nuxt のサーバーは、SSR のときに、入口を通さず BFF を直接呼ぶ

## リクエストヘッダー

| ヘッダー | 内容 | BFF での用途 |
|---|---|---|
| `x-amzn-oidc-accesstoken` | IdP が発行したアクセストークン。入口が付ける | 検証して、利用者を特定する（[JWT の検証](jwt-verification.md)。[仮定 3](../../architecture/README.md#仮定)） |
| `x-amzn-oidc-identity` | 入口が付ける、ログインした利用者の ID（[入口（Nginx）の認証の確認と転送するヘッダー](../shared/nginx-auth-headers.md)） | BFF は使わない。利用者はアクセストークンから特定する |
| `X-Request-Id` | 入口が付けたリクエストの ID | ログの各行に `requestId` として出し、呼び出し先にも同じ値を渡す（[API、認可 API、認証 API の呼び出し](upstream-clients.md)）。ヘッダーが無ければ `-` とする |

- Nuxt のサーバーは、入口から受け取ったこれらのヘッダーを、そのまま BFF に渡す
- これらのヘッダーは、仕様にパラメーターとして定義していない。そのため、IF の文書の「リクエスト」の表には出ない

## セッション、Cookie、CSRF トークン

- BFF は、セッションも Cookie も持たない
- ログイン画面への移動とセッションの Cookie は、前段が担う
- BFF は JSON だけを受け付け、CSRF トークンは使わない

## テスト

- Playwright: ログインとログアウトを確かめる。確認内容は、[共通のヘッダーの「テスト」](screen-header.md#テスト) にある
