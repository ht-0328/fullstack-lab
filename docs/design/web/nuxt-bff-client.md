# 画面から BFF を呼ぶ共通部品（`useBff`、`useMe`）

この文書は、画面（Nuxt）が BFF を呼ぶ共通部品の `useBff`、`unwrap`、`useMe` を説明する。

- 場所: `web/frontend/app/composables/useBff.ts`。どの画面も、この部品を通して BFF を呼ぶ
- 処理の流れの図: Nuxt のサーバーが BFF を呼ぶ経路は、[全体像の「共通の流れ」](README.md#共通の流れ) にある
- 画面ごとの設計: [全体像の「文書の一覧」](README.md#文書の一覧) の各画面の文書にある

## 型の生成

- 画面は、BFF の契約 `web/openapi/bff.yaml` から、型だけを生成して使う（[仮定 11](../../architecture/README.md#仮定)）
- 生成物は、`web/frontend/app/types/bff.d.ts` である。生成のコマンドと生成器は、[契約からのコード生成](../shared/code-generation.md) にある
- HTTP の呼び出しは、`openapi-fetch`（生成した型を使って fetch を呼ぶライブラリ）で行う
- 型だけを生成する方針と理由は、[ADR-0001 画面（Nuxt）は OpenAPI から型だけを生成し、HTTP の層は生成しない](../../adr/ADR-0001-nuxt-generates-types-only.md) にある

## 呼び出し先とリクエストヘッダー

画面が BFF を呼ぶ経路は、初回の表示で Nuxt のサーバーが呼ぶ経路と、表示のあとにブラウザが呼ぶ経路の 2 つである。`useBff` は、実行場所で呼び出し先を変える。

| 実行場所 | 呼び出し先 | リクエストヘッダー |
|---|---|---|
| Nuxt のサーバー（SSR） | 設定 `bffInternalBase` の URL。環境変数 `NUXT_BFF_INTERNAL_BASE` で渡す。既定値は `http://localhost:8081` である | 元のリクエストの `x-amzn-oidc-accesstoken`、`x-amzn-oidc-identity`、`X-Request-Id` を引き継ぐ |
| ブラウザ | 設定 `bffPublicBase` の URL。既定値は空で、画面と同じオリジンの `/bff/*` になる | 画面は付けない。入口が付ける |

- Nuxt のサーバーがヘッダーを引き継ぐのは、SSR の呼び出しが入口を通らないためである
- BFF でのヘッダーの用途は、[BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md) にある

## 401 を受けた場合の動作

- ブラウザで BFF が 401 を返したら、`useBff` は `/oauth2/start?rd=<今のパス>` へ移動し、ログインからやり直させる
- Nuxt のサーバーでは移動しない
- `useMe` の呼び出しも、`useBff` を通る。ブラウザで 401 を受けたときは、同じく移動する。Nuxt のサーバーでの動作は、節「ログイン中の利用者（`useMe`）」にある

## エラーの変換（`unwrap`）

- `unwrap` は、BFF のレスポンスを変換する。成功なら本文を返し、失敗ならエラーを投げる
- 投げるエラーには、ステータスコード、Problem Details の `title`、レスポンスの本文を載せる
- SSR でデータを取得する画面は、このステータスコードで表示を分ける
- BFF のエラーレスポンスの形式は、[エラーレスポンス](error-responses.md) にある

## ログイン中の利用者（`useMe`）

- `useMe` は、`GET /bff/me` を呼んで、ログイン中の利用者を返す（[エンドポイントの処理内容の「利用者情報の取得」](endpoints.md#利用者情報の取得get-bffme)）
- 共通のヘッダーと各画面は、同じキー `me`（Nuxt が同じデータの取得を 1 回にまとめるための名前）で呼ぶ。そのため、取得は 1 回にまとまる
- Nuxt のサーバーで BFF が 401 を返したときは、`useMe` はエラーにせず、「ログインしていない」（`null`）として返す。会員登録の画面を、ログインしていないまま描画するためである
