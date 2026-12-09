#!/usr/bin/env bash
# OpenAPI の仕様から、IF の文書を生成する。テンプレートは scripts/openapi-docs-templates にある。
# 道具はコードの生成と同じ openapi-generator で、バージョンも各リポジトリの Gradle のプラグインに合わせる。
# 使い方: ./scripts/generate-reference-docs.sh [出力先のディレクトリ]（省略すると docs/reference）
# 出力先を変えられるのは、scripts/check-reference-docs.sh が一時ディレクトリに生成して docs/reference と比べるため。
set -euo pipefail
cd "$(dirname "$0")/.."

OUT_BASE="${1:-docs/reference}"

# 引数: 文書のフォルダ名、仕様のパス
docs_generate() {
  local out="$OUT_BASE/$1"
  [[ -f "$2" ]] || return 0  # 未取得のサブモジュールは飛ばす
  echo "[$1] IF の文書（$out）"
  rm -rf "$out" && mkdir -p "$out"
  docker run --rm -u "$(id -u):$(id -g)" \
    -v "$PWD/$2:/spec.yaml:ro" -v "$PWD/scripts/openapi-docs-templates:/templates:ro" -v "$(realpath "$out"):/out" \
    openapitools/openapi-generator-cli:v7.26.0 generate -g markdown -t /templates -i /spec.yaml -o /out \
    --additional-properties "specPath=$2" > /dev/null
  rm -rf "$out/.openapi-generator" "$out/.openapi-generator-ignore"
}
docs_generate api api/openapi/api.yaml
docs_generate authz authz/openapi/authz.yaml
docs_generate auth auth/openapi/auth.yaml
docs_generate bff web/openapi/bff.yaml
