# 生成コードの検査（`check-generated`）

この文書は、契約と、git で管理している生成コードが一致していることを確かめる検査 `check-generated` を説明する。`check-generated` は、各リポジトリの Dockerfile のステージである。

- 検出する変更: 契約だけ直して生成し忘れた変更と、生成コードを手で直した変更
- 生成物と出力先: [契約からのコード生成](code-generation.md)
- 生成コードを git で管理する方針と理由: [ADR-0003](../../adr/ADR-0003-commit-generated-code.md)
- 領域をまたぐ仕組み全体の設計: [領域をまたぐ仕組みの全体像](README.md)

## 動作

`check-generated` ステージは、コミットされた生成コードと、契約から生成し直したコードに差があれば、ビルドを失敗させる。次の図は、その判定の分岐である。

```mermaid
flowchart TD
  a["コミットされた生成コードを別の場所にコピーする"] --> b["契約から生成し直す"]
  b --> c{"2 つに差があるか"}
  c -->|"ある"| ng["ビルドを失敗させ、生成し直すコマンドを案内する"]
  c -->|"無い"| ok["次のステージ（test か typecheck）へ進む"]
```

| Dockerfile | 比較の対象 | 次のステージ |
|---|---|---|
| `api/Dockerfile`、`authz/Dockerfile`、`auth/Dockerfile` | 各リポジトリの `src/generated` と `client/src/generated` | `test`（単体テスト） |
| `web/bff/Dockerfile` | `web/bff/src/generated` | `test`（単体テスト） |
| `web/frontend/Dockerfile` | `web/frontend/app/types/bff.d.ts` | `typecheck`（型チェック） |

- `test` と `typecheck` のステージは、`check-generated` を土台にする。そのため、単体テストと型チェックを実行すると、先にこの検査が動く
- アプリを動かすイメージ（`runtime` ステージ）のビルドは、生成し直さない。コミットされた生成コードをそのまま使う

## 実行のタイミング

- 開発者が、集約リポジトリで `./scripts/unit-test.sh` を実行したとき（[テストを実行するスクリプト](test-scripts.md)）
- 領域の各リポジトリの CI が、単体テストと型チェックを実行するとき
