#!/usr/bin/env bash
# 文書のサイトのソース（公開用のリポジトリ fullstack-lab-docs の main に置く中身）を、指定したディレクトリに作る。
#   1. docs-site/ の設定、Swagger UI のページ、ワークフロー、README を置く
#   2. docs/ を複製し、docs/ の外を指す相対リンクを GitHub の URL に書き換える
#   3. OpenAPI の仕様から、IF の文書（docs/reference/）を生成する
#   4. OpenAPI の仕様を、Swagger UI が読む場所（swagger/specs/）に複製する
#   5. サイトのナビゲーション（zensical.toml の nav）を、docs/ のフォルダから作る
# 使い方: ./scripts/build-docs-site.sh <出力先のディレクトリ>
# 道具は openapi-generator で、バージョンは各リポジトリのコード生成（Gradle のプラグイン）に合わせる。
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="${1:?出力先のディレクトリを指定してください}"

# 文書のフォルダ名、サブモジュールのフォルダ名、仕様のファイル名
SPECS=(
  "bff web bff.yaml"
  "api api api.yaml"
  "authz authz authz.yaml"
  "auth auth auth.yaml"
)

for entry in "${SPECS[@]}"; do
  read -r _ repo file <<< "$entry"
  if [[ ! -f "$repo/openapi/$file" ]]; then
    echo "仕様 $repo/openapi/$file がありません。サブモジュールを取得してから実行してください（git submodule update --init）。" >&2
    exit 1
  fi
done

rm -rf "$OUT"
mkdir -p "$OUT/.github/workflows" "$OUT/swagger/specs"
OUT="$(realpath "$OUT")"

echo "[site] 設定、Swagger UI のページ、ワークフロー、README"
cp docs-site/README.md docs-site/zensical.toml docs-site/requirements.txt "$OUT/"
cp docs-site/swagger/index.html "$OUT/swagger/"
cp docs-site/pages.yml "$OUT/.github/workflows/pages.yml"

echo "[docs] docs/ の複製"
cp -r docs "$OUT/docs"
python3 docs-site/rewrite-outside-links.py "$PWD" "$OUT/docs"

for entry in "${SPECS[@]}"; do
  read -r name repo file <<< "$entry"
  out="$OUT/docs/reference/$name"
  echo "[$name] IF の文書（docs/reference/$name）"
  mkdir -p "$out"
  docker run --rm -u "$(id -u):$(id -g)" \
    -v "$PWD/$repo/openapi/$file:/spec.yaml:ro" -v "$PWD/docs-site/openapi-docs-templates:/templates:ro" -v "$out:/out" \
    openapitools/openapi-generator-cli:v7.26.0 generate -g markdown -t /templates -i /spec.yaml -o /out \
    --additional-properties "specPath=$repo/openapi/$file,specUrl=https://github.com/ht-0328/fullstack-lab-$repo/blob/main/openapi/$file" > /dev/null
  rm -rf "$out/.openapi-generator" "$out/.openapi-generator-ignore"
  cp "$repo/openapi/$file" "$OUT/swagger/specs/$file"
done
cp docs-site/reference-index.md "$OUT/docs/reference/README.md"

python3 docs-site/nav.py "$OUT"
