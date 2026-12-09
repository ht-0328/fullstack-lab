# BFF と画面の全体像

この文書は、`web` リポジトリが作る BFF（`web/bff/`）と画面（`web/frontend/`）の設計の全体像を説明する。BFF は、画面からのリクエストを受けて API と認証 API を呼び、結果を画面向けの形式にまとめて返す。

- 機能: 利用者情報の取得、タスクの一覧取得、登録、詳細取得、完了、会員登録、パスワードの変更
- 実装: BFF は Kotlin と Spring Boot で作る。画面は Nuxt で作り、データはすべて BFF から取得する
- 呼び出し元: このアプリでは、ブラウザと Nuxt のサーバー（[BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md)）
- 認証: BFF が、リクエストごとに JWT を検証する（[JWT の検証](jwt-verification.md)。[仮定 3](../../architecture/README.md#仮定)）。会員登録だけは、JWT を要求しない（[仮定 13](../../architecture/README.md#仮定)）
- 認可: BFF が、操作の可否を認可 API に問い合わせる（[認可 API への問い合わせ](authz-decision-call.md)。[仮定 4](../../architecture/README.md#仮定)）
- 呼び出し先: API、認可 API、認証 API。各リポジトリが publish したクライアントで呼ぶ（[API、認可 API、認証 API の呼び出し](upstream-clients.md)。[仮定 10](../../architecture/README.md#仮定)）
- IF（エンドポイント、リクエスト、レスポンス、ステータスコードと条件）: [BFF の IF の文書](https://ht-0328.github.io/fullstack-lab-docs/reference/bff/) にある。契約（仕様）の [bff.yaml](../../../web/openapi/bff.yaml) から生成した文書で、このフォルダの文書には書き写さない
- 画面の見本: [画面の一覧と遷移](screens/index.html)
- テスト: BFF の単体テスト（`web/bff/src/test/`）と、Playwright（`web/e2e/tests/`）。Playwright は、集約リポジトリで全体を起動して実行する

## 文書の一覧

### BFF の仕組み

| 文書 | 内容 |
|---|---|
| [BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md) | BFF の呼び出し元と、呼び出し元が BFF に渡すヘッダー |
| [JWT の検証](jwt-verification.md) | JWT の検証項目、発行元ごとの設定、未認証で呼べるパス |
| [CurrentUser](current-user.md) | JWT から作る利用者情報の項目と、値の出所 |
| [認可 API への問い合わせ](authz-decision-call.md) | 認可 API に渡す値と、可否を受け取れない場合の動作 |
| [API、認可 API、認証 API の呼び出し](upstream-clients.md) | API、認可 API、認証 API を呼ぶクライアント、接続先、タイムアウト、リクエストヘッダー |
| [エラーレスポンス](error-responses.md) | エラーレスポンスの形式、仕様に書いていない動作、入力の検証 |

### BFF のエンドポイント

| 文書 | 内容 |
|---|---|
| [BFF のエンドポイントの処理内容](endpoints.md) | エンドポイントごとの処理内容とテスト。利用者情報の取得、タスクの一覧取得、タスクの登録は、この文書だけにある |
| [タスクの詳細取得（`GET /bff/tasks/{id}`）](task-detail.md) | `GET /bff/tasks/{id}` の処理内容、補足情報の縮退、`canComplete` の値 |
| [タスクの完了（`POST /bff/tasks/{id}/complete`）](task-complete.md) | `POST /bff/tasks/{id}/complete` の処理内容と、認可 API が拒否した場合の動作 |
| [会員登録（`POST /bff/signup`）](signup.md) | `POST /bff/signup` の処理内容と、JWT を要求しない理由 |
| [パスワードの変更（`PUT /bff/me/password`）](password-change.md) | `PUT /bff/me/password` の処理内容と、対象の利用者の決定 |

### 画面

| 文書 | 内容 |
|---|---|
| [画面から BFF を呼ぶ共通部品（`useBff`、`useMe`）](nuxt-bff-client.md) | 画面から BFF を呼ぶ共通部品と、型の生成 |
| [共通のヘッダー（`app.vue`）](screen-header.md) | どの画面にも表示するヘッダーと、ログインとログアウトのリンク |
| [タスク一覧の画面（`/`）](screen-task-list.md) | タスクの一覧を表示する画面 |
| [タスク登録の画面（`/tasks/new`）](screen-task-new.md) | タスクを登録する画面 |
| [タスク詳細の画面（`/tasks/{id}`）](screen-task-detail.md) | タスクの詳細を表示し、完了にする画面 |
| [会員登録の画面（`/signup`）](screen-signup.md) | 一般利用者がアカウントを登録する画面 |
| [パスワード変更の画面（`/me/password`）](screen-password-change.md) | 一般利用者が自分のパスワードを変更する画面 |

## 用語

このフォルダの文書で使う語のうち、[architecture の「用語」](../../architecture/README.md#用語) に無いもの。BFF、JWT、IdP、入口、前段、契約、SSR、縮退、fail-closed、冪等などは、architecture の「用語」にある。

| 語 | 意味 |
|---|---|
| Spring Boot | Web アプリを作る Java 系のフレームワーク。BFF はこれで作る |
| Spring Security のリソースサーバー | 受け取ったトークンを検証して API を守る側。BFF は、リソースサーバーとして動く |
| Nuxt | 画面を作るフレームワーク。サーバー側で HTML を作る描画（SSR）も行う |
| Keycloak | IdP のソフトウェア。一般利用者のログインに使う |
| realm | Keycloak の中で、Keycloak のユーザーと設定を分ける単位 |
| Okta | 社員のログインに使う IdP の製品。ローカルでは、同じ形式のクレームを出す Keycloak の realm `staff` で代える |
| クレーム | JWT に含まれる項目 |
| `CurrentUser` | BFF の中で使う利用者情報。検証済みの JWT から作る |
| 補足情報 | 期限日が営業日かどうかと祝日の名前。API が、日付が営業日か祝日かを返すカレンダー API（外部サービス）から取得する |
| `task-viewer`、`task-admin` | 社員に付ける権限の名前（ロール）。`task-viewer` はタスクの一覧と詳細を見られ、`task-admin` はそれに加えて登録と完了ができる |
| Problem Details | RFC 9457 が決める、エラーの内容を JSON で返す標準の形式（`application/problem+json`） |
| DTO | リクエストとレスポンスの項目を持つクラス |
| CSRF トークン | 別サイトからの勝手な送信を防ぐための値 |
| Playwright | ブラウザを操作して画面を確かめるテスト |
| `MockRestServiceServer` | HTTP のレスポンスを差し替える、Spring のテスト用の部品 |

## 処理の流れ

図には、誰が誰をどの順に呼ぶか、パス、ステータスコード、主な分岐を描く。値と理由は、個別の文書にある。

- エラーレスポンスの形式は、[エラーレスポンス](error-responses.md) にある
- 認可 API から可否を受け取れないときの 503 は、「利用者情報の取得」の図にだけ描く。ほかのエンドポイントの動作は、[認可 API への問い合わせの「可否を受け取れない場合の動作」](authz-decision-call.md#可否を受け取れない場合の動作) にある

### 共通の流れ

ログイン済みの利用者が画面を開いたときに、リクエストが BFF を通って処理される流れ。

```mermaid
sequenceDiagram
  participant B as ブラウザ
  participant N as 入口
  participant P as 前段
  participant X as Nuxt
  participant F as BFF
  participant Z as 認可 API
  participant A as API または認証 API
  B->>N: 画面のリクエスト
  N->>P: 認証の確認
  P-->>N: アクセストークン
  N->>X: 転送（アクセストークンとリクエストの ID を付ける）
  X->>F: BFF の呼び出し（受け取ったヘッダーを引き継ぐ）
  F->>F: JWT の検証と CurrentUser の作成
  F->>Z: 操作の可否の問い合わせ
  Z-->>F: 許可または拒否
  F->>A: 許可された操作の呼び出し
  A-->>F: 結果
  F-->>X: 画面向けの形式にまとめた結果
  X-->>N: HTML
  N-->>B: HTML
```

- ブラウザが画面から BFF を呼ぶときは、入口が `/bff/` を BFF へ直接転送する。Nuxt は通らない
- 操作ごとの図は、BFF より手前を「呼び出し元」にまとめ、JWT の検証を省いて描く
- 会員登録だけは、ログインしていない人が呼ぶ。そのため、BFF は JWT を要求せず、認可 API への問い合わせも行わない
- JWT が付いていれば、BFF は会員登録でも先に検証する
- BFF は、認可 API から可否を受け取れなければ、操作を許可しない
- 呼び出し元とヘッダーは [BFF の呼び出し元とリクエストヘッダー](callers-and-headers.md) に、JWT の検証は [JWT の検証](jwt-verification.md) に、認可 API への問い合わせは [認可 API への問い合わせ](authz-decision-call.md) にある

### 利用者情報の取得

`GET /bff/me` の流れ。`capabilities` の値は、[エンドポイントの処理内容の「利用者情報の取得」](endpoints.md#利用者情報の取得get-bffme) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant Z as 認可 API
  C->>F: GET /bff/me
  F->>Z: task:create の可否（対象の所有者は自分の ID）
  Z-->>F: canCreateTask の値
  F->>Z: account:change-password の可否（対象の所有者は自分の ID）
  Z-->>F: canChangePassword の値
  alt 可否を 2 つとも受け取れた
    F-->>C: 200（CurrentUser の値と capabilities）
  else どちらかを受け取れない
    F-->>C: 503
  end
```

### タスクの一覧取得

`GET /bff/tasks` の流れ。対象の範囲の条件は、[エンドポイントの処理内容の「タスクの一覧取得」](endpoints.md#タスクの一覧取得get-bfftasks) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant Z as 認可 API
  participant A as API
  C->>F: GET /bff/tasks
  F->>Z: task:list の可否
  alt 拒否
    Z-->>F: 拒否
    F-->>C: 403
  else 許可
    Z-->>F: 許可
    alt 一般利用者
      F->>A: GET /api/tasks?ownerId=自分の ID
    else 社員
      F->>A: GET /api/tasks（ownerId を付けない）
    end
    A-->>F: タスクの配列
    F-->>C: 200（一覧に使う項目だけ）
  end
```

### タスクの登録

`POST /bff/tasks` の流れ。API に渡すヘッダーの内容は、[エンドポイントの処理内容の「タスクの登録」](endpoints.md#タスクの登録post-bfftasks) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant Z as 認可 API
  participant A as API
  C->>F: POST /bff/tasks
  F->>F: 入力の検証
  alt 入力が不正
    F-->>C: 400
  else 入力が正しい
    F->>Z: task:create の可否
    alt 拒否
      Z-->>F: 拒否
      F-->>C: 403
    else 許可
      Z-->>F: 許可
      F->>A: POST /api/tasks（利用者の ID と名前を渡す）
      A-->>F: 登録したタスク
      F-->>C: 201（一覧用の形式にしたタスク）
    end
  end
```

### タスクの詳細取得

`GET /bff/tasks/{id}` の流れ。順序の理由、補足情報の縮退、`canComplete` の値は、[タスクの詳細取得（`GET /bff/tasks/{id}`）](task-detail.md) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant A as API
  participant Z as 認可 API
  C->>F: GET /bff/tasks/{id}
  F->>A: GET /api/tasks/{id}
  alt タスクが無い
    A-->>F: 404
    F-->>C: 404
  else タスクがある
    A-->>F: タスク
    F->>Z: task:read の可否（対象の所有者は登録者の ID）
    alt 拒否
      Z-->>F: 拒否
      F-->>C: 404
    else 許可
      Z-->>F: 許可
      opt 期限日がある
        F->>A: GET /api/tasks/{id}/due-date-info
        A-->>F: 補足情報（取得できなくても続ける）
      end
      opt 未完了
        F->>Z: task:complete の可否
        Z-->>F: canComplete の値
      end
      F-->>C: 200（タスク、補足情報、canComplete）
    end
  end
```

### タスクの完了

`POST /bff/tasks/{id}/complete` の流れ。順序の理由と、認可 API が拒否した場合の動作は、[タスクの完了（`POST /bff/tasks/{id}/complete`）](task-complete.md) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant A as API
  participant Z as 認可 API
  C->>F: POST /bff/tasks/{id}/complete
  F->>A: GET /api/tasks/{id}
  alt タスクが無い
    A-->>F: 404
    F-->>C: 404
  else タスクがある
    A-->>F: タスク
    F->>Z: task:complete の可否（対象の所有者は登録者の ID）
    alt 拒否
      Z-->>F: 拒否
      F-->>C: 403（API の完了は呼ばない）
    else 許可
      Z-->>F: 許可
      F->>A: POST /api/tasks/{id}/completion
      A-->>F: 完了したタスク（既に完了なら今のタスク）
      opt 期限日がある
        F->>A: GET /api/tasks/{id}/due-date-info
        A-->>F: 補足情報（取得できなくても続ける）
      end
      F-->>C: 200（タスクの詳細取得と同じ形式）
    end
  end
```

### 会員登録

`POST /bff/signup` の流れ。JWT を要求しない理由と、登録のあとの動作は、[会員登録（`POST /bff/signup`）](signup.md) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant U as 認証 API
  C->>F: POST /bff/signup（JWT 無し）
  F->>F: 入力の検証
  alt 入力が不正
    F-->>C: 400
  else 入力が正しい
    F->>U: POST /auth/v1/customers（入力をそのまま渡す）
    alt メールアドレスが登録済み
      U-->>F: 409
      F-->>C: 409
    else 登録できた
      U-->>F: 利用者の ID とメールアドレス
      F-->>C: 201（利用者の ID とメールアドレス）
    end
  end
```

### パスワードの変更

`PUT /bff/me/password` の流れ。拒否される利用者と、`{id}` に使う値は、[パスワードの変更（`PUT /bff/me/password`）](password-change.md) にある。

```mermaid
sequenceDiagram
  participant C as 呼び出し元
  participant F as BFF
  participant Z as 認可 API
  participant U as 認証 API
  C->>F: PUT /bff/me/password
  F->>F: 入力の検証
  alt 入力が不正
    F-->>C: 400
  else 入力が正しい
    F->>Z: account:change-password の可否（対象の所有者は自分の ID）
    alt 拒否
      Z-->>F: 拒否
      F-->>C: 403（認証 API は呼ばない）
    else 許可
      Z-->>F: 許可
      F->>U: PUT /auth/v1/customers/{id}/password
      alt 現在のパスワードが違う
        U-->>F: 403
        F-->>C: 403
      else 変更できた
        U-->>F: 204
        F-->>C: 204
      end
    end
  end
```

## 関連

- BFF の呼び出し先: [API の全体像](../api/README.md)、[認可 API の全体像](../authz/README.md)、[認証 API の全体像](../auth/README.md)
- 入口と前段、契約と生成: [領域をまたぐ仕組みの全体像](../shared/README.md)
- 構成全体と用語: [architecture](../../architecture/README.md)
