# CurrentUser

この文書は、BFF の中で使う利用者情報 `CurrentUser` の項目と、値の出所を説明する。

- 作成: `CurrentUserFactory` が、検証済みの JWT から作る
- 発行元ごとのクレームの違いは、`CurrentUserFactory` で揃える。これより後の処理は、発行元を意識しない
- JWT の検証と、発行元ごとの設定: [JWT の検証](jwt-verification.md)
- BFF 全体の設計: [BFF と画面の全体像](README.md)

## 項目と値の出所

| 項目 | 値の出所 |
|---|---|
| `id` | JWT の `sub`。無ければエラーにする |
| `name` | 発行元の設定の `name-claim` が指すクレーム。既定値は `preferred_username`。クレームが無ければ `sub` の値を使う |
| `userType` | JWT の `iss` と一致した発行元の設定の `user-type` |
| `roles` | 発行元の設定の `roles-claim` が指す配列。`.` で区切ったパスで、入れ子のクレームをたどる。クレームが無ければ空にする |

## テスト

- 単体テスト（`web/bff/src/test/` の `CurrentUserFactoryTest`）: `realm_access.roles` と `groups` という場所の違うロールのクレームから、同じ形式の `CurrentUser` を作ることを確かめる
- 単体テストの実行方法は、[API、認可 API、認証 API の呼び出しの「テスト」](upstream-clients.md#テスト) にある
